---
{
  "schema": "wellmanifest.docs/document/v2",
  "id": "uri2ops-offline-verification",
  "kind": "analysis",
  "version": 1,
  "title": "Verify URI2Ops in an offline executor",
  "status": "proposed",
  "owner": "tellmesh/uri2ops",
  "scope": "repository",
  "updated": "2027-01-01",
  "source_revision": "bfe4dfd355daa78a38668761f1d141d86ca0ab7e",
  "priority": "P1",
  "evidence": [
    "https://github.com/tellmesh/uri2ops/commit/bfe4dfd355daa78a38668761f1d141d86ca0ab7e"
  ]
}
---

# Verify URI2Ops in an offline executor

<!-- docs:section summary -->
## What the check proves

A pull request can exercise the [operation registry](../../uri2ops/operation_registry/), [Chromium](../../tests/test_uri2ops_browser.py), Android and PCWin fixtures, and mock [robot and device tasks](../../tests/test_physical_ops.py) without connecting hardware. The verifier combines the proposed commit with the current base and checks governance. It records a result for that pair. A base change requires a fresh run.

<!-- docs:section details -->
## Prepare the offline inputs

The [input manifest](https://github.com/subactor/onedev-agent/blob/48c0d89ffc48dde217d773afa53f7b86c7a634ad/docker/pr/uri2ops-inputs.json) pins three repositories under a common workspace. Fetch the listed revisions of tellmesh/tellmesh, tellmesh/uri3 and tellmesh/urish before working offline. From the reviewed OneDev repository, use an unused output path.

```sh
python3 -IB docker/pr/prepare-uri2ops-inputs.py --workspace "$workspace" --output "$new_zip"
```

The [builder](https://github.com/subactor/onedev-agent/blob/48c0d89ffc48dde217d773afa53f7b86c7a634ad/docker/pr/prepare-uri2ops-inputs.py) reads 239 Git blobs. Check the SHA-256 digest against the manifest. The controller provides the archive read-only and installs both checkers alongside the manifest. The [profile change](https://github.com/subactor/onedev-agent/pull/1628) binds this verification to tellmesh/uri2ops.

<!-- docs:section validation -->
## Replay the test profile

On a host with both executors configured, set checkout to a clean URI2Ops checkout and base to the approved base commit. From the OneDev repository run both services.

```sh
for service in pr-executor pr-executor-fast
do
  python3 -B scripts/replay-pr-profile.py tellmesh/uri2ops "$checkout" --base "$base" --service "$service" || exit 1
done
```

The [verifier](https://github.com/subactor/onedev-agent/blob/48c0d89ffc48dde217d773afa53f7b86c7a634ad/docker/pr/check-uri2ops.py) checks individual test cases as well as the minimum count. The first replay for [PR #10](https://github.com/tellmesh/uri2ops/pull/10) on each executor recorded 74 passes and two skips. The only permitted skips are the [physical Android ADB case](../../tests/test_uri2ops_android.py) and the [Windows UI Automation case](../../tests/test_uri2ops_pcwin.py). The protected check succeeded again for [PR #11](https://github.com/tellmesh/uri2ops/pull/11) after the base changed.

<!-- docs:section risks -->
## Diagnose a failed replay

A missing archive, unreadable mount or digest mismatch stops verification. Check access as the executor user and compare the mounted archive with the manifest. Rebuild from the listed commits when necessary. Keep candidate code out of the trusted builder. Legacy examples 12, 13 and 36 depend on sibling paths at this revision. A loose source archive may therefore lack its fixtures. Keep the fixture checks enabled.

A replay cannot approve a pull request, establish physical device compatibility or deploy an operator. Independent validation and deployment have separate evidence.
