import subprocess
import sys
import unittest
from collections.abc import MutableMapping
from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
from typing import cast

from pydantic import ValidationError

from moonlight.tools.schemas import CreateTaskArgs, create_task_args_json_schema
from moonlight.tools.tool_registry import TOOL_REGISTRY, ToolSpec

VALID_PAYLOAD = {
    "title": "Implement JWT",
    "description": "Reject expired tokens on protected routes.",
    "department": "engineering",
    "priority": "normal",
}


class ToolRegistryTests(unittest.TestCase):
    def test_r01_public_registry_has_one_tool(self) -> None:
        self.assertEqual(set(TOOL_REGISTRY), {"create_task"})
        self.assertIsInstance(TOOL_REGISTRY["create_task"], ToolSpec)

    def test_r02_create_task_metadata_matches_contract(self) -> None:
        spec = TOOL_REGISTRY["create_task"]
        self.assertEqual(
            spec.description,
            "Create a Moonlight task with a title, description, department and priority.",
        )
        self.assertEqual(spec.required_permission, "tasks:create")

    def test_r03_registry_reuses_original_model_and_factory(self) -> None:
        spec = TOOL_REGISTRY["create_task"]
        self.assertIs(spec.args_model, CreateTaskArgs)
        self.assertIs(spec.schema_factory, create_task_args_json_schema)

    def test_r04_registered_factory_returns_the_validation_schema(self) -> None:
        schema = TOOL_REGISTRY["create_task"].schema_factory()
        self.assertEqual(schema, create_task_args_json_schema())
        self.assertEqual(
            set(schema["properties"]), {"title", "description", "department", "priority"}
        )
        self.assertIs(schema["additionalProperties"], False)

    def test_r05_schema_mutation_does_not_affect_later_exports(self) -> None:
        factory = TOOL_REGISTRY["create_task"].schema_factory
        pristine = deepcopy(factory())
        editable = factory()
        editable["properties"]["priority"]["enum"].append("urgent")
        editable["properties"]["title"]["minLength"] = 1

        self.assertEqual(factory(), pristine)

    def test_r06_registered_model_round_trips_valid_arguments(self) -> None:
        payload = VALID_PAYLOAD.copy()
        result = TOOL_REGISTRY["create_task"].args_model.model_validate(payload)
        self.assertIsInstance(result, CreateTaskArgs)
        self.assertEqual(result.model_dump(), VALID_PAYLOAD)

    def test_r07_registered_model_preserves_validation_errors(self) -> None:
        missing_title = VALID_PAYLOAD.copy()
        del missing_title["title"]
        cases = (
            (missing_title, "title", "missing"),
            (dict(VALID_PAYLOAD, title=" " * 5), "title", "value_error"),
            (dict(VALID_PAYLOAD, priority="urgent"), "priority", "literal_error"),
            (dict(VALID_PAYLOAD, permissions="admin"), "permissions", "extra_forbidden"),
        )
        args_model = TOOL_REGISTRY["create_task"].args_model
        for payload, field, error_type in cases:
            with self.subTest(field=field, error_type=error_type):
                with self.assertRaises(ValidationError) as caught:
                    args_model.model_validate(payload)
                errors = caught.exception.errors(include_input=False)
                self.assertEqual(
                    [(error["loc"], error["type"]) for error in errors],
                    [((field,), error_type)],
                )

    def test_r08_lookup_requires_an_exact_tool_name(self) -> None:
        for name in ("", " ", "CREATE_TASK", "create_task ", "unknown", "__class__"):
            with self.subTest(name=name):
                self.assertIsNone(TOOL_REGISTRY.get(name))
                with self.assertRaises(KeyError):
                    TOOL_REGISTRY[name]

    def test_r09_registry_rejects_mutation(self) -> None:
        original = TOOL_REGISTRY["create_task"]
        replacement = replace(original, description="Replace the existing definition.")
        registry = cast(MutableMapping[str, ToolSpec], TOOL_REGISTRY)
        with self.subTest(operation="replace"):
            with self.assertRaises(TypeError):
                registry["create_task"] = replacement
        with self.subTest(operation="insert"):
            with self.assertRaises(TypeError):
                registry["another_tool"] = replacement
        with self.subTest(operation="delete"):
            with self.assertRaises(TypeError):
                del registry["create_task"]

        self.assertEqual(set(TOOL_REGISTRY), {"create_task"})
        self.assertIs(TOOL_REGISTRY["create_task"], original)

    def test_r10_tool_spec_rejects_field_reassignment(self) -> None:
        spec = TOOL_REGISTRY["create_task"]
        changes = (("required_permission", "tasks:other"), ("schema_factory", dict))
        for field, value in changes:
            with self.subTest(field=field):
                with self.assertRaises(FrozenInstanceError):
                    setattr(spec, field, value)

        self.assertEqual(spec.required_permission, "tasks:create")
        self.assertIs(spec.schema_factory, create_task_args_json_schema)

    def test_r11_registry_import_is_silent(self) -> None:
        imported = subprocess.run(
            [sys.executable, "-c", "import moonlight.tools.tool_registry"],
            capture_output=True,
            text=True,
        )
        self.assertEqual(imported.returncode, 0, imported.stderr)
        self.assertEqual(imported.stdout, "")
        self.assertEqual(imported.stderr, "")
