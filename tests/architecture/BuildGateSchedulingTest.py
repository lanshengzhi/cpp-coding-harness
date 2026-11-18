#!/usr/bin/env python3
"""The build-phase Gate must not be scheduled inside a build (issues #1162, #1249).

The build-phase Parity Architecture Gate records its depfile evidence from
Ninja's `.ninja_deps` log and re-hashes that log while validating, and Ninja
appends to that log as every compiling edge finishes, so a Gate command that
runs while any compiling edge is still ahead of it observes its own evidence
change and rejects it with a false `PARITY-6002` (#1162). Before 49f2a3a7a the
Gate was scheduled inside builds three ways: as a member of `all`, as a
dependency of every test shard, and as the composition executable's POST_BUILD
step (ADR 0039 addendum, issue #1249). The fix made "Ninja is idle when the
Gate runs" structural: `cch_parity_gate_build` is outside `all`, nothing
depends on it, and its command runs only in a build invocation of its own.

The scheduling authority is the generated `build.ninja`, so this test parses
the build graph of the configured tree and asserts the structural properties
directly:

1. no build edge lists a Gate target among its inputs — `all` included, and
   order-only inputs included (the target was a member of `all` before the
   fix, so an ordinary parallel build scheduled the Gate amid compilation,
   and every test shard depended on it, so a shard build scheduled the Gate
   next to that shard's compilation);
2. no build edge other than the Gate's own command edge runs the Gate script,
   by `cmake/parity/parity_gate.py` or `cmake/parity/run-build-gate.cmake`
   reference (the composition executable carried the Gate as a POST_BUILD
   step before the fix, so the Gate ran while sibling edges compiled);
3. the Gate target edge exists, is driven by a command edge that runs the
   Gate script, and carries a production closure as inputs, so the standalone
   invocation `cmake --build <dir> --target cch_parity_gate_build` first
   brings the production closure up to date and then runs the only remaining
   edge.

Every pre-fix shape is replayed as a synthetic graph fixture that must be
reported, so the check separates a re-mixed Gate from the isolated one rather
than asserting an incidental spelling. A renamed or relocated Gate target or
script fails closed (the target edge or the script reference is missing), so
a rename is a deliberate contract change that updates this test with it.

Uses only the Python standard library and requires Python 3.12 or newer.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path
import sys
from typing import NamedTuple, Optional

GATE_TARGET = "cch_parity_gate_build"
GATE_COMMAND_EDGE = "CMakeFiles/cch_parity_gate_build"

# Any edge that runs the record-and-validate cycle invokes the checked-in
# Gate script (directly or through the runner), so matching both paths
# catches the shapes the generator produces, including a POST_BUILD step.
# An invocation routed through a copied or variable-indirected path is not
# matched here; it stays bounded by the fail-closed checks on the Gate's own
# edge below, which a moved or renamed script cannot satisfy silently.
GATE_SCRIPT_SUFFIXES = ("cmake/parity/parity_gate.py", "cmake/parity/run-build-gate.cmake")

_BINDING_RE = re.compile(r"^([A-Za-z0-9_.-]+)\s*=\s*(.*)$")


class Edge(NamedTuple):
    """One `build` statement: its outputs, inputs, rule, and executable text.

    The executable text joins every binding the edge's rule expands into its
    command (`command`/`COMMAND`, `PRE_BUILD`, `PRE_LINK`, `POST_BUILD`), so a
    Gate attached as a POST_BUILD step is seen here exactly as ninja runs it.
    """

    outputs: list[str]
    implicit_outputs: list[str]
    rule: str
    explicit_inputs: list[str]
    implicit_inputs: list[str]
    order_only_inputs: list[str]
    command: str

    def all_inputs(self) -> list[str]:
        return self.explicit_inputs + self.implicit_inputs + self.order_only_inputs


def _split_outputs(outputs_part: str) -> tuple[list[str], list[str]]:
    """Split a build statement's output section into explicit and implicit."""
    sections = outputs_part.split("|")
    outputs = sections[0].split()
    implicit_outputs = sections[1].split() if len(sections) > 1 else []
    return outputs, implicit_outputs


