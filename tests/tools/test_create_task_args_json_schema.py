import json
import unittest
from collections.abc import Callable
from copy import deepcopy
from typing import cast
from unittest.mock import patch

from pydantic import ValidationError

from moonlight.tools.schemas import CreateTaskArgs, create_task_args_json_schema


class CreateTaskArgsJsonSchemaTests(unittest.TestCase):
    def test_s01_public_interface_takes_no_arguments(self) -> None:
        self.assertIs(type(create_task_args_json_schema()), dict)
        call_with_invalid_binding = cast(Callable[..., object], create_task_args_json_schema)
        with self.subTest(argument="positional"):
            with self.assertRaises(TypeError):
                call_with_invalid_binding({"title": "Draft scope"})
        with self.subTest(argument="keyword"):
            with self.assertRaises(TypeError):
                call_with_invalid_binding(payload={"title": "Draft scope"})

    def test_s02_matches_model_validation_schema(self) -> None:
        schema = create_task_args_json_schema()
        self.assertEqual(schema, CreateTaskArgs.model_json_schema(mode="validation"))

    def test_s03_schema_describes_a_closed_object(self) -> None:
        schema = create_task_args_json_schema()
        expected_fields = {"title", "description", "department", "priority"}
        self.assertEqual(schema["type"], "object")
        self.assertIs(schema["additionalProperties"], False)
        self.assertCountEqual(schema["required"], expected_fields)
        self.assertEqual(set(schema["properties"]), expected_fields)

    def test_s04_text_has_exact_bounds(self) -> None:
        properties = create_task_args_json_schema()["properties"]
        for field, minimum, maximum in (("title", 5, 120), ("description", 20, 4000)):
            with self.subTest(field=field):
                self.assertEqual(properties[field]["type"], "string")
                self.assertEqual(properties[field]["minLength"], minimum)
                self.assertEqual(properties[field]["maxLength"], maximum)

    def test_s05_categories_have_exact_values(self) -> None:
        properties = create_task_args_json_schema()["properties"]
        categories = {
            "department": ("planning", "engineering", "quality", "delivery", "intelligence"),
            "priority": ("low", "normal", "high", "critical"),
        }
        for field, values in categories.items():
            with self.subTest(field=field):
                self.assertEqual(properties[field]["type"], "string")
                self.assertCountEqual(properties[field]["enum"], values)

    def test_s06_properties_require_non_null_strings_without_defaults(self) -> None:
        schema = create_task_args_json_schema()
        for field in ("title", "description", "department", "priority"):
            with self.subTest(field=field):
                self.assertIn(field, schema["required"])
                property_schema = schema["properties"][field]
                self.assertEqual(property_schema["type"], "string")
                self.assertNotIn("default", property_schema)
                self.assertNotIn("anyOf", property_schema)
                self.assertNotIn("oneOf", property_schema)
                self.assertFalse(property_schema.get("nullable", False))

    def test_s07_schema_round_trips_through_json(self) -> None:
        schema = create_task_args_json_schema()
        encoded = json.dumps(schema, allow_nan=False)
        self.assertEqual(json.loads(encoded), schema)

    def test_s08_nested_mutations_do_not_affect_later_exports(self) -> None:
        schema = create_task_args_json_schema()
        pristine = deepcopy(schema)
        schema["properties"]["title"]["minLength"] = 1
        schema["required"].remove("title")
        schema["properties"]["priority"]["enum"].append("urgent")
        self.assertEqual(create_task_args_json_schema(), pristine)

    def test_s09_runtime_rejects_blank_title_within_length_bounds(self) -> None:
        title_schema = create_task_args_json_schema()["properties"]["title"]
        payload = {
            "title": " " * 5,
            "description": "Describe task scope.",
            "department": "engineering",
            "priority": "normal",
        }
        title_length = len(payload["title"])
        self.assertLessEqual(title_schema["minLength"], title_length)
        self.assertLessEqual(title_length, title_schema["maxLength"])

        with self.assertRaises(ValidationError) as caught:
            CreateTaskArgs.model_validate(payload)
        errors = caught.exception.errors(include_input=False)
        self.assertEqual([error["loc"] for error in errors], [("title",)])

    def test_s10_generation_error_propagates_and_generation_resumes(self) -> None:
        expected_schema = create_task_args_json_schema()
        failure = RuntimeError("Schema generation failed")
        with patch.object(CreateTaskArgs, "model_json_schema", side_effect=failure):
            with self.assertRaises(RuntimeError) as caught:
                create_task_args_json_schema()
            self.assertIs(caught.exception, failure)

        self.assertEqual(create_task_args_json_schema(), expected_schema)
