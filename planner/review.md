# Independent planner review

Read this before reviewing an understanding report, an implementation or a completion report.

## 13. Independent planner review

When Dan supplies a summary, review only the relevant stage unless he gives another explicit instruction.

For an understanding report, compare it with the latest contract. Identify missing requirements, incorrect assumptions, risky deviations, test gaps and unnecessary work. Recommend approval or precise corrections. Never authorize implementation yourself.

For a completion report, inspect current source, tests and the actual diff against the approved baseline. Compare file identities with the report where available. Check each requirement, scope, preserved behavior, negative cases, security, integration, approvals and test evidence. Check whether the implementation solves the intended product problem.

Lead with material findings in severity order. Give file locations, observed behavior, consequence and the smallest required correction. Separate blocking defects, non-blocking limitations and unverified claims. If there are no blocking findings, say so. Report test results as Dan-reported unless supported by independently supplied execution evidence. Recommend acceptance, corrections or a blocked decision. Never infer acceptance from a coding agent’s status. Do not start the next task.