def _parse_build_line(build_line: str) -> Edge:
    """Parse a `build <outputs>: <rule> <inputs>` line into a commandless Edge."""
    outputs_part, _, inputs_part = build_line.partition(":")
    outputs, implicit_outputs = _split_outputs(outputs_part)
    head, separator, order_only_part = inputs_part.partition("||")
    sections = head.split("|")
    rule_and_explicit = sections[0].split()
    rule = rule_and_explicit[0] if rule_and_explicit else ""
    explicit_inputs = rule_and_explicit[1:]
    implicit_inputs = sections[1].split() if len(sections) > 1 else []
    order_only_inputs = order_only_part.split() if separator else []
    return Edge(outputs, implicit_outputs, rule, explicit_inputs, implicit_inputs, order_only_inputs, "")


# Every binding a generated rule may expand into the edge's command: the
# command itself plus the CMake-attached PRE_BUILD/PRE_LINK/POST_BUILD steps.
EXECUTABLE_BINDING_KEYS = ("command", "COMMAND", "PRE_BUILD", "PRE_LINK", "POST_BUILD")


def parse_build_ninja(text: str) -> list[Edge]:
    """Parse every `build` statement of a ninja file into an Edge.

    A binding value ending in `$` continues on the next line, which ninja
    joins after stripping that line's leading whitespace; the same parser
    covers generated single-line commands and wrapped ones.
    """
    edges: list[Edge] = []
    pending_edge: Optional[Edge] = None
    pending_bindings: dict[str, str] = {}
    pending_key: Optional[str] = None

    def finish() -> None:
        nonlocal pending_edge, pending_bindings, pending_key
        if pending_edge is None:
            return
        command = " ".join(
            pending_bindings[key] for key in EXECUTABLE_BINDING_KEYS if pending_bindings.get(key)
        )
        edges.append(pending_edge._replace(command=command))
        pending_edge = None
        pending_bindings = {}
        pending_key = None

    for line in text.splitlines():
        if pending_key is not None:
            pending_bindings[pending_key] += line.lstrip(" \t")
            if pending_bindings[pending_key].endswith("$"):
                pending_bindings[pending_key] = pending_bindings[pending_key][:-1]
            else:
                pending_key = None
            continue
        if line.startswith("build "):
            finish()
            pending_edge = _parse_build_line(line[len("build "):].strip())
            continue
        if pending_edge is not None and line.startswith((" ", "\t")):
            match = _BINDING_RE.match(line.strip())
            if match:
                key, value = match.group(1), match.group(2)
                if value.endswith("$"):
                    value = value[:-1]
                    pending_key = key
                pending_bindings[key] = value
            continue
        if not line.startswith((" ", "\t", "#")):
            finish()
    finish()
    return edges


def _is_gate_name(token: str) -> bool:
    """A name whose building or dependency schedules the Gate."""
    return _is_gate_command_edge_name(token) or token == GATE_TARGET


def _is_gate_command_edge_name(token: str) -> bool:
    """An output of the command edge that actually runs the Gate."""
    return token == GATE_COMMAND_EDGE or token.endswith("/" + GATE_COMMAND_EDGE)


