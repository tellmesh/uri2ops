# Ticket 004: Document offline verification of URI2Ops and its evidence boundaries (PLF-44646)

- **ID**: ticket-004
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2027-01-01

## Goal and scope

Make the offline verification of URI2Ops reproducible. Add the application documentation index and a compact analysis of the input pack, the required cases, the two hardware exclusions and the difference between local replay, protected validation and production deployment.

SESSION_EXECUTION_AUTHORIZATION under the owner request to repair ServiceRadar URI dependencies and autonomous validation. PLF-44646 and tellmesh/uri2ops#7 cover these two documentation paths. The target-owned policy upgrade has a separate governance ticket. No service changes, device access or raw logs.

## Acceptance criteria

- [x] AC-01: Add the tracked application index and verify that GOV-DOCS-INDEX-MISSING is resolved.
- [x] AC-02: Follow the adopted Docs preflight before writing the compact analysis, verify all local links and refer to immutable reviewed inputs.
- [x] AC-03: Verify the full offline suite, the published document contract and the governance gate. Request independent review.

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
| Estimated effort | 47 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
