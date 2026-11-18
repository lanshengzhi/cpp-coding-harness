include_guard(GLOBAL)

# Orchestration include: top-level CMakeLists.txt only (relies on CMAKE_CURRENT_SOURCE_DIR = repo root).

    cch_add_supported_build_policy_test("accept-gcc" TRUE "")
    cch_add_supported_build_policy_test("accept-clang" TRUE "")
    cch_add_supported_build_policy_test("reject-cross-build" FALSE "Cross-compilation is unsupported")
    cch_add_supported_build_policy_test("reject-operating-system" FALSE "native Linux")
    cch_add_supported_build_policy_test("reject-architecture" FALSE "x86-64")
    cch_add_supported_build_policy_test("reject-libc" FALSE "glibc")
    cch_add_supported_build_policy_test("reject-generator" FALSE "Ninja generator")
    cch_add_supported_build_policy_test("reject-ninja-version" FALSE "Ninja 1.11 or newer")
    cch_add_supported_build_policy_test("reject-unity" FALSE "Unity Build")
    cch_add_supported_build_policy_test("reject-gcc-version" FALSE "GCC 16.x")
    cch_add_supported_build_policy_test("reject-clang-version" FALSE "Clang 22.x")
    cch_add_supported_build_policy_test("reject-clang-build-role" FALSE "build role requires GCC 16.x")
    cch_add_supported_build_policy_test("reject-clang-release" FALSE "requires a Debug configuration")
    cch_add_supported_build_policy_test("accept-sanitizer-address-undefined" TRUE "")
    cch_add_supported_build_policy_test("accept-sanitizer-thread" TRUE "")
    cch_add_supported_build_policy_test("reject-unknown-sanitizer" FALSE "Unknown CCH_SANITIZER entry")
    cch_add_supported_build_policy_test("reject-sanitizer-combination" FALSE "cannot be combined")
    cch_add_supported_build_policy_test("reject-duplicate-sanitizer" FALSE "Duplicate CCH_SANITIZER entry")
    cch_add_supported_build_policy_test("reject-dependency-fallback" FALSE "outside the pinned vcpkg prefix")
    cch_add_supported_build_policy_test("reject-missing-vcpkg-toolchain" FALSE "pinned vcpkg toolchain")
    cch_add_supported_build_policy_test("reject-vcpkg-manifest-install" FALSE "manifest installation is required")
    cch_add_supported_build_policy_test("reject-vcpkg-host-triplet" FALSE "host triplet")
    cch_add_supported_build_policy_test("accept-vcpkg-in-tree-overlays" TRUE "")
    cch_add_supported_build_policy_test("reject-vcpkg-overlays" FALSE "overlay ports")
    cch_add_supported_build_policy_test("reject-vcpkg-overlay-triplets" FALSE "overlay triplets")
    cch_add_supported_build_policy_test("reject-vcpkg-chainload-toolchain" FALSE "chainloaded toolchains")

    # Parity Architecture Gate (ADR 0039). The Python validator uses only the
    # standard library and Python 3.12+; it is a system tool, not a vcpkg
    # dependency. The unit case exercises the strict manifest, the
    # direct-include lexer and canonical resolution, compile-context,
    # depfile-evidence, and evidence-producer rules directly; the fixture case
    # configures a minimal legal fixture, an illegal cross-Owner target-edge
    # fixture, and a set of poison-source fixtures end to end and asserts the
    # stable rule-ID rejections (PARITY-2001, PARITY-4xxx, PARITY-6001).
    find_package(Python3 3.12 COMPONENTS Interpreter REQUIRED)
    add_test(
        NAME cch_parity_gate_unit
        COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/parity_gate_test.py
    )
    set_tests_properties(cch_parity_gate_unit PROPERTIES
        LABELS "architecture;parity-gate;issue448;issue449;issue470;issue480;spec")

    # Include resolution and Owner role ownership at their join point (#658).
    # One <cch/tui/...> header resolves to `cch_tui` everywhere; only the
    # declaring target's role decides whether the edge is legal, including
    # when the directive arrives through a forced include or PCH input. The
    # assertions live with the other Parity Gate unit cases, so they are
    # selected by class name into their own focused case.
    add_test(
        NAME cch_includes_are_resolved_and_checked_with_role_ownership
        COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/parity_gate_test.py
            IncludeRoleOwnershipTest
    )
    set_tests_properties(cch_includes_are_resolved_and_checked_with_role_ownership PROPERTIES
        LABELS "architecture;parity-gate;issue658;spec")

    add_test(
        NAME cch_warning_gate_unit
        COMMAND ${Python3_EXECUTABLE} ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/WarningGateTest.py
    )
    set_tests_properties(cch_warning_gate_unit PROPERTIES
        LABELS "architecture;parity-gate;issue499;spec")

    add_test(
        NAME cch_parity_gate_fixture
        COMMAND
            ${CMAKE_COMMAND}
            -DCCH_SOURCE_DIR=${CMAKE_CURRENT_SOURCE_DIR}
            -P ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/ParityGateTest.cmake
    )
    set_tests_properties(cch_parity_gate_fixture PROPERTIES
        LABELS "architecture;parity-gate;issue448;issue449;issue470;issue480;spec")

    # Production build-phase Gate self-check (ADR 0039; issue #470): run the
    # same fail-closed build-phase Gate against the production evidence
    # (manifest, index, direct-include evidence, compile commands, and fresh
    # depfile evidence) and assert it passes. This proves the production
    # repository satisfies every manifest rule after package contraction and
    # that the deterministic machine-readable report is written. It is the
    # CTest entry point's enforcement of the build-phase Gate (#1249); the
    # `cch_parity_gate_build` target runs the same cycle for callers that gate
    # a build; Ninja is idle during both.
    add_test(
        NAME cch_parity_gate_production_build
        COMMAND
            ${CMAKE_COMMAND}
            -DCCH_PARITY_GATE_SCRIPT=${CMAKE_CURRENT_SOURCE_DIR}/cmake/parity/parity_gate.py
            -DCCH_PARITY_MANIFEST=${CMAKE_CURRENT_SOURCE_DIR}/cmake/parity/manifest.json
            -DCCH_PARITY_INDEX=${CMAKE_BINARY_DIR}/parity-ownership-index.json
            -DCCH_PARITY_DIRECT_INCLUDES=${CMAKE_BINARY_DIR}/parity-direct-includes.json
            -DCCH_PARITY_COMPILE_COMMANDS=${CMAKE_BINARY_DIR}/compile_commands.json
            -DCCH_PARITY_PROJECT_ROOT=${CMAKE_CURRENT_SOURCE_DIR}
            -DCCH_PARITY_DEPFILES=${CMAKE_BINARY_DIR}/parity-build-gate-depfiles.json
            -DCCH_PARITY_REPORT=${CMAKE_BINARY_DIR}/parity-build-gate.json
            -DCCH_PARITY_NINJA_DEPS=${CMAKE_BINARY_DIR}/.ninja_deps
            -DCCH_PARITY_EXTERNAL_INCLUDE_ROOTS=${CCH_PARITY_EXTERNAL_INCLUDE_ROOTS}
            -P ${CMAKE_CURRENT_SOURCE_DIR}/cmake/parity/run-build-gate.cmake
    )
    # The Gate self-check rewrites the shared build-gate depfile evidence in
    # this build tree while the staged-install case's `cmake --install` reads
    # it; the shared RESOURCE_LOCK serializes the two under the parallel
    # ctest default (#734).
    set_tests_properties(cch_parity_gate_production_build PROPERTIES
        LABELS "architecture;parity-gate;issue470;issue480;spec"
        RESOURCE_LOCK "cch-parity-build-gate-evidence")

    # Evidence-publication atomicity (issue #734): the build-phase Gate
    # artifacts are shared by concurrent Gate processes — this self-check and
    # the `cmake --install` gate run the same record+validate cycle against
    # one build directory — so publication must be atomic and a reader must
    # never observe a partially written evidence document.
    add_test(
        NAME cch_parity_gate_evidence_atomicity
        COMMAND
            ${Python3_EXECUTABLE}
            ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/GateEvidenceAtomicityTest.py
            --cmake ${CMAKE_COMMAND}
            --source-dir ${CMAKE_CURRENT_SOURCE_DIR}
            --build-dir ${CMAKE_BINARY_DIR}
    )
    set_tests_properties(cch_parity_gate_evidence_atomicity PROPERTIES
        LABELS "architecture;parity-gate;issue734;spec")

    # Build-gate scheduling isolation (issues #1162, #1249; ADR 0039
    # addendum): the build-phase Gate records and re-hashes `.ninja_deps`,
    # which Ninja appends to as every compiling edge finishes, so a Gate
    # edge scheduled inside a build rejects its own evidence with a false
    # PARITY-6002. 49f2a3a7a made "Ninja is idle" structural: the target is
    # outside `all`, nothing depends on it, and callers chain
    # `cmake --build --preset <preset> --target cch_parity_gate_build` after
    # the build it gates. The scheduling authority is the generated build
    # graph, so this case parses build.ninja and asserts the structural
    # properties directly, replaying every pre-fix shape (all-member,
    # shard-dependent, POST_BUILD) as fixtures that must be reported.
    add_test(
        NAME cch_parity_gate_build_scheduling
        COMMAND
            ${Python3_EXECUTABLE}
            ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/BuildGateSchedulingTest.py
            --build-dir ${CMAKE_BINARY_DIR}
    )
    set_tests_properties(cch_parity_gate_build_scheduling PROPERTIES
        LABELS "architecture;parity-gate;issue1162;issue1249;spec")

    # Compiler-gate concurrency accounting (#1044): both the Owner Interface
    # standalone compile and the zero-warning gate spawn their own compiler
    # workers, so they share one explicit budget capped by the measured
    # four-job host ceiling in docs/agents/validation.md (six concurrent jobs
    # were not safe). Each gate reserves that same width from CTest via
    # PROCESSORS, so a default `ctest -j4` serializes the gates instead of
    # stacking their workers on top of sibling tests.
    cmake_host_system_information(RESULT CCH_COMPILER_GATE_JOBS QUERY NUMBER_OF_LOGICAL_CORES)
    if(NOT CCH_COMPILER_GATE_JOBS)
        set(CCH_COMPILER_GATE_JOBS 4)
    endif()
    if(CCH_COMPILER_GATE_JOBS GREATER 4)
        set(CCH_COMPILER_GATE_JOBS 4)
    endif()
    if(CCH_COMPILER_GATE_JOBS LESS 1)
        set(CCH_COMPILER_GATE_JOBS 1)
    endif()

    # Owner Interface standalone compile (ADR 0039; #469): every Owner
    # Interface header compiles alone with the include path restricted to its
    # declared package interface dependencies (own root, support, legal direct
    # Owner dependencies). No third-party or private root is provided, so
    # third-party leakage, private paths, and undeclared Owner edges fail.
    add_test(
        NAME cch_owner_interface_standalone
        COMMAND
            ${Python3_EXECUTABLE}
            ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/owner_interface_standalone.py
            --compiler ${CMAKE_CXX_COMPILER}
            --manifest ${CMAKE_CURRENT_SOURCE_DIR}/cmake/parity/manifest.json
            --project-root ${CMAKE_CURRENT_SOURCE_DIR}
            --jobs ${CCH_COMPILER_GATE_JOBS}
    )
    set_tests_properties(cch_owner_interface_standalone PROPERTIES
        LABELS "architecture;parity-gate;issue469;spec"
        PROCESSORS ${CCH_COMPILER_GATE_JOBS})

    # Zero-compiler-warning gate (issue #492): recompiles every project-owned
    # compile command from the generated compile_commands.json with the
    # project's own `-Wall -Wextra -Wpedantic` profile plus `-Werror` (and
    # `-fsyntax-only`), failing closed on any diagnostic in the production or
    # test source graph. CODING_STANDARDS.md §14 keeps compiler diagnostics
    # as review findings without warnings-as-errors in the normal build; this
    # gate makes the "zero warnings" requirement enforceable against
    # regressions. Requires the build to have produced compile_commands.json;
    # the build-phase Gate custom target is already a prerequisite of every
    # test shard.
    add_test(
        NAME cch_warning_gate
        COMMAND
            ${Python3_EXECUTABLE}
            ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/warning_gate.py
            --compile-commands ${CMAKE_BINARY_DIR}/compile_commands.json
            --project-root ${CMAKE_CURRENT_SOURCE_DIR}
            --exclude-root ${CCH_PARITY_EXTERNAL_INCLUDE_ROOTS}
            --jobs ${CCH_COMPILER_GATE_JOBS}
    )
    set_tests_properties(cch_warning_gate PROPERTIES
        LABELS "architecture;build;issue492;spec"
        PROCESSORS ${CCH_COMPILER_GATE_JOBS}
        TIMEOUT 900)

    # Registration regression for the shared compiler budget (#1044): the
    # fixture configures this file in a throwaway project and asserts that
    # the actual CTest JSON carries the bounded --jobs count and the matching
    # PROCESSORS property for both gates. It never runs either gate, so it
    # adds no compile work to the suite.
    add_test(
        NAME cch_architecture_compiler_budget_registration
        COMMAND
            ${Python3_EXECUTABLE}
            ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/architecture_registration_test.py
            --cmake ${CMAKE_COMMAND}
            --ctest ${CMAKE_CTEST_COMMAND}
            --source-dir ${CMAKE_CURRENT_SOURCE_DIR}
    )
    set_tests_properties(cch_architecture_compiler_budget_registration PROPERTIES
        LABELS "architecture;build;issue1044;spec")

    # Pike PTY helper `kill` identity lookup (issue #1044). The helper records
    # `broker_starttime` / `child_starttime`; this Python-only case drives the
    # real `cmd_kill` against real state and processes and fails if a start time
    # is looked up as `<pidkey>_starttime`. It adds no C++ compile work and
    # takes no place in the compiler-gate worker budget.
    add_test(
        NAME cch_pike_tui_helper_kill_identity
        COMMAND ${Python3_EXECUTABLE}
            ${CMAKE_CURRENT_SOURCE_DIR}/tests/architecture/PikeTuiHelperKillTest.py
    )
    set_tests_properties(cch_pike_tui_helper_kill_identity PROPERTIES
        LABELS "architecture;harness;issue1044;spec")
