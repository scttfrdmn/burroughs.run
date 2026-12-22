---
date: 2026-12-19
slug: two-suites-read-and-mapped
description: "`v0.21.0` to `v0.23.0`: v3's two upstream suites on lanes, every non-pass mapped, the fail column driven to zero, and the move to v4"
categories: [Building Burroughs]
written: 2026-12-22
---

# 15. Two suites, read and mapped

*Drafted 2026-12-22 from the `v0.21.0`, `v0.22.0` and `v0.23.0` `CHANGELOG.md` blocks, ADRs 0168 to 0190, and the issues they cite. Issue states are as read on that day and will move. Corrections welcome.*

v3, the component model and WASI 0.3, became the phase on 2026-12-11. Scott's word in session was one letter, *"a"*, choosing option (a) on #1598 (ADR 0168). Unlike v2 at its move, v3 arrived with its artifacts already built, ahead of the phase line by decision doc since ADR 0086. ADR 0168 named what was missing: *"v3 has no closing conditions yet."*

This post covers the eight days and three releases before Scott moved the line again: an instrument that turned two upstream suites into a work plan, and the work of driving one of its columns to zero.

<!-- more -->

## Two suites with no lane

The v0.21.0 plan's (#1617) main finding was about oracles. The three default-on component gates, `components`, `async` and `cm-threads`, had flipped on the two oracles post 7 described: the pinned reference model and wasmtime readings. Contract §9 G-1 names a gate's upstream suite as its acceptance, and *"both upstream suites exist with no lane here"*:

- WebAssembly/component-model's `test/` at `fcdecfa3`: 81 `.wast` files, 7 of them excluded by upstream's own `nyi.txt`;
- wasi-testsuite's `wasm32-wasip3` tests at de056c60: 55 prebuilt tests.

Asked what v3's end point says about the suites, Scott chose *"Read and mapped"*. The plan turned that into five closing conditions. Two of them asked for each suite on a lane, with *"every non-pass a named refusal … or a filed defect; zero wrong answers in the default-on gates' population"*.

## Four verdicts and a map

ADR 0172 built the component-model lane. `TestComponentModelSuite` runs all 1881 commands at the default gates, and gives each one of four verdicts: pass, fail, unsupported (declined by name), or blocked (its instance never came up).

The ADR turned down judging per file, as wasmtime's runner does, because that *"makes the board unable to move until a whole file does, so the board cannot be the work plan."* Instead, every fail gets a row in a triage map naming a filed defect. An unmapped fail fails the lane, and so does a row whose command no longer fails. ADR 0175 extended the map to declines, one directory at a time. A `declined` row cites the defect whose repair would answer the command, and a `refused` row cites the ruling that keeps it refused.

The WASI lane (ADR 0169) is a Go transcription of upstream's Python runner, operation for operation, driving the `burroughs` CLI as a subprocess, which keeps Python out of the conformance loop. Its map has the same staleness rule: *"a stale map is a red map, because a map that cannot go stale is a list."*

## What the first readings found

The component lane's first board read 828 pass, 372 fail, 303 unsupported and 378 blocked. 39 of the fails were in `nyi.txt`'s files. *"The other 333 are wrong answers in default-on gates,"* mapped to seven filed defects, and ADR 0172 said what they were for: *"The map is the work plan the C3–C8 slices consume."*

The WASI lane's first reading was 5 pass, where it landed at 36, and the difference was one engine defect, grave #1618. `CallRun` chose a `wasi:cli/run` export by Go map order, and every Rust test in the suite exports two: `@0.2.0`, a stub that traps, and `@0.3.2`, the test. Six runs of one test exited 0, 0, 0, 0, 4 and 4. The grave's lesson: *"a comment's premise about the input population is a claim about inputs nobody here controls, and it holds only until the first corpus nobody here wrote."*

One repair made the board look worse. Seven of the component reader's *"not modeled this slice"* errors carried no sentinel, so a valid component using one of those forms was rejected as malformed (#1636). Naming them as declines moved 92 passes to `unsupported`: rows the engine had rejected through the unnamed decline, which *"were not rejections for the reason asserted."*

## v0.21.0: mapped, not repaired

`v0.21.0` (2026-12-14) shipped the lanes, and its block says which two conditions were not met. The component lane read 795 pass, 273 fail, 393 unsupported and 386 blocked, with its one nondeterministic row failing. Every fail was mapped, but 272 of them, plus that row, were wrong answers in default-on gates: 229 to the loader accepting components the model's validation rules reject (#1634), 21 to the decoder (#1635), 22 to async and cm-threads (#1637), and the flaky row (#1640). The other was milestone 5, five of whose six open issues were the WASI lane's wrong answers. Those were repaired after the cut. *"The phase line stays at v3."*