def gate_isolation_violations(edges: list[Edge]) -> list[str]:
    """Report every way the Gate is scheduled inside the build it gates."""
    violations: list[str] = []
    gate_phony_edges = [edge for edge in edges if GATE_TARGET in edge.outputs]
    gate_command_edges = [
        edge
        for edge in edges
        if any(_is_gate_command_edge_name(output) for output in edge.outputs + edge.implicit_outputs)
    ]
    gate_edges = set(map(id, gate_phony_edges)) | set(map(id, gate_command_edges))

    # 1. The Gate must not be a member of `all`, and nothing may depend on
    #    it: any edge other than the Gate's own whose inputs (order-only
    #    included) list a Gate target schedules the Gate next to compilation
    #    whenever that edge or `all` is built, and the Gate then rejects its
    #    own evidence with a false PARITY-6002. The `all` edge reports under
    #    the all-member kind; every other consumer under the dependent kind.
    for edge in edges:
        if id(edge) in gate_edges:
            continue
        gate_refs = [token for token in edge.all_inputs() if _is_gate_name(token)]
        if not gate_refs:
            continue
        if "all" in edge.outputs:
            violations.append(
                "all-member: the `all` edge lists the Gate target "
                f"{'/'.join(gate_refs)} among its inputs, so an ordinary parallel "
                "build schedules the Gate amid compilation (PARITY-6002 race)"
            )
        else:
            violations.append(
                f"dependent: build edge {' '.join(edge.outputs)} lists the Gate "
                f"target {'/'.join(gate_refs)} among its inputs, so building that "
                "target schedules the Gate next to compilation (PARITY-6002 race)"
            )

    # 2. Only the Gate's own command edge may run the Gate script: any other
    #    edge carrying the command (a POST_BUILD step, a wrapper target) runs
    #    the record-and-validate cycle while sibling edges compile.
    for edge in edges:
        if id(edge) in gate_edges or not edge.command:
            continue
        referenced = [suffix for suffix in GATE_SCRIPT_SUFFIXES if suffix in edge.command]
        if referenced:
            violations.append(
                f"embedded-gate-run: build edge {' '.join(edge.outputs)} runs the "
                f"Gate script ({'/'.join(referenced)}), so the Gate runs while "
                "sibling edges compile (PARITY-6002 race)"
            )

    # 3. The standalone invocation must have something to run and must bring
    #    the production closure up to date first; a renamed or relocated Gate
    #    target or script fails closed here.
    if not gate_phony_edges:
        violations.append(
            f"missing-gate-target: no build edge outputs `{GATE_TARGET}`, so the "
            "standalone gate invocation has nothing to run (a rename is a "
            "contract change; update this test with it)"
        )
        return violations
    for edge in gate_phony_edges:
        closure = [token for token in edge.all_inputs() if not _is_gate_name(token)]
        if not closure:
            violations.append(
                "empty-closure: the Gate target edge carries no production inputs, "
                "so its standalone invocation does not bring the production closure "
                "up to date before the Gate runs"
            )
    if not gate_command_edges:
        violations.append(
            f"missing-gate-command: no build edge outputs `{GATE_COMMAND_EDGE}`, so "
            "the Gate target has no command of its own (a rename is a contract "
            "change; update this test with it)"
        )
    else:
        for edge in gate_command_edges:
            if not any(suffix in edge.command for suffix in GATE_SCRIPT_SUFFIXES):
                violations.append(
                    "gate-command-drift: the Gate command edge does not run the "
                    "checked-in Gate script; a relocated script is a contract "
                    "change (update this test with it)"
                )
    return violations


# Synthetic graphs replaying the pre-fix scheduling shapes (49f2a3a7a) and the
# isolated shape, minimized from the generated build.ninja. Each fixture names
# the exact violations expected, so the checker is proven to separate a
# re-mixed Gate from the isolated one.

_GATE_EDGES = f"""build {GATE_TARGET}: phony {GATE_COMMAND_EDGE} libcch_ai.a pike
build {GATE_COMMAND_EDGE} | ${{cmake_ninja_workdir}}{GATE_COMMAND_EDGE}: CUSTOM_COMMAND libcch_ai.a pike || libcch_ai.a pike
  COMMAND = /usr/bin/cmake -DCCH_PARITY_GATE_SCRIPT=/repo/cmake/parity/parity_gate.py -P /repo/cmake/parity/run-build-gate.cmake
"""

_ISOLATED_GRAPH = f"""build all: phony libcch_ai.a pike cch_tests_agent
build cch_tests_agent: phony CMakeFiles/cch_tests_agent libcch_ai.a
{_GATE_EDGES}"""

_ALL_MEMBER_GRAPH = f"""build all: phony libcch_ai.a pike {GATE_TARGET}
{_GATE_EDGES}"""

