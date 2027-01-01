# Ticket 009: Package mock examples without escaping links (PLF-44612)

- **ID**: ticket-009
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2027-01-01

## Goal and scope

While installing the ServiceRadar CI pins for prototypowanie/fabless#169, pip rejected the public GitHub TAR of cc2789303a031153261af429835ccf9c214f0c8a. Three examples are symlinks to ../../tellmesh/examples outside the package. Test cases rely on those paths. Companion tellmesh/tellmesh revision 9fb05a8ea5daa79800b91994dd3cde8d8167294b currently supplies the fixtures. The local baseline declares new-project but lacks its managed allocator. Reconcile this via its own adoption controller before implementing. Never change host links or pip extraction policy.

SESSION_EXECUTION_AUTHORIZATION under the owner request to repair ServiceRadar URI dependencies and submit the scoped revision for independent validation. PLF-44612 owns only the application paths listed in this ticket. No release, live providers or device access.

## Acceptance criteria

- [x] AC-01: Retain the public example task paths, record upstream revision, content digests and applicable license notices. Use a portable repository representation with no out-of-tree links. Preserve a deterministic comparison against the upstream source.
- [x] AC-02: Prove installation from the archived Git tree using standard pip in a clean environment with no sibling checkout or device. Use only mock adapters. Keep Android, PCWin and physical task parsing checks.
- [x] AC-03: Exercise the runnable example documentation and test that no archive link can escape the distribution. No provider, device, unrelated dependency or deployed policy changes.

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
