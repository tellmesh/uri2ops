# URI2OPS-OFFLINE-INPUTS: Offline verification inputs cannot be validated

## Error DSL

```log-error-dsl
{"category":"CONTRACT","causes":["The input ZIP is absent, unreadable or has the wrong digest","A legacy example link is unresolved or a task file is missing"],"code":"URI2OPS-OFFLINE-INPUTS","doNot":["Do not skip fixture tests or disable archive verification","Do not expose keys, access tokens or environment dumps"],"meaning":"The offline verifier cannot establish the expected dependency or fixture inventory.","owner":"service:uri2ops","relatedEventTypes":["validation_failed","error_raised","remediation_completed"],"remediation":["Compare the selected revision and manifest with the reviewed inputs","Check read access and rebuild missing files from the exact published revisions"],"schema":"wellmanifest.logs/error/v1","severity":"ERROR","title":"Offline verification inputs cannot be validated","verification":["Verify the archive hash and file inventory","Replay both executors and check each required test result"],"version":1}
```

## Situation

An offline job reports a missing dependency, an incorrect input inventory or an unexpected external task link. A permission error on the mounted archive can occur even when the file itself is readable. Retain the job identifier, base and proposed commit, test name and redacted error message.

## Meaning

The run cannot establish which inputs the operator used. Missing examples 12, 13 or 36 can affect the mock Android, Windows or physical operations tests. The result does not establish a hardware failure.

## Safe resolution

1. Compare the selected [manifest and offline procedure](../docs/ANALYSIS/URI2OPS_OFFLINE_VERIFICATION.md) with the failing profile. Check the ZIP digest, required files and read-only mount as the executor user. Check directory traversal permissions too.
2. If the inventory differs, rebuild from the listed Git commits in an authorized environment. Keep the original result. Route a broken mount or archive to the OneDev controller.
3. For an older source archive with sibling links, restore its declared fixtures. For an archive with bundled examples, check the task files at their public paths. Report missing tracked files to the URI2Ops maintainer.

## Verification

Run the offline profile on both executor images with the same base and proposed revision. Confirm the full inventory, the mock tasks, Chromium and the two expected hardware exclusions. Record the new job result and the hashes separately from the original failure.

## Do not

Keep network, publication and physical device access disabled for this replay. Never weaken a hash check, mark an absent task as passed or paste raw environment data into an issue.

## Related events

Use `validation_failed` for the failed check, `error_raised` for the diagnostic and `remediation_completed` only after a verified rerun.
