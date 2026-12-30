---
wip: true
---

# Working on Burroughs

*For contributors: where the project's records are, how conformance is asked, and how the gates run. This page is
drawn from the repository as of `v0.26.0`, at 3ef7258. The repository's own files win where they disagree, and the [contract](https://github.com/scttfrdmn/burroughs/blob/main/docs/burroughs-contract-v0.1.md)
is normative.*

## Reading the repository

- **[`docs/burroughs-contract-v0.1.md`](https://github.com/scttfrdmn/burroughs/blob/main/docs/burroughs-contract-v0.1.md)**
  is the normative host contract. Start there.
- **[`docs/decisions/`](https://github.com/scttfrdmn/burroughs/tree/main/docs/decisions)** holds the accepted
  decision records (ADRs). A design choice gets one before it gets code, and each record's `Status:` line cites the
  approval it rests on.
- **[`docs/laws/`](https://github.com/scttfrdmn/burroughs/tree/main/docs/laws)** holds the project's disciplines,
  grouped by family. Each law carries its specimen and the finding that minted it.
- **[`CLAUDE.md`](https://github.com/scttfrdmn/burroughs/blob/main/CLAUDE.md)** is the implementation agent's brief:
  the phase ladder, where work is tracked, and the behaviours that change what a pull request does. It is a pointer
  page, not the corpus.
- **[`CHANGELOG.md`](https://github.com/scttfrdmn/burroughs/blob/main/CHANGELOG.md)** says what landed, newest first.
  Gate flips are **Added** and graves are **Fixed**, each beside its issue.

**The README's examples are executed.** `TestREADMETranscriptIsExecutable` runs every `burroughs` line in the README's
transcript through the CLI's own dispatcher and compares the output and the exit code. `TestREADMEGoBlocksAreRealCode`
requires every Go block there to appear in compiled code. `examples/add/add.wasm` is committed so a fresh clone needs
one command, and it is derived: `go run ./examples/add/gen.go` re-assembles it from `add.wat` with the engine's own
assembler, and `TestExampleWasmIsDerivedFromItsWat` holds the two equal.

**Project state lives in GitHub, not in files.** Milestones are the phase ladder, issues are the units of work, and
issues labelled `type:grave` are the graveyard: bugs found, each with the lesson in its closing comment.

## The gates

- **`make ci`** is the gate a change must pass before it is reported. It runs `make check`'s gates plus the ones
  `check` does not: the race detector, the no-skip run (`strict`), the opcode and keyword drift checks, the
  witnesses, the citation, closing-keyword and spacing sweeps, and the vulnerability scan.
- **`make check`** is the fast inner loop: format check, build, vet, lint, the tests (default, end-table and, since
  `v0.25.0`, `burroughs_compiler` builds) and dead-code. On success it prints the gates it did **not** run, so its green cannot be mistaken for `ci`'s.
- **The toolchain is pinned exactly**, by `go.mod`'s `toolchain` line. The Makefile exports `GOTOOLCHAIN` from it,
  and `make toolchain-check` fails if the version that actually ran is a different one, so a green gate means green
  on the pinned toolchain.
- A test named on the Windows lane's [triage map](https://github.com/scttfrdmn/burroughs/blob/main/.github/windows-triage.tsv)
  is a known portability gap with an open issue. Windows is measured and not supported, and a failure the map does
  not name is new, so it is classified and filed before the next merge.

## Conformance

The upstream WebAssembly spec test suite is the oracle. The project quotes no figure from it in prose, because a
count typed into a document rots. Ask the instrument instead:

``` { .console .fragment }
$ make spec-tests                                    # vendor the suite (gitignored)
$ go test ./internal/spec/ -run TestPhase1Files -v   # print the board
$ make conformance                                   # assert it, both lanes
```

The board prints per-file counts, a total, and the failure buckets in size order. There are five verdicts, and the
distinctions between them are the point (decision 0010):

- **pass:** the engine answered, and the answer was right.
- **fail:** the engine answered, and the answer was wrong. This column is the work plan.
- **gated:** the engine could answer, but a proposal's gate is off in this build. This is absence by configuration.
- **unimplemented:** the harness asked, and the engine has no component to answer with. This is absence by
  construction. The board's bound on it is zero.
- **unsupported:** the harness cannot ask, because no command kind recognizes the form. This bound is zero too. A
  zero here is a fact about the harness's vocabulary, not an engine milestone.

`make conformance` runs the spec and binary packages' tests over the vendored suite. They read the default board,
each default-off gate on its own lane, the threads and stack-switching lanes, and an all-gates-on lane where the
`gated` count must be zero. It refuses to run without the vendored suite, because a suite that skips passes by asking nothing.

**Since `v0.21.0`, the two upstream suites for the component model are fetched by their own targets**, each at its
own pin: `make cm-tests` vendors WebAssembly/component-model's `test/`, which `TestComponentModelSuite` in
`internal/spec` reads, and `make wasi-tests` vendors wasi-testsuite's `wasm32-wasip3` tests, which
`TestWASIP3SuiteMatchesUpstreamExpectations` in `cmd/burroughs` drives through the CLI. Each lane holds every
non-pass to a mapped row: the first to its triage map (ADRs 0172 and 0175), the second to
`cmd/burroughs/testdata/wasip3-expectations.tsv` (ADR 0169). `make ci` fetches both.

**Since `v0.24.0`, the census of contract §§2–8 is a registry with a control** (ADR 0191).
`internal/testenv/testdata/host-clause-census.tsv` has one row per clause and `GOOS=wasip3` profile, each a
requirement naming its witness test or an extension with its reason, and `TestEveryHostClauseIsCensused`, in
`internal/testenv/census_test.go`, reads the clause IDs from the contract and refuses a missing row, a missing
witness, or a witness with no `NEUTER` line. A clause added to §§2–8 fails it until the registry has its rows; amending an
existing clause's text does not.

**Since `v0.25.0`, the compiler tier has its own lane** (ADR 0203). `make test-compiler` runs the tree under the
`burroughs_compiler` build tag, in `check`'s gates and on every leg of CI's `build` job. It holds a floor, per
platform, on the number of core-board modules the tier compiles, and its comparison arm runs every core-board
invocation with the tier off and on. Since `v0.26.0` the floor is 865 on darwin/arm64, linux/arm64 and linux/amd64,
and 0 on every platform the tier declines, so every leg of the `build` job runs compiled code, x86-64 Linux's
included. Its seeded wrong answer, the `burroughs_compiler_seeded` tag, fails rows and names them, on both ISAs.

## Shared lab hardware

Everything above runs locally with nothing but a Go toolchain. Cross-architecture checks and recorded benchmarks run
on shared lab machines, which carry several projects at once, so **every run on them goes through that host's
[pueue](https://github.com/Nukesor/pueue) queue.** Contention then waits, instead of moving somebody's numbers.

- **`measured`** has one slot, for anything whose timing is recorded, compared or committed.
- **`build`** is wide, for compiles, unit tests and lint. Its results are not measurements.

A group excludes only its own tasks. A long `build` job therefore shares the machine with a `measured` one, and a
recorded figure must also check the host's other groups. A two-arm benchmark is submitted as one task, so another
project's job cannot land between its rounds. The host, group, task id and how busy the box was are recorded beside
the numbers.

Since `v0.25.0` two more measurements go that way, each as one task in janus's `measured` group: `make lab-xbench`,
the cross-engine harness for v5's method (ADR 0196), and `make lab-xthreads`, the thread-scaling runner (ADR 0199).
`make xbench` and `make xthreads` are their local halves: each checks every arm's output and times nothing. Since
`v0.26.0` `xbench` has a tier arm, which refuses any program that did not run whole on the tier, by the reach a
tagged CLI prints on stderr when `BURROUGHS_COMPILER_REPORT` is set.
