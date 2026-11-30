# Upstream pi release tracking

Dated record of the weekly upstream check (owner-approved 2026-11-05; the check runs as a scheduled task). Each entry states what the tags and history showed on that date, and nothing about the code here. Baseline authority stays [ADR 0024](../../adr/0024-record-and-explicitly-advance-the-pi-parity-baseline.md): advancing is an explicit audit, never an automatic follow.

## 2026-11-28 check — seven releases since the recorded baseline

**Recorded baseline (unchanged):** `pi-v1.3.0`, `71023aec1546d6d677a65669c5665c0927ce0dd0` ([ADR 0075](../../adr/0075-align-selected-owner-packages-and-linux-capabilities-with-pi-v1-3-0.md)).

**Newer stable tags observed** in the local `../pi` checkout after `git fetch --tags`, with the committer date of each tag's commit:

| Tag | Date | Notes |
| --- | --- | --- |
| v1.4.0 | 2026-10-22 | |
| v1.5.0 | 2026-11-02 | |
| v1.5.1 | 2026-11-10 | |
| v1.5.2 | 2026-11-10 | |
| v1.6.0 | 2026-11-20 | |
| v1.6.1 | 2026-11-25 | |
| **v1.7.0** | **2026-11-27** | newest stable at this check |

The same check on 2026-11-09 and on the preceding run found nothing newer than `v1.3.0`; that earlier finding is superseded by this one.

**Delta `71023aec1546..v1.7.0`** as measured on 2026-11-28 (read-only, no capture, no build):

- 2,048 non-tag commits; 2,577 files changed, +376,888/−42,082.
- **`packages/schema` is new** — a JSON-schema/typebox-derived surface (`builders`, `checks`, `coerce`, `compiler`, `explain`, `formats/*`), with a vendored typebox license. It has no counterpart in the C++ Owner graph today.
- **`apps/` is new to this repository's history**: `apps/p2`, `apps/p3`, `apps/p2-mac` (1,133 / 548 / 38 changed files). The local `v1.3.0` tree had no `apps/` directory.
- Commit distribution by package: `chord` 581, `coding-agent` 324, `ai` 183, `durable` 110, `tui` 69, `mcp` 37, `agent` 25, `schema` 21, `codemode` 19.
- `packages/tui/src` keeps the same top-level component inventory between the two revisions (alt-screen search, autocomplete, colors, and the same `components/*` set), while its tests grew new files (`suspend-signal`, `terminal-image`, `slice-graphemes`, `wrap-ansi`, plus substantial `tui-alt-screen` and `tui-render` rewrites) — a signal of behavior change inside a stable file layout, not a new module map.
- Every other package (`agent`, `ai`, `chord`, `codemode`, `coding-agent`, `durable`, `env`, `evals`, `mcp`, `telemetry`, `tui`) exists at both revisions.

**What this check did not establish:** any behavioral difference, any C++ divergence, or which changes fall inside ADR 0075's selected scope. Those are audit questions.

**Proposed audit plan** (not started; owner decision required):

1. **Package-surface diff first.** Compare `packages/*/src` file inventories and public exports at `v1.3.0` and `v1.7.0` per package, restricted to the packages ADR 0075 selects (`agent`, `coding-agent`, `durable`, `mcp`, `codemode`, `chord`, `tui`, `env`). Output: added/removed/renamed modules per package, with no behavior claims yet.
2. **Scope triage against ADR 0075.** Classify each surface change as in-scope, out-of-scope (the ADR's exclusions and the Magpie/XDG boundaries), or a decision the owner must make — the new `schema` package and the `apps/*` trees are the two obvious members of the third class.
3. **Changelog and issue sweep.** Read each package's `CHANGELOG.md` between the two tags and grep the repository's own issues for behaviors already known to diverge, so the audit does not re-derive what #1044 already tracks.
4. **Baseline choice, then capture.** Only after 1–3: choose `v1.7.0` (or a smaller honest target such as `v1.5.x`) and write the ADR that advances the baseline; only then do frozen captures at the new revision. Per ADR 0024 and ADR 0075, evidence must be captured **at** the new revision — a `v1.3.0` capture cannot back a `v1.7.0` claim.
5. **Cost note for the decision.** The C++ ledger has 1,464 rows keyed to `v1.3.0` observations; a baseline move re-opens verification, not merely implementation. That cost belongs in the ADR's rationale.

**In-flight target unchanged.** Until the owner decides, work continues against `pi-v1.3.0` / ADR 0075 scope; see [goals](goals.md), [baseline timeline](baseline-timeline.md) and the [TUI route batches](tui-route-batches.md) record.

Related: [index](index.md), [open questions](open-questions.md), [evidence and delivery history](evidence-and-delivery-history.md).