_SHARD_DEPENDENT_GRAPH = f"""build all: phony libcch_ai.a pike cch_tests_agent
build cch_tests_agent: phony CMakeFiles/cch_tests_agent libcch_ai.a || {GATE_TARGET}
{_GATE_EDGES}"""

_POST_BUILD_GRAPH = f"""build all: phony libcch_ai.a pike
build pike: CXX_EXECUTABLE_LINKER__pike_Debug CMakeFiles/pike.dir/src/main.cpp.o | libcch_ai.a
  POST_BUILD = cd /repo/build && /usr/bin/cmake -P /repo/cmake/parity/run-build-gate.cmake
{_GATE_EDGES}"""

_EMBEDDED_RECORDER_GRAPH = f"""build all: phony libcch_ai.a pike
build CMakeFiles/pike: CUSTOM_COMMAND libcch_ai.a
  COMMAND = /usr/bin/python3 /repo/cmake/parity/parity_gate.py --record-depfiles evidence.json
{_GATE_EDGES}"""

_NO_GATE_TARGET_GRAPH = """build all: phony libcch_ai.a pike
"""

_EMPTY_CLOSURE_GRAPH = f"""build all: phony libcch_ai.a pike
build {GATE_TARGET}: phony {GATE_COMMAND_EDGE}
build {GATE_COMMAND_EDGE} | ${{cmake_ninja_workdir}}{GATE_COMMAND_EDGE}: CUSTOM_COMMAND
  COMMAND = /usr/bin/cmake -DCCH_PARITY_GATE_SCRIPT=/repo/cmake/parity/parity_gate.py -P /repo/cmake/parity/run-build-gate.cmake
"""

class Fixture(NamedTuple):
    """A synthetic build graph and the violation kinds it must report."""

    name: str
    text: str
    expected: set[str]


FIXTURES: list[Fixture] = [
    Fixture("isolated graph (the contract)", _ISOLATED_GRAPH, set()),
    Fixture("all-member graph (pre-fix)", _ALL_MEMBER_GRAPH, {"all-member"}),
    Fixture("shard-dependent graph (pre-fix)", _SHARD_DEPENDENT_GRAPH, {"dependent"}),
    Fixture("post-build graph (pre-fix)", _POST_BUILD_GRAPH, {"embedded-gate-run"}),
    Fixture("embedded-recorder graph", _EMBEDDED_RECORDER_GRAPH, {"embedded-gate-run"}),
    Fixture("no-gate-target graph", _NO_GATE_TARGET_GRAPH, {"missing-gate-target"}),
    Fixture("empty-closure graph", _EMPTY_CLOSURE_GRAPH, {"empty-closure"}),
]


def check_fixture(fixture: Fixture) -> list[str]:
    """Assert the checker reports exactly the expected violation kinds."""
    failures: list[str] = []
    violations = gate_isolation_violations(parse_build_ninja(fixture.text))
    kinds = {violation.split(":")[0] for violation in violations}
    if kinds != fixture.expected:
        failures.append(
            f"{fixture.name}: expected violations {sorted(fixture.expected) or 'none'}, "
            f"reported {sorted(kinds) or 'none'}:\n"
            + "\n".join(f"  {v}" for v in violations)
        )
    return failures


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--build-dir", required=True, help="configured build directory")
    args = parser.parse_args(argv)

    failures: list[str] = []
    for fixture in FIXTURES:
        failures += check_fixture(fixture)

    build_ninja = Path(args.build_dir) / "build.ninja"
    try:
        text = build_ninja.read_text(encoding="utf-8")
    except OSError as error:
        print(f"build gate scheduling: cannot read {build_ninja}: {error}", file=sys.stderr)
        return 1
    violations = gate_isolation_violations(parse_build_ninja(text))
    for violation in violations:
        failures.append(f"configured build graph ({build_ninja}): {violation}")

    if failures:
        for failure in failures:
            print(f"build gate scheduling: {failure}", file=sys.stderr)
        return 1
    print(
        "build gate scheduling: PASS "
        f"({len(FIXTURES)} fixture graphs separated, the configured graph schedules "
        f"the Gate only in its own invocation)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
