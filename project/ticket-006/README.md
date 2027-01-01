# Ticket 006: Expose the installed package version before operator dispatch (PLF-44648)

- **ID**: ticket-006
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2027-01-01

## Goal and scope

Wellman reports PYTHON-DIST-002 for the uri2ops console entry point on 75b3bd0. The current CLI uses argparse and does not expose --version. Add an offline version query consistent with the adopted Python standard. Verify it from the checkout and an installed distribution without touching the service, connected phones or providers. Wait for the package paths assigned by #6.

SESSION_EXECUTION_AUTHORIZATION under the owner request to repair ServiceRadar URI dependencies and submit the scoped revision for independent validation. PLF-44648 owns only the two paths listed in this ticket. No release, live providers or device access.

## Acceptance criteria

- [x] AC-01: Provide --version outside operator dispatch, without network, browser or device access, and test that ordinary CLI behavior remains intact.
- [x] AC-02: Verify introspection and version consistency with installed metadata and immutable package inputs using the current wellmanifest/python guidance. Check the real Wellman finding.
- [x] AC-03: Run targeted CLI checks and the isolated URI2Ops suite and submit through protected publication.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 59 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
