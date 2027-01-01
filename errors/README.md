# URI2Ops diagnostics

| Code | Symptom | First check |
| --- | --- | --- |
| [URI2OPS-OFFLINE-INPUTS](URI2OPS-OFFLINE-INPUTS.md) | Offline verification stops before running tests or rejects missing task files. | Compare the input archive with the manifest and check that the executor can read it. |

The code identifies an operator runbook. The upstream checker emits its own validation messages. Keep the exact message and the trace for each checkout separate. See [offline verification](../docs/ANALYSIS/URI2OPS_OFFLINE_VERIFICATION.md) for reproduction and the two permitted hardware exclusions.
