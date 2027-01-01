# Ticket 005: Adopt managed copy verification in the URI2Ops documentation policy (PLF-44650)

- **ID**: ticket-005
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2027-01-01

## Goal and scope

The pinned Docs checker treats two immutable references delivered by the governance package as authored application reports. Adopt published support for digest-bound managed copies. Keep every managed file, hash and the application index outside this change.

SESSION_EXECUTION_AUTHORIZATION under the owner request to repair ServiceRadar URI dependencies and autonomous validation. PLF-44650 unblocks PLF-44646, tellmesh/uri2ops#7. This ticket changes the target-owned Docs adoption only.

## Acceptance criteria

- [x] AC-01: Check the published policy against its source and verify the full managed-file lock and external inventory.
- [x] AC-02: Compare both checkers on the same baseline. Reject a divergent inventory digest. Keep the missing index visible until #7.
- [x] AC-03: Verify native governance and application tests, then submit the policy revision to independent review.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
