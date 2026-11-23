# #1208 reconciliation implementation preparation

Read at repository HEAD `5577c9080`; live GraphQL probe at investigation time. Scope and acceptance: [#1208](https://github.com/lanshengzhi/cpp-coding-harness/issues/1208). This is preparation, not a reconciliation or acceptance receipt.

## Inputs and joins

- The [ledger](../../research/pi-v1.3.0/1058-consolidated-capability-ledger.json) is the row authority: `rows[].id` is the consolidated key; `owner`, `membership`, `implementation`, `verification`, and `implementation_ticket` supply the row report. `sourceRows[]` has `(ticket, rowId)` source identities; `sourceAliases[ticket][rowId]` resolves them to consolidated IDs. Do not join by capability text or assume a source row ID is globally unique.
- [Deliveries](../../research/pi-v1.3.0/1058-deliveries.json) contain `records[]` with `id`, numeric-string `ticket`, and `rows[].id`; this is a one-to-many row/receipt relation, with comparison and boundary details on the claim. Preserve receipt provenance and distinguish it from a row's current ticket. Closure alone does not establish verification; the [delivery contract](../../research/pi-v1.3.0/1058-delivery-reconciliation.md) governs promotions.
- The [plan](../../../fixtures/pi-v1.3.0/consolidation-1058/consolidation-plan.json) has `ticketMappings.entries[]`: `id`, `ticket` (`#number`), `history`, `note`, and consolidated IDs in `rows[]`; `scenarioLinks[].rows` also uses consolidated IDs. The [builder](../../../fixtures/pi-v1.3.0/consolidation-1058/consolidate_audits.py) applies mappings after delivery updates only to null/draft references, rejecting duplicate, unknown, or conflicting row mappings. Treat `history` as provenance, not proof that the ticket is the current verification owner.
- The [frontier](../../research/pi-v1.3.0/1058-implementation-frontier.json) supplies `ownerGraph.nodes[].owner` and `residualReconciliation[].issue` with recorded historical `state`, recommendations and evidence. Its issue state is not live. Its drafts are planning records, not live tickets. The [route registry](../../research/pi-v1.3.0/1182-tui-route-batches.json) joins `batches[].rows[]` to ledger IDs and carries batch `id`, `owner`, `dependency` and disposition. At this HEAD it has 12 remaining batches and no `issue` field on those batches; the [decisions record](decisions-2026-11-04.md) maps the original B1–B17 to #1209–#1225. Avoid assuming the current registry is the original 17-batch partition or that batch IDs themselves are issue numbers.
- Normalize real tracker references to `(repository, issue number)`; distinguish `null`, `#1058-draft`, and malformed/unresolved values. Report multiple relationships separately instead of overwriting row tickets with inferred successors. The builder's `unreferenced_ticket_rows` defines the historical null/draft population as **supported and missing/partial**, not all null tickets.

## Live graph and failures

Traverse native sub-issues recursively from #1044, including nested #1183 children; the [decisions record](decisions-2026-11-04.md) explains why the 100 direct-child limit forced nesting. A read-only `gh api graphql` probe confirmed `subIssues(first: 1)` and `blockedBy(first: 1)` expose `nodes`, `totalCount`, and `pageInfo { hasNextPage endCursor }`; #1044 returned 100 direct sub-issues and a next page. Page **each connection independently**, including every visited issue's sub-issues and blockers, until its cursor terminates; deduplicate nodes and guard cycles/cursor repetition. Fetch referenced issues outside the hierarchy as needed and retain repository identity. Blocker edges are dependencies, not automatically successor edges.

Check subprocess exit status, JSON decoding, GraphQL `errors` even with partial `data`, missing repository/issue/connection fields, and incomplete pagination; fail nonzero and do not present partial results as complete. Buffer output until all required reads and validations succeed; sort stable row, owner, and ticket keys for diffable stdout. No output files or input mutation: users may redirect stdout themselves. Define reference-lint scope and what counts as an open successor before treating either result as authoritative; native parentage and blocked-by alone do not establish succession.

## Historical acceptance and next steps

The [proposal §2](reconciliation-1183-proposal-2026-11-04.md) records 17 human-defined groups totaling 341 rows: 192 null plus 149 draft, restricted as above. It names proposed owners and mixes historical delivery and verification obligations. The [decisions provenance](decisions-2026-11-04.md) says the 2026-11-04 reconciliation used commit `6ca7b493c` **plus an uncommitted working tree** and then-live issue state; the proposal also records later refreshed counts. The later commit `a4df1a1153b044f3e406cf543d36f3ad1180c864` records the accepted #1104 withdrawal in those same four files. Its ledger has 192 null and 149 draft supported missing/partial rows, versus 191 and 149 at `6ca7b493c`. This is a strong candidate for reconstructing the ledger inputs; compare its provenance and the other inputs before treating it as the exact historical snapshot. The investigation did not locate a complete frozen live issue graph or row-level group assignment. Do not claim historical parity from the 341 total alone.

There is also an internal ambiguity in the historical table: §2 describes all 341 as missing/partial rows, but explicitly assigns three `implemented` codemode rows to a group of three. The historical row descriptions are not a complete executable membership definition. Recover the original classification or obtain an owner ruling before claiming that all 17 groups match.

1. Compare the `a4df1a115` snapshot with the recorded working-tree provenance and locate or reconstruct the exact five historical inputs and timestamped issue graph, including the timing of ticket creation; establish whether a row-level group assignment exists. If unavailable, record the acceptance blocker and request an owner ruling on an acceptable historical fixture or substitute.
2. Specify machine-readable group membership and precedence for overlapping descriptions, plus ticket/successor and lint scope; compare all 17 individual group counts and membership, not just the total. Clarify whether current output groups represent the original cohort or the current unresolved population.
3. Implement a read-only adapter for the five inputs and paginated graph, with injectable captured responses for deterministic checks of multiple pages, nested children, partial GraphQL errors and missing issues. Verify counts against ledger fields, preserve the separation of membership, implementation and verification, and document the command as #1208 requires.

## Later state, appended 2026-11-23

[#1208](https://github.com/lanshengzhi/cpp-coding-harness/issues/1208) closed 2026-11-08T01:25:57Z, delivered on
`main` at `b069ac418` (`Complete reconciliation using documented successor evidence`). The delivered command
is `scripts/evidence/reconcile_1058.py`: read-only, JSON to stdout, authenticated `gh`; it compares all 17
historical groups against candidate commit `a4df1a115`, keeps the group-specific uncertainties and the
published missing/partial-versus-implemented contradiction, and marks incomplete checks explicitly. Its
evidence and remaining boundaries are in
[1208-reconciliation-limitations](../../research/pi-v1.3.0/1208-reconciliation-limitations.md). The three
numbered steps above are therefore this page's plan as read at `5577c9080`, not outstanding work, and
"preparation, not a reconciliation or acceptance receipt" describes what this page recorded on that date.
