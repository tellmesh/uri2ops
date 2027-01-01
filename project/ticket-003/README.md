# Ticket 003: Assign URI2Ops package and fixture ownership (PLF-44637)

- **ID**: ticket-003
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2027-01-01

## Goal and scope

The first URI2Ops governance adoption left 80 tracked paths without owners. Extend the target-owned workstream map for the package, examples, runtime settings, agent contracts, tree helper and the two recorded output artifacts. Keep the existing standard, locks and integration rules unchanged.

SESSION_EXECUTION_AUTHORIZATION under the owner request to repair ServiceRadar URI dependencies and autonomous validation. PLF-44637 and tellmesh/uri2ops#6 cover this manifest-only change and its independent publication. The owner merged #5 with no independent approval. The terminal controller released its original lease. PLF-44636 covers CI inputs separately.

## Acceptance criteria

- [x] AC-01: Use the installed ownership checker to reproduce exactly 80 unowned paths and confirm all 80 receive one owner without changes to previously owned paths.
- [x] AC-02: Confirm the application workstream can cover the portable examples and tests from PLF-44612. Keep README.md under governance and docs under integration.
- [x] AC-03: Verify parity with all locked files and the original standard, run the governance checks and submit the scoped revision for independent validation.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 52 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
