# pi alignment wiki

Shared historical record for aligning Pike with upstream pi. Created 2026-11-04 at `lanshengzhi/cpp-coding-harness@6ca7b49`. Pages are dated claims, not a description of the present code; see [conventions](conventions.md). Sources are cited, never copied.

## Goals and open questions
- [Goals](goals.md): the owner's immediate and long-term alignment goals and the two later decisions (2026-11-04).
- [Open questions](open-questions.md): what the owner decisions of 2026-11-04 settled and what is still undetermined.
- [Owner decisions, 2026-11-04](decisions-2026-11-04.md): the chief-of-staff rulings answering #1183 — the accepted #1104 withdrawal, the fail-closed #1202 downgrade, the symlink blocker, and the tickets filed (N1–N6 as #1203–#1208, B1–B17 as #1209–#1225).
- [Owner decisions, 2026-11-05](decisions-2026-11-05.md): the owner ruling (decision B) settling the JSONL task-sidecar symlink divergence as funded alignment with frozen pi (ADR 0076).
- [v1.3.0 residual-gap audit, 2026-11-04](residual-gap-audit-2026-11-04.md): complete, claimed-only and open work within ADR 0075's scope.
- [Reconciliation proposal for #1183, 2026-11-04](reconciliation-1183-proposal-2026-11-04.md): proposed row/ticket mapping and safe ledger, frontier and deliveries edits for the delivery-ownership index; nothing applied.
- Read-only current reconciliation: run `python3 scripts/evidence/reconcile_1058.py` from the checkout; it emits JSON to stdout and requires authenticated `gh` access. The [#1208 investigation](../../research/pi-v1.3.0/1208-reconciliation-limitations.md) explains the successor, lint and historical classification limits. The [#1208 implementation preparation](1208-reconciliation-preparation.md) records the five input joins, the pagination and failure rules, and the historical-acceptance blockers.
- [Build readiness for #1202 re-anchoring, 2026-11-05](build-readiness-2026-11-05.md): the `vcpkg` preset and receipt labels, the stale `build/` tree, toolchain/vcpkg/`PI_CHECKOUT` state, and what is missing to make re-anchoring cheap.

## History
- [Baseline timeline](baseline-timeline.md): which pi revision each ADR selected, from v0.83.0 to v1.3.0.
- [Upstream tracking](upstream-tracking.md): the weekly upstream check — the 2026-11-28 finding that seven stable releases exist past the recorded baseline, the measured delta, and the proposed audit plan.
- [ADR 0075 scope](adr-0075-scope.md): what the accepted v1.3.0 target includes, excludes and supersedes.
- [Evidence and delivery history](evidence-and-delivery-history.md): the #1044 umbrella, ledger, reconciliations and evidence-integrity findings.
- [Evidence artifact growth, 2026-11-06](evidence-artifact-growth-2026-11-06.md): why every lane commits a rebuilt 5.5 MB ledger, its measured git cost, and the three representation options raised.
- [TUI route batches B1–B17](tui-route-batches.md): the #1209–#1225 row partition, which batches closed, the #1229 discriminating-case discipline, and B13's slice record at `d8182efc9`.
- [The discriminating-case rule and where it stops](discriminator-rule-limit.md): why 44 bounded claims and #1229's 182 cannot move, the `json:strict-validation` evidence, and the unresolved owner fork.
- [Ledger field staleness](ledger-field-staleness.md): why `implementation`/`consumer`/`gaps` keep audit-time values, the 88 rows still saying `cch_durable` does not exist, and candidate fail-closed detectors.
- [#1232 durable formatting and daemon lifetime](1232-durable-format-and-daemon-lifetime.md): the 2026-11-08 formatting and daemon investigation, the 2026-11-09 Owner stop/drain direction (ADR 0077, proposed), and the 2026-11-09/10 lifetime evidence — the sandbox ASan wake-closure UAF, the worker self-join red with its host gate prototype, the unintegrated `2324b82c0` RemoteRetirement candidate, the self-join root cause and the handle-out-of-shared-state fix shape, the stop-notify candidate's state, the staged-install hardcoded-`/tmp` diagnosis and the watchdog identity block. The 2026-11-11 sections record both runtime defects merged at `d775b8fe8` (the self-join and the lost stop wake, with the cross-repair discriminator and its 30 s red against 1.9–2.0 ms green), the ruling that abandons the `RemoteWorkerReaper` repair route for the frame-owned `ScopedDeterministicWorker` (+82/−6 against +416), the 16-receipt rebind that cleared the 17 stale pins introduced by `71ad3e83a` and restored `consolidate_audits.py build`/`check` to rc 0, the 36-path WIP snapshot with its two mutually exclusive designs, the test-isolation-root "ghost failure" mechanism, and the `Refs #1232` subject rule. The page itself reached `main` only on 2026-11-11, recovered from the WIP snapshot at `3e20a0e43`; citations whose targets live only on that branch are plain text, not links.

## Operations
- [Ops: lanes and concurrency](ops-lanes.md): lane types, the one-code-lane rule, handoff protocol, and the 2026-11-05 collision record.
- [Lane preflight: design](lane-preflight-design-2026-11-09.md): the read-only preflight checks, why Git states it refuses to call clean, and the 2026-11-09 design adjustments.
- [Lane preflight: usage](lane-preflight-usage-2026-11-09.md): how to run the preflight checks, its CLI surface, and the recorded focused and full-suite results.
- [Lane preflight receipt drift and the lane wrapper, 2026-11-11](lane-preflight-improvements-2026-11-11.md): the three drift classes and their read-only promise, the wrapper that acquires, exports and releases the lane lock as one step, the CI job extension, the measured tests, and why earlier detection still does not replace a reviewed rebind.

## Sources and maintenance
- [Source map](sources.md): ADRs, research records and agent docs to read first, with their known quirks.
- [Conventions](conventions.md): how this wiki is written and linted.