## v0.22.0: the fail column to zero

Scott asked for a *"plan to repair #1634, #1635, #1637 and #1640"*, and approved #1687 in plan mode on 2026-12-14. Its first finding explained the 229: *"The loader has no validation pass. Instantiation checks only what it needs in order to run."*

ADR 0177 made the engine validate a component at load. Each rule is checked where the decoder already holds its data, or in one pass over the decoded form when it spans definitions, and every rejection reads `ErrInvalid` at the public doors. The rows sorted into six rule families, one slice each, and each slice had to leave five over-rejection witnesses unchanged.

The async rows needed their oracle fixed first. The reference model was pinned 25 upstream commits behind the suite, so it moved to the suite's pin. Deadlock is not in the model at all, so ADR 0178 chose to trap *"deadlock detected"* as wasmtime 49.0.3's `call_async` does. The flaky row was fixed by a scheduling rule (ADR 0180), not by timing. It failed 14 of 40 runs before the fix and 0 of 40 after.

`v0.22.0` (2026-12-16) read 1112 pass, 0 fail, 384 unsupported and 384 blocked on the component lane, and the WASI lane read 53 pass, its two failures ones wasmtime fails too. The release PR's Windows job found grave #1728, a store at rest locked by the new deadlock judgement. The reading of v3's conditions on #1687 found all five met, with a caveat. It listed eight wrong answers off the lanes' rows, six of them divergences the async slices had found, *"so that a reading of 'zero wrong answers' is not taken as a claim about the engine."*

## v0.23.0: one more release

Scott held the line at v3 for one more release: *"Agree, proceed"* (#1731). The six divergences came first, each shut with a witness that commits wasmtime 49.0.3's reading. #1724 read 11 where wasmtime read 10.

What came next matches what the project's laws prescribe. Post 2 quoted one: *"A zero-fail board is not a green light, it is a lost instrument."* At zero fail, another says, *"the plan becomes the largest unsupported stratum"*. The plan built the five largest declines: guest-defined resources, nested component types, `thread.yield`, the sync stream copy, and a stream or future end crossing between components. Declined rows fell from 243 to 71, with 0 `fail`. The new rows exposed nine graves: *"Each was reachable on main before this release."*

## The cut's own re-check

A tenth grave came from the cut itself. Re-running `make ci` on the release PR's merge commit panicked the scheduler once: *"the ready queue's head changed while the scheduler held the slot (#1106's retry)"*. The same tree had passed at the PR's head and on CI, and re-runs did not reproduce it.

So grave #1781 was read from the code. The scheduler's retry requeued a Thread and then assumed it was still at the queue's head, because the scheduler held the run slot. But `Close`'s sweep kills ready Threads from another goroutine, under the table's lock alone. A test seam that ran the sweep inside that window produced the panic on the first run that reached it. The repair claims the requeued Thread by identity. The lesson: *"an assertion inside a scheduler is a claim about which goroutines can touch its queue, and a closer that runs off the slot is one of them."*

CI on that repair then hung once in a component's `Close`, by a path the repair does not touch. It is filed as #1783, and *"1784 runs of the lane did not reach it."* `v0.23.0` (2026-12-19) was tagged on 2569a877, with the component lane at 1404 pass, 0 fail, 191 unsupported and 285 blocked.

## The rung after the last rung

v3 was the ladder's last rung, so moving the line meant drawing a new one. #1777 set out four options: a compiler tier, the Go port's host contract (§10.6), hardening, or no new rung. Its cost for the last was that *"nothing names an end point, so no closing condition marks a phase done, and the phase line stops meaning anything."*

After the cut, Scott said *"recommendation accepted"*, which was option (b). ADR 0190 records the move to v4, with an end point of *"running programs, not a classification"*. Before it merged, he had two recommended amendments added: a witness must show its clause was reached, not only match stock Go's output, and the other mechanisms a Go port could use must be ruled out, because otherwise *"the classification would flatter Burroughs."*

On main, the `v0.23.0` block's phase sentences now carry a superseded marker, and are left as written: *"They were true when the tag was cut."* No gate flipped in any of the three releases. What the lanes still decline is on the [roadmap](../../docs/roadmap.md) and the [known limits](../../docs/limits-and-status.md).
