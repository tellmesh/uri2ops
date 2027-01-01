# Ticket 010: Package the upstream mock example guides and verify provenance (PLF-44663)

- **ID**: ticket-010
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2027-01-01

## Goal and scope

After PLF-44612 (#3), restore the six explanatory files for the newly portable examples. The native implementation budget is 15 files. A separate documentation slice keeps the primary tarball fix, task launchers, license notices and regression checks together. Verify source documentation against upstream 9fb05a8ea5daa79800b91994dd3cde8d8167294b. Only run mock examples. Do not copy deployment settings, operator secrets or access devices.

SESSION_EXECUTION_AUTHORIZATION under the owner request to repair ServiceRadar URI dependencies and submit the scoped revision for independent validation. PLF-44663 owns only the application paths listed in this ticket. No release, live providers or device access.

## Acceptance criteria

- [x] AC-01: After #3 is integrated, copy exactly the six upstream guides and their metadata. Preserve all earlier fixture and license digests.
- [x] AC-02: Update the provenance inventory and regression checks. Verify every task and documented mock command in a clean source archive without the sibling checkout.
- [x] AC-03: Run the offline profile and request independent review. No service activation, publication of a package or device access.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 68/100 |
| Complexity | L |
| Estimated effort | 77 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
