---
wip: true
---

# Roadmap

***Subject to change**. This page states only what is decided or scheduled, without dates.
The authority is the GitHub tracker: milestones are the phase ladder, and an issue joins a milestone when it is
scheduled, not when it is filed. Read on 2026-12-30 (UTC), against `v0.26.0`, after its tag.*

## The phase ladder

The project moves through a sequence of artifacts. Each rung corresponds to sections of the contract:

| Rung | Contract | Artifact | State |
| --- | --- | --- | --- |
| **v0**: interpreter | — | decoder, internal form, validator, interpreter; the MVP core suite green; every Wasm 3.0 gate present with its default a recorded decision | **done**, at `v0.4.0` |
| **v1**: threads + safepoints | §§2–5 | OS-thread spawn, futex wait/notify, engine-native stop-the-world, the §4 boundary memory model and its litmus battery | **done**, closed with `v0.18.0`. Engine mechanism and battery built. Guest-started threads reach the public `wasip1` paths since `v0.12.0`, and a component's own spawn door since `v0.15.0`, behind the default-off `gate:cm-shared-memory`. Since `v0.18.0` a host joins, fault-checks, stops, resumes and closes the threads a `wasip1` guest starts, and a core `Instance` has the same lifecycle; host-started threads and embedder host functions are not built, by Scott's ruling on #657. **`v0.18.0` discharged its closing conditions**, and its milestone, `v1 threads + safepoints`, is closed. |
| **v2**: stack switching | §7 | growable continuation stacks (a `morestack` analog), walkable at a safepoint for a guest GC | **done**, closed with `v0.20.0`: v2 was the phase from 2026-12-04 to 2026-12-11. **Its engine half is built in `v0.19.0`**: the stack-switching proposal decodes, validates, reads as text and runs behind `gate:stack-switching`, which is off by default, and its own suite is green on its lane. Contract §7 S-1, S-2 and S-3 are witnessed behind the gate, and §10.5 is resolved (ADR 0165). Wasm calls no longer recurse on the Go stack (ADR 0162), which is on by default. **Its consumer is reached in `v0.20.0`**: a `wasip1` guest reaches the gate by naming `FeatureStackSwitching` (ADR 0166), and Go programs built by the Phase 4 fork under `burroughsswitch` park their goroutines through `switch` on that path, across agents (ADR 0167). No gate flips. **`v0.20.0` discharged its closing conditions**, read against main on [#1570](https://github.com/scttfrdmn/burroughs/issues/1570). Scott's ruling on [#1598](https://github.com/scttfrdmn/burroughs/issues/1598) counts S-3, the walk, as held by the engine's own map, and he moved the phase line to v3 on 2026-12-11 (ADR 0168). Its milestone, `v2 stack switching`, is closed. |
| **v3**: component model + WASI 0.3 | §6 | batch readiness (`poll_ready`), guest-pulled readiness, a host-owned event loop shared across component instances | **done**, closed with `v0.23.0`: v3 was the phase from 2026-12-11 to 2026-12-19, on Scott's word (ADR 0168). Its artifacts were built ahead of the phase line, by decision doc. **Its closing conditions are set on the `v0.21.0` plan** ([#1617](https://github.com/scttfrdmn/burroughs/issues/1617), with Scott's answer *"Read and mapped"*). Two of them were not met at `v0.21.0`, and **since `v0.22.0` all five are read as met against main** on [#1687](https://github.com/scttfrdmn/burroughs/issues/1687): it repaired the lanes' wrong answers in default-on gates ([below](#done-in-v0220-the-lanes-wrong-answers-repaired)). Scott held the line at v3 for `v0.23.0`, which repaired six async divergences found off the lanes' rows and built the five largest declines ([below](#done-in-v0230-the-async-divergences-repaired-and-the-five-largest-declines-built)), and the five are read as met again on [#1731](https://github.com/scttfrdmn/burroughs/issues/1731). Scott moved the phase line to v4 on 2026-12-19, ruling on [#1777](https://github.com/scttfrdmn/burroughs/issues/1777) (ADR 0190), and its milestone, `v3 component model + WASI 0.3`, is closed. The component model and async ABI are on by default. Since `v0.14.0`, WASI 0.3 is served to a component. Since `v0.15.0`, R-1 is amended so that `waitable-set.wait` and `.poll` discharge `poll_ready`, its cross-agent wake is built, and WASI 0.3 across more than one thread is built behind `gate:cm-shared-memory`, off by default. Since `v0.16.0`, `wasi:filesystem`, `wasi:http` outgoing and incoming, and UDP are served, and R-5 gains an append: a host's call of a component export is a call, not a delivery of readiness. Since `v0.17.0`, serving makes every instance from one loaded form, costs less per request, and lets an instance hold more than one request up to a ceiling whose default is one. Since `v0.18.0`, contract §10.4 is resolved: H-3's guest-visible cancel, its MAY, is the Component Model's own `subtask.cancel`, which the contract calls v3's. Since `v0.21.0`, both upstream suites for the component model are read on lanes with every non-pass mapped, each §6 clause is witnessed on a public path or recorded vacuous with its reason, and §10.2 is resolved (ADR 0173). Since `v0.22.0`, a component is validated at load (ADR 0177), and neither lane has a wrong answer in a default-on gate. Since `v0.23.0`, a guest defines its own resources, a nested component type is read, `thread.yield` and the sync stream copy run, and a stream or future end of a number element crosses between components. |
| **v4**: the Go port's host contract | §10.6, over §§2–8 | each clause of §§2–8 either a reference host requirement, witnessed by a Go program the Phase 4 fork builds, or a Burroughs extension recorded with its reason | **done**: v4 was the phase from 2026-12-19 to 2026-12-22, on Scott's word, ruling on [#1777](https://github.com/scttfrdmn/burroughs/issues/1777) (ADR 0190). v3 was the ladder's last rung, so the ruling drew v4's as well. **A clause is a reference requirement when three things hold:** a Go program the fork builds exercises it on a public path, with stock Go's output as its oracle; the witness shows the clause was reached, since stock Go's `wasip1` port is single-threaded and matching output alone cannot tell a thread from a serialised one; and every other mechanism a Go port could use instead is ruled out with its reason, since the fork's bindings are its own choices. Otherwise the clause is a Burroughs extension. The engine changes only where such a program finds a missing mechanism. **v4's closing conditions are set on the `v0.24.0` plan** ([#1804](https://github.com/scttfrdmn/burroughs/issues/1804), approved by Scott in plan mode on 2026-12-20), with its work rows on milestone 23 (`v4 Go port host contract`), and **all six are [read as met against main](https://github.com/scttfrdmn/burroughs/issues/1804#issuecomment-7938168662)** for the `v0.24.0` cut. Its census classes every clause for a single-agent and a threaded `GOOS=wasip3` port (ADR 0191): 9 requirements and 30 extensions on the first, 19 and 20 on the second, each requirement witnessed on a fork-built Go program ([below](#done-in-v0240-v4s-census)). §10.6 is resolved on Scott's stamp of 2026-12-21 ([#15](https://github.com/scttfrdmn/burroughs/issues/15)), and the same stamp amended §8 M-2's MUST to a SHOULD. Scott moved the phase line to v5 on 2026-12-22, at the v0.25.0 plan's approval (ADR 0195). Since that plan, milestone 23 holds v4's remainder, its track A, which runs beside v5, and the milestone closes when those rows are settled. `v0.25.0` settles all of them but [#1831](https://github.com/scttfrdmn/burroughs/issues/1831), which is carried past its cut, its two order rows mapped `flaky` by the decision recorded on it ([below](#done-in-v0250-v5-opens)), and `v0.26.0` carries it again, waiting on component-model#786. No gate flipped with the move to v4, and none flips in `v0.24.0`, `v0.25.0` or `v0.26.0`. |
| **v5**: a compiler tier | §10.1 | a compiler tier behind a gate, with the interpreter kept as its oracle | **current phase**, since 2026-12-22, on Scott's word in plan mode at the approval of the v0.25.0 plan ([#1845](https://github.com/scttfrdmn/burroughs/issues/1845)): *"Move to v5 at approval"* (ADR 0195, superseding ADR 0190). The rung was drawn on his word of 2026-12-21, ruling on [#1833](https://github.com/scttfrdmn/burroughs/issues/1833) (ADR 0194). Its end point is ADR 0194's, unamended: every suite and lane green on the tier, with no answer differing between the two tiers; every census requirement witness passing on it, on both `wasip3` profiles; and the reference set's programs faster under it than under the interpreter, by a threshold pre-registered before the first measurement. Its flip to default-on would be its own stamped event. **Scott's bar is registered beside the speedup, not instead of it:** parity, single-threaded, with wazero's compiler, with wasmtime as context. Go assembly counts as pure Go, on his answer *"Yes, assembly allowed, no cgo"*, and cgo, a C toolchain and any dependency in the engine's `go.mod` stay excluded (ADR 0195). **v5's first plan was the v0.25.0 plan, and `v0.25.0` carried every row but A2 ([#1831](https://github.com/scttfrdmn/burroughs/issues/1831)), which was carried past the cut** ([below](#done-in-v0250-v5-opens)), with its v5 rows on milestone 25 (`v5 compiler tier`). ADR 0196, its method, pre-registers both thresholds, and B3's baselines are posted on [#1850](https://github.com/scttfrdmn/burroughs/issues/1850): on Set P the interpreter is 74.9× slower than wazero's compiler by geomean. **The tier's form is chosen** (ADR 0202): machine code for amd64 and arm64 from an SSA pipeline ported from wazero's, and the interpreter on every other platform. §10.1 is resolved on Scott's sign-off of 2026-12-27 ([#1851](https://github.com/scttfrdmn/burroughs/issues/1851)). `gate:compiler`'s first slice, under the `burroughs_compiler` build tag, compiled only numeric code with no memory, on arm64 (ADR 0203). **`v0.26.0` runs Go programs on the tier**, on the plan [#1893](https://github.com/scttfrdmn/burroughs/issues/1893), approved by Scott in plan mode on 2026-12-28 with his answers *"Go programs + amd64 + Y"* and *"Defer threads"*, its rows on milestone 25 ([below](#done-in-v0260-the-compiler-tier-runs-go-programs)). Under the tag, a single-agent Go program compiles whole on arm64 Linux and macOS and on amd64 Linux (ADRs 0204 and 0205), and Set P runs on it. Y's first reading is posted on [#1904](https://github.com/scttfrdmn/burroughs/issues/1904): the tier's time is 1.340× wazero's compiler's on Set P by geomean, against 1.10, reported and not judged. The gate stays off, and a default build does not contain the tier. **v5's end point is not reached:** threads stay the interpreter's, by Scott's answer, so Set R and threshold X are not read on the tier. No gate flipped with the move, in `v0.25.0` or in `v0.26.0`, and no rung is drawn after v5. |

Engine releases are `0.x` minors. A minor carries no milestone claim of its own: ADR 0004's 2026-08-28 amendment
decoupled the digit from the milestone mapping, so what a release claims is written in its own changelog block.
`1.0.0` is reserved and is not on this page.

## Next: not yet planned

No release milestone after `v0.26.0` exists on the tracker. `v0.26.0` is the latest release, on its CUT issue
[#1894](https://github.com/scttfrdmn/burroughs/issues/1894), and its release notes are dated 2026-12-30 (UTC). Its
plan, [#1893](https://github.com/scttfrdmn/burroughs/issues/1893), runs Go programs on the compiler tier, and carries
the reading of its six closing conditions
[against main](https://github.com/scttfrdmn/burroughs/issues/1893#issuecomment-8214087835): all six are met
([below](#done-in-v0260-the-compiler-tier-runs-go-programs)). **The phase is v5, and its end point is not reached:**
the tier runs Set P, but threads, §4 on the tier, components on the tier, and with them Set R and threshold X, are
the next plan's, by Scott's answer *"Defer threads"* ([above](#the-phase-ladder)). Y's first reading is reported, not
judged, and judging it belongs to the gate's flip. What stays open is filed:
- **#1831**, carried past both cuts on milestone 23: the store-wide first-in, first-out scheduler that would fix its
  order is declined, and its two order rows stay mapped `flaky` until upstream answers WebAssembly/component-model#786
  ([recorded on #1831](https://github.com/scttfrdmn/burroughs/issues/1831#issuecomment-8010810838));
- **the tier's two carried defects**, each carried past the cut with its reason: two agents invoking one unshared
  compiled instance read and write its private mutable globals with plain loads and stores
  ([#1925](https://github.com/scttfrdmn/burroughs/issues/1925)), which is §4 on the tier and the next plan's; and on
  amd64, a select on a compare lowers the compare twice, a defect copied from wazero v1.12.0 and tracked upstream in
  wazero's open pull request 2529 ([#1928](https://github.com/scttfrdmn/burroughs/issues/1928)), whose repair follows
  the tag so that the tagged tier is the one M1 measured;
- **the WASI 0.3 lane's closed-port collision**, a harness defect read once on CI's arm64 runner
  ([#1921](https://github.com/scttfrdmn/burroughs/issues/1921));
- **the component-model lane's other declines**, 13 rows to 7 filed defects, each mapped to the defect whose repair
  would answer it, none of them on a milestone
  ([Known limits](limits-and-status.md#limits-on-default-on-paths-from-v0260s-release-notes)). What the build of
  #1763 left refused is filed with its triggers ([#1869](https://github.com/scttfrdmn/burroughs/issues/1869)), and so
  are the Canonical ABI's 64-bit pointers, without which a canon over a 64-bit memory is declined by name
  ([#1888](https://github.com/scttfrdmn/burroughs/issues/1888)). They go on beside v5 as `0.x` releases;
- **the gaps the census found**, each filed with its trigger: K1's reading found that a goroutine spinning with no
  call hangs a collection on every wasm Go port, so no `wasip3` Go program reaches SP-1
  ([#1814](https://github.com/scttfrdmn/burroughs/issues/1814)), and W5's witness work found that, behind
  `gate:cm-shared-memory`, a teardown's kill is recorded as a thread fault in some runs
  ([#1825](https://github.com/scttfrdmn/burroughs/issues/1825));
- **the browser recon's clauses its spike did not confirm**, filed with a trigger and not scheduled
  ([#1875](https://github.com/scttfrdmn/burroughs/issues/1875)).

This page will name the next release milestone when one is scheduled. Milestone 23 (`v4 Go port host contract`) holds
#1831 as its one open issue, and milestone 25 (`v5 compiler tier`) has none: every row of the v0.26.0 plan on it is
closed. Milestone 5 (`v3 component model + WASI 0.3`) is
closed. Milestone 4 (`v2 stack
switching`) is closed. Three of v2's issues stay open off it, each carried with its trigger: the component path's refusal of
`FeatureStackSwitching` ([#1592](https://github.com/scttfrdmn/burroughs/issues/1592)) and the walk's two limits
([#1559](https://github.com/scttfrdmn/burroughs/issues/1559) and
[#1563](https://github.com/scttfrdmn/burroughs/issues/1563)). The rulings of 2026-11-24 on `v0.16.0`'s plan stand: CM 0.3.1 is deferred *"to its own milestone once a Go guest needs
one of its features"*, and whether `gate:cm-shared-memory` ever defaults on is left open, so until Scott decides, no
flip is proposed.

## Done in v0.26.0: the compiler tier runs Go programs

`v0.26.0` (its release notes dated 2026-12-30 (UTC)) runs Go programs on the compiler tier, on the plan
[#1893](https://github.com/scttfrdmn/burroughs/issues/1893), approved by Scott in plan mode on 2026-12-28 with his two
answers: *"Go programs + amd64 + Y"* and *"Defer threads"*. All six of its closing conditions are read as met against
main on #1893, and four issues are carried past the tag with their reasons: #1831, #1921, #1925 and #1928
([above](#next-not-yet-planned)). No gate flips, and the default feature set does not move. `gate:compiler` stays
off, and a default build does not contain the tier. Its rows are on milestone 25.

- **What a Go program needs was read first** (T0, [#1895](https://github.com/scttfrdmn/burroughs/issues/1895)): Set
  P's modules have one shape, WASI function imports only, one exported memory, one static unexported `funcref` table,
  and eight module-private mutable globals. ADR 0204 chose the seams (T1,
  [#1896](https://github.com/scttfrdmn/burroughs/issues/1896)). The tier works on the interpreter's own memory image
  and grows it through the interpreter's own grow, so ADRs 0073 and 0076 hold unchanged. A call to an import exits to
  Go and runs the interpreter's call path, so host calls keep their blocked mark, `Stop` and their errors. A static
  table gets a pointer-free shadow built once at instantiation, and an unexported defined mutable global is the tier's
  own.
- **The slices, on arm64, in ADR 0203's order** (T2 to T5,
  [#1897](https://github.com/scttfrdmn/burroughs/issues/1897), [#1898](https://github.com/scttfrdmn/burroughs/issues/1898),
  [#1899](https://github.com/scttfrdmn/burroughs/issues/1899) and [#1900](https://github.com/scttfrdmn/burroughs/issues/1900)):
  memory with its data segments, `memory.copy` and `memory.fill`; imports and host calls; a `funcref` table with
  `call_indirect` and its element segments; and private mutable globals. Each re-based the lane's floor on the compiled
  count. The core board compiles 775 modules after T2, 792 after T3, 852 after T4 and 865 after T5, up from 654, and
  at each slice every invocation gives the same answer on both tiers.
- **Set P runs on the tier** (T6, [#1901](https://github.com/scttfrdmn/burroughs/issues/1901)). Each of its twelve
  programs and `empty`, built by stock Go, compiles whole and gives its oracle's output on the tier. No slice was needed
  beyond T2 to T5. `xbench` has a tier arm, whose check refuses any program that did not run whole on the tier, and
  a tagged CLI reports its reach on one stderr line when `BURROUGHS_COMPILER_REPORT` is set.
- **The tier runs on amd64, on Linux** (A0, [#1902](https://github.com/scttfrdmn/burroughs/issues/1902), ADR 0205,
  and A1, [#1903](https://github.com/scttfrdmn/burroughs/issues/1903)). wazero v1.12.0's amd64 backend is copied as
  arm64's was, and the runtime half is shared. The tier requires SSE4.1 and POPCNT, read by a CPUID read in Go
  assembly, and a CPU without either declines every module as `cpu`. The frontend canonicalises each arithmetic float
  result to the interpreter's NaN, and a growing stack's frame-pointer chain is rewritten. linux/amd64 compiles 865
  modules, as arm64 does, and `make test-compiler`'s floor there moves from 0 to 865. darwin/amd64 and windows/amd64
  still decline every module as `isa`.
- **The poll no longer costs a loop its registers** (P1, [#1885](https://github.com/scttfrdmn/burroughs/issues/1885),
  ADR 0206). A poll that fires calls a trampoline that saves every register the allocator can assign, through an
  instruction the allocator does not treat as a call, and the countdown and the stop request branch separately.
  loopbench's Wide loop reads no difference from no poll on either ISA, where it read +77% on arm64. Tight reads +50%
  on arm64 and +117% on amd64 against no poll, which is recorded and not repaired. These readings are unmeasured:
  local on arm64, and in janus's `build` group on amd64.
- **Y's first reading** (M1, [#1904](https://github.com/scttfrdmn/burroughs/issues/1904)), on janus's `measured`
  queue. Over Set P's twelve programs, the tier's time is 1.340× wazero's compiler's by geomean, against a
  pre-registered 1.10, and its largest ratio is 1.798 (nbody), against 1.50. mandelbrot (1.741) and spectralnorm
  (1.636) are over 1.50 too. The layout floor, read on the interpreter arm, is +0.21%, so neither margin is within it.
  Beside it, the tier runs Set P 56× faster than the interpreter by geomean, with every program faster at p=0.000.
  That is Set P's part of Set R, not threshold X, which is not read. **It is reported, not judged:** judging belongs to
  the flip, which is no part of this release.
- **One grave is repaired:** a served response's transmission delivery read the sending call's named result after
  that call returned, so when the body's setup had failed, a response sent whole could resolve `connection-terminated`
  instead of `ok` (grave
  [#1920](https://github.com/scttfrdmn/burroughs/issues/1920)). It is the one change a default build makes. Five
  harness defects are repaired too: [#1908](https://github.com/scttfrdmn/burroughs/issues/1908),
  [#1912](https://github.com/scttfrdmn/burroughs/issues/1912), [#1914](https://github.com/scttfrdmn/burroughs/issues/1914),
  [#1918](https://github.com/scttfrdmn/burroughs/issues/1918) and [#1923](https://github.com/scttfrdmn/burroughs/issues/1923).

It adds no exported symbol to the public package: between the two tags no Go file in the root package changed, and
the CLI's one change is the tagged build's reach report. Every core lane reads what it read at `v0.25.0`, and so do
the two upstream lanes. What the lanes still decline is on
[Known limits and status](limits-and-status.md#limits-on-default-on-paths-from-v0260s-release-notes).

## Done in v0.25.0: v5 opens

`v0.25.0` (its release notes dated 2026-12-28 (UTC)) is v5's opening, on the plan
[#1845](https://github.com/scttfrdmn/burroughs/issues/1845), approved by Scott in plan mode on 2026-12-22 with his four
answers: *"Move to v5 at approval"*, *"Separate host, outside Burroughs"*, *"Yes, assembly allowed, no cgo"* and
*"wazero's compiler, wasmtime as context"*. Five of its six closing conditions are read as met against main on #1845,
and condition 2 is unmet for #1831 alone (below). No gate flips, and the default feature set does not move.
`gate:compiler` is new, and off.

- **The phase moved to v5 at the plan's approval** (B0, [#1847](https://github.com/scttfrdmn/burroughs/issues/1847),
  ADR 0195, [above](#the-phase-ladder)), and Go assembly counts as pure Go.
- **v5's method was fixed before anything was measured** (B1, [#1848](https://github.com/scttfrdmn/burroughs/issues/1848),
  ADR 0196, on Scott's *"Approved - proceed"*). It names two program sets: **Set P**, stock `wasip1` builds of seven
  Benchmarks Game programs, four standard-library test binaries and, by its amendment 2, go-notebook's `turing`; and
  **Set R**, Set P plus the census's requirement witnesses. It pre-registers two thresholds: **X**, ADR 0194's
  condition, every Set R program faster under the tier at benchstat's p < 0.05, with a geomean of at most 0.5 against
  the interpreter; and **Y**, Scott's bar, a geomean of at most 1.10 against wazero's compiler on Set P,
  single-threaded, with no program above 1.50. Its amendments change no threshold.
- **A cross-engine harness measures it** (B2, [#1849](https://github.com/scttfrdmn/burroughs/issues/1849)). `make
  xbench` checks every arm's output before anything is timed, and `make lab-xbench` times wazero v1.12.0's compiler,
  the interpreter, a layout pad arm and wasmtime 49.0.3 as one task on janus's `measured` queue.
- **The baselines are measured** (B3, [#1850](https://github.com/scttfrdmn/burroughs/issues/1850)): on Set P's twelve
  programs, the interpreter is 74.9× slower than wazero's compiler by geomean, from 41.9× to 117.3×, and 190× slower
  than wasmtime. That is the gap v5 has to close.
- **The tier's form is chosen, and contract §10.1 is resolved** (B4, [#1851](https://github.com/scttfrdmn/burroughs/issues/1851),
  ADR 0202). The tier generates machine code for amd64 and arm64 from wazero's SSA pipeline, ported onto Burroughs's
  own entry, exit and yield, and every other platform runs the interpreter. Ahead-of-time Go source cannot load in
  process without cgo, so it is not a tier. Scott signed off §10.1's text on 2026-12-27, *"Your recommendation is
  approved"*: the interpreter is an internal-form rewrite dispatched by a `switch`, the tier runs behind
  `gate:compiler`, and the interpreter runs every module the tier declines and every platform it does not target, and
  is its oracle on all of them. The contract stays v0.1.
- **`gate:compiler`'s first slice is built, and off** (B5, [#1852](https://github.com/scttfrdmn/burroughs/issues/1852),
  ADR 0203). The gate is the build tag `burroughs_compiler`, so a default build does not contain the tier. Under it, on
  arm64 Linux and macOS, the tier compiles a module whole, or declines it to the interpreter and counts the decline by
  its reason. It compiles numeric `i32`, `i64`, `f32` and `f64` code, locals, control, direct calls, `return_call` and
  immutable globals, so a module with memory, imports, tables, mutable globals, or data or element segments is
  declined. A compiled module's call runs inside the interpreter's caller marks, so `Stop`, `Close`, a fault and the
  `*Trap` values are the interpreter's. Its lane, `make test-compiler`, runs the whole tree under the tag: 654 of the
  core board's modules compile, and on all 56864 of the board's invocations no answer differs from the interpreter's.
  A seeded wrong answer fails 25 rows and names them. Its poll costs +59% and +77% on loopbench, read locally
  ([#1885](https://github.com/scttfrdmn/burroughs/issues/1885)), which `v0.26.0` repairs
  ([above](#done-in-v0260-the-compiler-tier-runs-go-programs)).
- **Threads are measured for throughput for the first time** (C1, [#1853](https://github.com/scttfrdmn/burroughs/issues/1853),
  ADR 0199, and C2, [#1854](https://github.com/scttfrdmn/burroughs/issues/1854), ADR 0201), on janus's `measured`
  queue. A module the Phase 4 fork builds, computing three Benchmarks Game benchmarks, is 1.90× faster at GOMAXPROCS
  2 than at 1, 3.66× at 4 and 6.77× at 8, by geomean. go-notebook's eight-cell ensemble notebook is 1.89×, 3.65× and
  6.87× faster. Pinned to one host core at GOMAXPROCS 8, they are 2.01% and 2.13% slower than at width 1, so the
  speedup is the cores' ([post 17](../blog/posts/17-the-first-measured-thread-speedup.md)). C2's in-tree witness is of
  concurrency, not parallelism, and the measured speedup is the claim about cores.
- **A browser is recon'd as a separate host, outside Burroughs** (D1 to D3). Each of the threaded profile's 19
  requirements is read against a browser primitive: T-5.4 is a gap, B-MM-1, B-MM-3 and R-3 are open, and H-4 and the
  other four R rows are component-only. A fork-built threaded `wasip1` guest ran under a JS shim, in Node and in
  headless Chrome. ADR 0200 records that a threaded Go program reaches a browser as a `wasip1` module in Workers,
  behind a data port, and that `GOOS=js` stays single-threaded. Contract §1's second non-goal stands, and nothing in
  the engine module runs in a browser.
- **Beside v5, v4's remainder** (track A, on milestone 23):
  - the open queue was read against main, with 30 issues shut and 100 kept with fresh triggers (A0,
    [#1844](https://github.com/scttfrdmn/burroughs/issues/1844));
  - a preview-1 read checks every guest buffer before it reads (A1, ADR 0197, grave
    [#1498](https://github.com/scttfrdmn/burroughs/issues/1498));
  - the component-model lane's three largest declines are built (A3 to A5): a component instantiates a core module or
    a component it imports or aliases ([#1668](https://github.com/scttfrdmn/burroughs/issues/1668)), a string crosses
    to another component in utf16 and latin1+utf16 ([#1663](https://github.com/scttfrdmn/burroughs/issues/1663)), and
    an own or borrow parameter crosses an async cross-component call, moved on the callee's entry (ADR 0198), and a
    sibling's canon lift of `resource.new`, `resource.drop` or `resource.rep` is callable
    ([#1763](https://github.com/scttfrdmn/burroughs/issues/1763)). The lane reads 1508 pass, 2 fail, 132
    unsupported and 238 blocked, where `v0.24.0` read 1437, 2, 156 and 285, and its declined rows fall from 37 to 13;
  - #1831 is not repaired (A2). By the decision recorded on it, on Scott's deferral, a store-wide first-in, first-out
    scheduler is declined, the question went upstream as WebAssembly/component-model#786, and its two order rows stay
    mapped `flaky`. That is condition 2's unmet half, carried past the cut.
- **Three graves are repaired:** #1498, above; a caller's `thread.yield` that could starve its callee's waiting segment
  on one P ([#1872](https://github.com/scttfrdmn/burroughs/issues/1872)); and a canon over a 64-bit memory, refused as
  invalid ([#1887](https://github.com/scttfrdmn/burroughs/issues/1887)), which the release's fact pass found behind
  `nyi.txt`'s exclusion and which was repaired before the cut. Three harness defects are repaired too: `xcheck`
  reported a running task as never queued when its waiter was ended
  ([#1874](https://github.com/scttfrdmn/burroughs/issues/1874)), the pad arm's moved count was inexact on janus
  ([#1880](https://github.com/scttfrdmn/burroughs/issues/1880)), and the C4 closed-port witness wanted exactly two
  attempts, where a third is right (part of [#1432](https://github.com/scttfrdmn/burroughs/issues/1432)).

It adds no exported symbol to the public package: between the two tags no non-test Go file changed outside
`internal/`. Every core lane reads what it read at `v0.24.0`. What the lanes still decline is on
[Known limits and status](limits-and-status.md#limits-on-default-on-paths-from-v0260s-release-notes).

## Done in v0.24.0: v4's census

`v0.24.0` (tagged 2026-12-22 (UTC)) is v4's census, on the plan [#1804](https://github.com/scttfrdmn/burroughs/issues/1804),
approved by Scott in plan mode on 2026-12-20 with his two answers, *"wasip3, two profiles"* and *"A table under
§10.6"*. All six of v4's closing conditions are read as met against main on #1804, and moving the phase line was
Scott's: he moved it to v5 on 2026-12-22, after the cut (ADR 0195, [above](#the-phase-ladder)). No gate flips, and
the default feature set does not move.

- **The census has a registry and a control** (K0, ADR 0191).
  [`internal/testenv/testdata/host-clause-census.tsv`](https://github.com/scttfrdmn/burroughs/blob/v0.24.0/internal/testenv/testdata/host-clause-census.tsv)
  gives every clause and sub-clause of §§2–8 one row per profile: the **single** profile, the stock-shaped
  `GOOS=wasip3` port on defaults, and the **threaded** profile, the fork's `burroughsspawnp3` build with
  `gate:cm-shared-memory` opted in. `TestEveryHostClauseIsCensused` reads the clause IDs from the contract, so a
  clause added to §§2–8 fails it until the registry has its rows; amending an existing clause's text does not. A requirement names a witness whose doc comment cites
  the clause and carries a `NEUTER` line, an extension carries its reason, and every row cites its reading on
  [#1807](https://github.com/scttfrdmn/burroughs/issues/1807).
- **Every row is classed** (K1, [#1819](https://github.com/scttfrdmn/burroughs/pull/1819)): 49 extensions, each with
  its reason, and 29 `open`, each citing the witness row that would make it a requirement, with no requirement yet.
  Where the fork's choice decides a row, the row names it. After K1, 28 of the open rows became requirements,
  each by a witness row below, and the threaded H-3 row an extension. D1 ([#1830](https://github.com/scttfrdmn/burroughs/pull/1830))
  made the control refuse `open`.
  At the tag the single profile has 9 requirements and 30 extensions, and the threaded profile 19 and 20, none open.
- **Each requirement is witnessed** (W2 to W6 and W8) on a Go program the fork builds, on a public path, judged by
  stock Go's output, with a reached-assertion that a neuter fails. M-1, SP-3, B-MM-1, B-MM-3, H-2, R-1, R-2, R-3 and
  R-5 are requirements on both profiles, and T-1, T-2, T-3, T-4, T-5.3, T-5.4, T-6, H-1, H-4 and R-4 on the threaded
  one. §7 has no requirement row on either.
- **§10.6 is resolved** (D1, [#1810](https://github.com/scttfrdmn/burroughs/issues/1810)), on Scott's stamp of
  2026-12-21 on [#15](https://github.com/scttfrdmn/burroughs/issues/15). Contract §10 carries the census as a table,
  which the control holds equal to the registry row for row, and §10's item 6 reads resolved. **The same stamp amended
  §8 M-2** (E1, [#1809](https://github.com/scttfrdmn/burroughs/issues/1809)): its MUST reads as SHOULD, in an appended
  marker that keeps the clause's text, and reads as MUST again when memory control's `memory.discard` reaches Phase 3
  or a Go port's runtime calls a decommit. The engine is unchanged by it, and the contract stays v0.1.
- **Every built fixture's `PROVENANCE` must record its committed bytes** (H1,
  [#1808](https://github.com/scttfrdmn/burroughs/issues/1808)): a control checks the recorded sha256 and byte count
  against the file, since v4's witnesses rest on those fixtures.
- **Beside the census, the three largest declines are built** (B1 to B3): a sync lower of another component's async
  lift ([#1675](https://github.com/scttfrdmn/burroughs/issues/1675)) and of its async-typed sync lift that blocks
  ([#1776](https://github.com/scttfrdmn/burroughs/issues/1776)), both by ADR 0192, and a host call of a sync lift whose
  result is a stream or future ([#1673](https://github.com/scttfrdmn/burroughs/issues/1673), ADR 0193). The
  component-model lane reads 1437 pass, 2 fail, 156 unsupported and 285 blocked, where `v0.23.0` read 1404, 0, 191 and
  285, and its declined rows fall from 71 to 37. The two fails are order rows mapped `flaky`
  ([#1831](https://github.com/scttfrdmn/burroughs/issues/1831)).
- **Five graves are repaired:** #1786, #1787 and #1789, found on main after `v0.23.0`'s tag; #1783, a `v0.23.0` Known
  limit, filed before the tag; and #1835, found
  during the plan, where §8 M-1's threaded witness asserted the agent that usually grows the memory rather than the
  event the clause names. A harness defect is repaired too: `ciwatch.sh` read a Windows package that had timed out as
  green ([#1827](https://github.com/scttfrdmn/burroughs/issues/1827)).
- **The rung after v4 is drawn** (N1, [#1833](https://github.com/scttfrdmn/burroughs/issues/1833), ADR 0194): v5, a
  compiler tier behind a gate, with the interpreter kept as its oracle ([above](#the-phase-ladder)). Nothing of it
  was built at that tag. Since 2026-12-22, after the cut, it is the phase (ADR 0195), and `v0.25.0` built its first
  slice ([above](#done-in-v0250-v5-opens)).

It adds no exported symbol to the public package: between the two tags no non-test Go file changed outside
`internal/`. Every core lane reads what it read at `v0.23.0`. What the lanes still decline is on
[Known limits and status](limits-and-status.md#limits-on-default-on-paths-from-v0260s-release-notes).

## Done in v0.23.0: the async divergences repaired, and the five largest declines built

`v0.23.0` (tagged 2026-12-19) repairs six divergences the async slices had found off the lanes' rows, in the default-on
`async` and `cm-threads` gates, and builds the five largest declines, on the plan
[#1731](https://github.com/scttfrdmn/burroughs/issues/1731), approved by Scott in plan mode on 2026-12-17. Scott held
the phase line at v3 for it. The component-model lane reads 1404 pass, 0 fail and 191 unsupported, where `v0.22.0`
read 1112, 0 and 384, and its declined rows fall from 243 to 71. All five of v3's closing conditions are read as met
again on #1731. No gate flips, and the default feature set does not move.

- **The six divergences are shut** (D1 to D6), each with a witness that reads wasmtime 49.0.3's committed answer:
  - a value lowered into a caller traps where the caller's realloc returns a misaligned or out-of-bounds pointer
    ([#1662](https://github.com/scttfrdmn/burroughs/issues/1662));
  - an async-typed sync lift holds its instance's exclusive hold until its implicit Thread exits (ADR 0184,
    [#1724](https://github.com/scttfrdmn/burroughs/issues/1724));
  - a switch in a callee's first segment runs the Thread it names under the caller's hold (ADR 0185,
    [#1723](https://github.com/scttfrdmn/burroughs/issues/1723)). A switch there to another task's implicit Thread is
    still refused by name ([#1743](https://github.com/scttfrdmn/burroughs/issues/1743));
  - a cross-component callee that declines or fails with an engine error locks the instance as a trap does (ADR 0186,
    [#1717](https://github.com/scttfrdmn/burroughs/issues/1717));
  - a callee that waits to enter runs its entry on a fresh chain, and a lent first segment's later segment is fenced
    ([#1720](https://github.com/scttfrdmn/burroughs/issues/1720) and
    [#1725](https://github.com/scttfrdmn/burroughs/issues/1725)).
- **The cross-agent payload fixture's join is a stall bound** (H1,
  [#1620](https://github.com/scttfrdmn/burroughs/issues/1620)), so a slow row under `-race` is not read as a lost
  event.
- **The five largest declines are built** (B1 to B5):
  - a stream or future end of a number element crosses between components (ADR 0187,
    [#1674](https://github.com/scttfrdmn/burroughs/issues/1674));
  - guest-defined resources, with a destructor that runs as a sync call into the defining instance (ADR 0188,
    [#1251](https://github.com/scttfrdmn/burroughs/issues/1251));
  - a nested component type, and an instance type's core types and aliases
    ([#1667](https://github.com/scttfrdmn/burroughs/issues/1667));
  - `thread.yield` ([#1672](https://github.com/scttfrdmn/burroughs/issues/1672));
  - the sync stream copy in both directions (ADR 0189, [#1272](https://github.com/scttfrdmn/burroughs/issues/1272)).
- **Nine graves the new rows exposed are repaired,** each reachable on main before the release: #1734, #1757, #1760, #1765,
  #1767, #1772, #1773, #1775 and #1778. A tenth, #1781, was found by the cut's own re-check and repaired before the
  tag. A `Close` hang the repair's CI saw once was filed as #1783.
- **Three graves were found on main after the tag**, and `v0.23.0` carries them: #1786, #1787 and #1789, each a wrong
  answer by timing. With #1783's `Close` hang, filed before the tag and on its Known limits, `v0.24.0` repairs four
  ([above](#done-in-v0240-v4s-census)).

It adds no exported symbol to the public package. In the root package, `ErrInstanceLocked`'s message and doc widen to name a trap or a
decline, on Scott's *"Lock, widen the text"*, and its identity is unchanged, so `errors.Is` holds as before; a lock whose
cause is an unsupported form, whatever set it, wraps `ErrUnsupported` too, and `burroughs run` exits 5 for it. Every existing lane reads what it read at
`v0.22.0`. What the lanes still decline is on
[Known limits and status](limits-and-status.md#limits-on-default-on-paths-from-v0260s-release-notes).

## Done in v0.22.0: the lanes' wrong answers repaired

`v0.22.0` (2026-12-16) repairs the wrong answers the two lanes found in default-on gates, on the plan
[#1687](https://github.com/scttfrdmn/burroughs/issues/1687), approved by Scott in plan mode on 2026-12-14. The
component-model lane has no failing row outside the files upstream itself excludes, and no row that passes or fails
by run; the WASI 0.3 lane's two failures are upstream's, which wasmtime fails too. All five of v3's closing conditions
are read as met against main on #1687, and moving the phase line is Scott's. No gate flips, and the default feature
set does not move.

- **A component is validated at load** (V1 to V6 and B1, ADR 0177, for
  [#1634](https://github.com/scttfrdmn/burroughs/issues/1634)'s 229 rows and
  [#1635](https://github.com/scttfrdmn/burroughs/issues/1635)'s 21): its names, indices, kinds and core module types,
  instantiation arguments, resources, external visibility and canon options, and the binary grammar where the decoder
  skipped it. Every rejection is `ErrInvalid`, at every door.
- **The async and cm-threads rows answer what the reference model answers** (A1 to A6, for
  [#1637](https://github.com/scttfrdmn/burroughs/issues/1637)'s 22 rows and
  [#1640](https://github.com/scttfrdmn/burroughs/issues/1640)'s one), judged against the model read at the suite's own
  pin, `fcdecfa3`, where it was `2e7895c` (A0, [#1689](https://github.com/scttfrdmn/burroughs/issues/1689)):
  - an exclusive call whose store can make no further progress traps "deadlock detected", as wasmtime 49.0.3's
    `call_async` does, and a public call still waits, as `wasmtime run` does (ADR 0178);
  - a callback task's implicit Thread may exit before its task resolves (ADR 0179);
  - while a sync call is in progress, only its instance's Threads run (ADR 0180), which is what made #1640's row pass
    every run: a scheduling rule, not a timing change;
  - an async `subtask.cancel` resumes its callee as the sync form does (ADR 0181), a cross-component callee that waits
    to enter starts when it enters (ADR 0182), and an async lower of an async-typed sync lift returns at the callee's
    first suspension (ADR 0183);
  - a zero-length stream copy is judged as the model judges it, a core start function's wait that nothing can answer traps, a call past a
    side's flat limit crosses behind a pointer ([#1664](https://github.com/scttfrdmn/burroughs/issues/1664)), and a
    partly copied stream buffer stays attached to its end.
- **The WASI 0.3 lane's wrong answers are repaired** ([#1622](https://github.com/scttfrdmn/burroughs/issues/1622) to
  [#1626](https://github.com/scttfrdmn/burroughs/issues/1626), and the Windows-only
  [#1631](https://github.com/scttfrdmn/burroughs/issues/1631)). `wasi:sockets` TCP serves its keep-alive, hop-limit
  and buffer-size options (ADR 0176), with no Go keep-alive under the guest's and no MPTCP listener on Linux.
- **Grave [#1728](https://github.com/scttfrdmn/burroughs/issues/1728)**, found by the release's own Windows job: the
  deadlock judgement could lock a store with no call in flight, and so refuse a public call. It now reads its
  generation first and its call count once.

It adds no public API: the one non-test file in the root package that changed, `component.go`, classifies the
validator's rejection as `ErrInvalid` at the three component load doors. Every existing lane reads what it read at
`v0.21.0`. The divergences the slices found and filed are shut in `v0.23.0`, above, and what the lanes still
decline is on [Known limits and status](limits-and-status.md#limits-on-default-on-paths-from-v0260s-release-notes).

## Done in v0.21.0: v3's instruments

`v0.21.0` (2026-12-14) reads both upstream suites for the component model on lanes, on the plan
[#1617](https://github.com/scttfrdmn/burroughs/issues/1617) and Scott's answer on its end point, *"Read and mapped"*.
Every non-pass in them is mapped to a named refusal or a filed defect. It did not close v3. No gate flips, and the
default feature set does not move.

- **The component-model suite's lane** (ADRs 0172 and 0175): every directory of WebAssembly/component-model's `test/`
  at `fcdecfa3`, read through a Go reader of component text that is cross-checked byte for byte against a committed
  wasm-tools 1.258.0 corpus (ADR 0171). Every fail and every decline has a row in its triage map.
- **The WASI 0.3 lane** (W1, [#1602](https://github.com/scttfrdmn/burroughs/issues/1602), ADR 0169): wasi-testsuite's
  `wasm32-wasip3` tests at `de056c60`, driving the `burroughs` CLI as upstream's adapters drive a runtime.
- **Contract §6's public witnesses:** R-1's shutdown clause, R-2, R-3 and R-4's isolation each have one, with a neuter
  run. R-1's cross-agent wake and R-4's #1334 append are recorded vacuous with `gate:cm-shared-memory` off.
- **§10.2 is resolved** (D1, [#11](https://github.com/scttfrdmn/burroughs/issues/11), ADR 0173, on Scott's stamp):
  the engine owns the Canonical ABI's lifting and lowering and its async machinery, in pure Go, and wasm-tools is a
  toolchain and a committed cross-check, never a runtime dependency. §10.7 is marked resolved too, by ADR 0004.
- **`ComponentConfig.Env`** (E1, [#1621](https://github.com/scttfrdmn/burroughs/issues/1621), ADR 0170, on Scott's
  *"Add Env"*): a component's environment, with `burroughs run --env` and `burroughs serve --env` to give it.
- **What the lanes found and v0.21.0 repaired**, each on a default-on path: values crossing between components as the
  Canonical ABI does ([#1638](https://github.com/scttfrdmn/burroughs/issues/1638),
  [#1643](https://github.com/scttfrdmn/burroughs/issues/1643), [#1644](https://github.com/scttfrdmn/burroughs/issues/1644),
  [#1676](https://github.com/scttfrdmn/burroughs/issues/1676)); traps where the reference traps
  ([#1639](https://github.com/scttfrdmn/burroughs/issues/1639), [#1660](https://github.com/scttfrdmn/burroughs/issues/1660));
  an unmodeled form declined as `ErrUnsupported` ([#1636](https://github.com/scttfrdmn/burroughs/issues/1636)); a
  component exporting more than one `wasi:cli/run` running the highest, every time (grave
  [#1618](https://github.com/scttfrdmn/burroughs/issues/1618)); and a UDP socket's buffer sizes read back as set on
  Linux (grave [#1628](https://github.com/scttfrdmn/burroughs/issues/1628)). `v0.20.0`'s site fact pass found one
  more, grave [#1596](https://github.com/scttfrdmn/burroughs/issues/1596): a
  component whose core module needs a gate that is off is refused as `ErrGated`, exit 6.

The public API it adds is `ComponentConfig.Env`, and `--env` on a component. Every existing lane reads what it read at
`v0.20.0`. The lanes' wrong answers were mapped and not repaired in it; `v0.22.0` repaired them
([above](#done-in-v0220-the-lanes-wrong-answers-repaired)).

## Done in v0.20.0: v2's consumer

`v0.20.0` (2026-12-11) gives v2 its consumer, on the plan [#1570](https://github.com/scttfrdmn/burroughs/issues/1570)
and Scott's three answers there: a `wasip1` guest reaches the stack-switching proposal by naming one capability, and
Go programs built by the Phase 4 fork park their goroutines through `switch` on that path, across agents. No gate
flips.

- **`FeatureStackSwitching`** (A2, [#1572](https://github.com/scttfrdmn/burroughs/issues/1572), ADR 0166):
  `WASIP1Config.Run`, `Start` and `IsCommand` accept it, and so does `burroughs run --features=stack-switching`. It
  opens stack switching, GC and exception handling for that guest's decode, because a stack-switching module needs
  GC's reference types and exception handling's tags. `ComponentConfig.Run` and `LoadComponent` refuse it by name as
  `ErrUnsupported` ([#1592](https://github.com/scttfrdmn/burroughs/issues/1592)).
- **A cross-agent switch** (E4, [#1573](https://github.com/scttfrdmn/burroughs/issues/1573)): a `switch` to a
  continuation another agent suspended sees that agent's writes, and a racing second `switch` traps. That is the
  engine's half of goroutine migration, and it needed no engine change. Its litmus case was registered before its
  witness.
- **The fork's goroutine switch** (D7, [#1575](https://github.com/scttfrdmn/burroughs/issues/1575), ADR 0167): under
  GOEXPERIMENT `burroughsswitch`, `mcall` switches to its M's `g0`, and `gogo` switches to a goroutine parked at its
  natural point. A redirected gobuf keeps today's unwind, and `callerSave` is kept, so Go's GC needs nothing from §7
  S-3's walk. The fork's goroutines migrate across agents through `switch` (K2,
  [#1577](https://github.com/scttfrdmn/burroughs/issues/1577)).
- **§7 S-1 and S-2 at a goroutine's scale** (S5, [#1574](https://github.com/scttfrdmn/burroughs/issues/1574)): 1000
  and 10000 live suspended continuations. A parked continuation is 6.53 KiB at depth 1 and 22.0 KiB at depth 32, flat
  in their number.
- **The thesis A/B** (M1, [#1578](https://github.com/scttfrdmn/burroughs/issues/1578)): a goroutine that wakes and
  parks again at one depth is flat in depth both through `switch` and through today's unwind and rebuild. One that
  descends, parks and returns crosses over, as forecast: through `switch` it takes 0.932 of the unwind's time at depth
  100 and 0.751 at 1000. One clause broke by 0.6%: the unwind's per-frame slope is 1.491× the switch's, against 1.5×.
  A park through `switch` adds nothing per frame, and the term is the switch arm's call
  ([#1589](https://github.com/scttfrdmn/burroughs/issues/1589)).
- **The milestone's outcome witness is C8** ([#1579](https://github.com/scttfrdmn/burroughs/issues/1579)): a Go program
  built by the fork (which is not published), committed with its `PROVENANCE`, runs through `WASIP1Config.Run` with
  `FeatureStackSwitching`. At `GOMAXPROCS=4` it prints stock Go's stdout byte for byte, and the engine counts switches
  to a continuation another agent suspended. Built under `burroughsswitch` alone, on one agent, it prints stock Go's
  stdout and counts none. Without the capability it is `ErrGated`.

The public API it adds is `FeatureStackSwitching`, and `stack-switching` as a name `burroughs run --features`
accepts. The default feature set is unchanged, and by default nothing changes but the toolchain pin, which moves to
go1.26.12 for three `net/http` advisories ([#1585](https://github.com/scttfrdmn/burroughs/issues/1585)). Its known
limits, among them those behind the gate, are on [Known limits and status](limits-and-status.md). Every figure it
measured was taken on janus (x86-64), and arm64 is unmeasured.

## Done in v0.19.0: v2's engine half

`v0.19.0` (2026-12-09) is the engine's half of contract §7, on the plan
[#1517](https://github.com/scttfrdmn/burroughs/issues/1517) and Scott's rulings of 2026-12-05: the engine first, with
a WAT guest as the release witness, and the gate internal only. No gate flips.

- **The frame stack** (F1 to F4, [#1521](https://github.com/scttfrdmn/burroughs/issues/1521) to
  [#1524](https://github.com/scttfrdmn/burroughs/issues/1524); ADR 0162, on Scott's stamp on
  [#1520](https://github.com/scttfrdmn/burroughs/issues/1520)): every Wasm frame is a record on its stack, and Wasm
  calls no longer recurse on the Go stack. It is on by default, and what a guest observes is unchanged.
- **`gate:stack-switching`** (D1, [#1525](https://github.com/scttfrdmn/burroughs/issues/1525), ADR 0163): the proposal
  decodes, validates and reads as text, off by default and, until `v0.20.0`, internal only. Its lane runs the
  proposal's own four files
  at a third pinned reference, off the board (H1, [#1518](https://github.com/scttfrdmn/burroughs/issues/1518)).
- **The continuations** (E1 to E3, [#1526](https://github.com/scttfrdmn/burroughs/issues/1526) to
  [#1528](https://github.com/scttfrdmn/burroughs/issues/1528), ADR 0164): the interpreter runs all seven of the
  proposal's instructions, and the proposal's own suite is green on its lane. That is the gate's acceptance condition,
  not its flip.
- **Contract §7's witnesses:** a continuation is created small and grows (S-1,
  [#1529](https://github.com/scttfrdmn/burroughs/issues/1529)); `switchbench` measures a switch flat in stack depth
  (S-2, [#1530](https://github.com/scttfrdmn/burroughs/issues/1530)); and §4 B-MM-1's stack-switch crossing has its
  litmus case, a continuation resumed on a second agent (S4,
  [#1531](https://github.com/scttfrdmn/burroughs/issues/1531)).
- **§10.5 resolved, and S-3 built** (W1 and W2, [#14](https://github.com/scttfrdmn/burroughs/issues/14), ADR 0165, on
  Scott's stamp): the maps are engine-maintained and the record stack is the map, and at a §3 stop a walk presents
  every running stack and every suspended continuation's. The walk is internal.
- **The milestone's outcome witness is C7** ([#1532](https://github.com/scttfrdmn/burroughs/issues/1532)): one WAT
  guest, with the gate on and driven through the internal API, runs green threads through `switch`, a generator through
  `suspend` and `resume`, 5000 frames of recursion inside a continuation, a `resume_throw` caught inside the
  continuation, and a stop and resume of two agents, one of which resumes the other's continuation.

It adds no public API: no file in the root package changed but a test, and the gate had no environment variable and
no public `Feature`. Public reach was to be decided when a consumer, the fork, needed it (ruling 2), and `v0.20.0`
decided it (above). Its known limits, among
them those behind the gate, are on [Known limits and status](limits-and-status.md). Every figure it measured was taken
on janus (x86-64), and arm64 is unmeasured.

## Done in v0.18.0: v1's public surface, closed

`v0.18.0` (2026-12-04) makes the threads phase's mechanism reachable by an embedder, on the plan
[#1480](https://github.com/scttfrdmn/burroughs/issues/1480) and Scott's rulings of 2026-12-03. No gate flips.

- **A handle on a preview-1 guest's threads** (A2, [#657](https://github.com/scttfrdmn/burroughs/issues/657),
  option A; ADR 0152): `WASIP1Config.Start` returns a `*WASIP1Process` whose `Wait`, `Threads`, `Join`, `Fault`,
  `Stop`, `Resume` and `Close` reach `_start` and every thread the guest started.
- **The core `Instance`'s lifecycle** (A1, [#1477](https://github.com/scttfrdmn/burroughs/issues/1477), ADR 0150):
  `Close`, `Fault`, `Stop` and `Resume`.
- **`WASIP1Config.Run` ends on a guest-started thread's trap** (B,
  [#1474](https://github.com/scttfrdmn/burroughs/issues/1474), ADR 0156), as wasi-threads does, and returns it as
  `ErrThreadFault`; the handle keeps ADR 0071's answer.
- **§8 M-1 on Windows** (X1 and X2, [#674](https://github.com/scttfrdmn/burroughs/issues/674) and
  [#1165](https://github.com/scttfrdmn/burroughs/issues/1165), ADR 0153): a linear memory reserves address space
  through `VirtualAlloc`, so a shared memory is no longer capped at 128 pages there.
- **Repairs by default:** `burroughs run` exits a preview-1 trap with 4 and a refused command with 3 (G1, grave
  [#1475](https://github.com/scttfrdmn/burroughs/issues/1475)); a spawn waits out a stop (W0,
  [#1476](https://github.com/scttfrdmn/burroughs/issues/1476), ADR 0151); a re-exported `mstart` is refused at link
  ([#1482](https://github.com/scttfrdmn/burroughs/issues/1482)); and the H-3 census's host waits, which `Close` now
  ends (graves [#1492](https://github.com/scttfrdmn/burroughs/issues/1492),
  [#1499](https://github.com/scttfrdmn/burroughs/issues/1499) and
  [#1502](https://github.com/scttfrdmn/burroughs/issues/1502); ADRs 0157–0159), with a host function's memory access
  that waits out a stop (grave [#1488](https://github.com/scttfrdmn/burroughs/issues/1488), ADR 0155).
- **The contract's records:** SP-3 is discharged by the existing timer waits (S3,
  [#1047](https://github.com/scttfrdmn/burroughs/issues/1047), ADR 0154); SP-1 reading (a) is complete, and #1138 is
  a named limit (R3, [#515](https://github.com/scttfrdmn/burroughs/issues/515)); §10.4 is resolved on Scott's stamp
  (R2, [#13](https://github.com/scttfrdmn/burroughs/issues/13), ADR 0160); and ADR 0004 is amended so that closing v1
  is a `0.x` release and `v1.0.0` waits for Scott's separate word (R1,
  [#1478](https://github.com/scttfrdmn/burroughs/issues/1478)).
- **The milestone's outcome witness is C6** ([#1479](https://github.com/scttfrdmn/burroughs/issues/1479)): threads012,
  a fork-built Go program with real threads, runs through `Start`, is stopped and resumed while `_start` is inside
  its first write, has the threads it started named, and completes with stock Go's output. C6 is green on the Linux,
  macOS and Windows lanes.

The public API it adds is those methods, `ThreadID`, six sentinels (`ErrThreadFault`, `ErrTerminated`, `ErrClosed`,
`ErrStopDeadline`, `ErrStopInProgress` and `ErrUnknownThread`) and CLI exit codes 10 and 11, and nothing else. Scott's
ruling declined embedder host functions ([#804](https://github.com/scttfrdmn/burroughs/issues/804)) and a
host-started spawn. Its known limits, among them the cost of a preview-1 write to a pipe from a spawned thread
([#1503](https://github.com/scttfrdmn/burroughs/issues/1503)), are on [Known limits and status](limits-and-status.md).
Every figure it measured was taken on janus (x86-64), and arm64 is unmeasured
([#1467](https://github.com/scttfrdmn/burroughs/issues/1467)).

## Done in v0.17.0: Go services on Burroughs, usable

`v0.17.0` (2026-12-01) makes the `v0.16.0` path fit for Go services, on the plan
[#1422](https://github.com/scttfrdmn/burroughs/issues/1422). No gate flips.

- **Serve makes every instance from one loaded form** (E1, [#1425](https://github.com/scttfrdmn/burroughs/issues/1425),
  ADR 0141): a component is decoded and validated once, where each served instance decoded and validated it again.
- **Every load, call and served request costs less** (E4, E2 and E5: [#1435](https://github.com/scttfrdmn/burroughs/issues/1435),
  [#1426](https://github.com/scttfrdmn/burroughs/issues/1426) and [#1436](https://github.com/scttfrdmn/burroughs/issues/1436),
  ADRs 0142 to 0147), with the spec suite's board unchanged in every lane. Against `v0.16.0`, with eight keep-alive
  clients at the default ceiling, `burroughs serve` answers about 66% more requests a second, with p50 about 38% and
  p99 about 40% lower, measured on janus (x86-64) in task 296. arm64 is unmeasured
  ([#1467](https://github.com/scttfrdmn/burroughs/issues/1467)).
- **A served instance can take more than one request** (E3, [#1429](https://github.com/scttfrdmn/burroughs/issues/1429),
  ADR 0148), up to `ComponentConfig.MaxInstanceTasks` or `burroughs serve --max-instance-tasks N`, whose default is
  one, on Scott's ruling.
- **D1's follow-ups** ([#1424](https://github.com/scttfrdmn/burroughs/issues/1424)), among them two of `v0.16.0`'s
  limits fixed ([#1403](https://github.com/scttfrdmn/burroughs/issues/1403) and
  [#1416](https://github.com/scttfrdmn/burroughs/issues/1416)).
- **Three serve repairs, by default:** a fixed-length response read whole resolves its transmission future `ok`
  ([#1434](https://github.com/scttfrdmn/burroughs/issues/1434)), an unread request body on a closing connection is
  drained ([#1445](https://github.com/scttfrdmn/burroughs/issues/1445), ADR 0149), and a departure cuts the body
  however late its abort lands ([grave #1457](https://github.com/scttfrdmn/burroughs/issues/1457)).
- **The milestone's outcome witness is C5** ([#1430](https://github.com/scttfrdmn/burroughs/issues/1430)): a Go
  `net/http` service built by the Phase 4 fork (which is not published) holds eight requests in one instance under
  `burroughs serve --max-instance-tasks 8`, streams a response, sends and reads trailers, and sees a departed client
  end its request context, and its client's output matches stock Go's byte for byte, except on five lines where it
  matches wasmtime 49.0.3's. The Go side is the fork's rows F14 (streamed bodies, trailers both ways, the
  transmission future and cancel) and F15 (N tasks on one instance).

The public API it adds is `ComponentConfig.MaxInstanceTasks` and `burroughs serve --max-instance-tasks N`, and
nothing else. Its known limits, among them serve's body accounting
([#1438](https://github.com/scttfrdmn/burroughs/issues/1438)), are on [Known limits and status](limits-and-status.md).
The costs it found and left are filed: [#1443](https://github.com/scttfrdmn/burroughs/issues/1443),
[#1449](https://github.com/scttfrdmn/burroughs/issues/1449) and [#1451](https://github.com/scttfrdmn/burroughs/issues/1451).

## Done in v0.16.0: WASI 0.3 for ordinary Go services

`v0.16.0` (2026-11-28) completes WASI 0.3 enough for ordinary Go services, on the plan
[#1370](https://github.com/scttfrdmn/burroughs/issues/1370). No gate flips.

- **`wasi:filesystem@0.3`** (E1, [#1374](https://github.com/scttfrdmn/burroughs/issues/1374); ADRs 0133, 0134 and
  0138): every `descriptor` method, beneath the directories a component is granted through
  `ComponentConfig.Preopens`, `burroughs run --dir` (read-only) and `--scratch` (writable).
- **`wasi:http@0.3`** (E2, [#1375](https://github.com/scttfrdmn/burroughs/issues/1375)): outgoing, over Go's
  `net/http` behind `ComponentConfig.AllowHTTP` and `--allow-http`, denied at the call
  ([#1383](https://github.com/scttfrdmn/burroughs/issues/1383), ADR 0135); and incoming, through
  `Component.Handler()` and `burroughs serve` ([#1384](https://github.com/scttfrdmn/burroughs/issues/1384) and
  [#1385](https://github.com/scttfrdmn/burroughs/issues/1385), ADRs 0136 and 0137).
- **UDP in `wasi:sockets@0.3`** (E3, [#1376](https://github.com/scttfrdmn/burroughs/issues/1376), ADR 0140), under
  the existing network grant: `InheritNetwork` and `--inherit-network` now grant UDP as well as TCP.
- **Five default-on divergences from the pin repaired** (D1, [#1373](https://github.com/scttfrdmn/burroughs/issues/1373)),
  which were `v0.15.0`'s futures and streams limits but for `future.write`'s `def:GuestBuffer` traps.
- **The contract's §6 R-5 append**, on Scott's stamp on [#1382](https://github.com/scttfrdmn/burroughs/issues/1382):
  a host-initiated call of a component export is a call, not readiness delivery.
- **The milestone's outcome witness is C4** ([#1380](https://github.com/scttfrdmn/burroughs/issues/1380)): a Go
  `net/http` service built by the Phase 4 fork (which is not published) serves HTTP through `wasi:http` under
  `burroughs serve --dir`, reads its configuration from the preopened directory on every request, and makes outgoing
  requests, and its client's output matches stock Go's byte for byte.

The public API it adds is `ComponentConfig.Preopens` and `AllowHTTP`, `Component.Handler()`, `burroughs serve`, and
`burroughs run --allow-http`, with `--dir` and `--scratch` reaching a component, on Scott's rulings; `serve`'s four
grant flags he ratified on 2026-11-28. Its known limits, among them a served response whose body the host produces
([#1386](https://github.com/scttfrdmn/burroughs/issues/1386)) and four new Windows limits, are on
[Known limits and status](limits-and-status.md).

## Done in v0.15.0: WASI 0.3 across more than one thread, behind a gate

`v0.15.0` (2026-11-24) adds `gate:cm-shared-memory`, **off by default**: with `BURROUGHS_CM_SHARED_MEMORY=1`, a
component's canonical memory may be shared (ADR 0129), its agents execute guest code at once, each a thread of its
spawner's task (ADR 0130), and it starts them itself through the spawn door `burroughs:threads/spawn@0.1.0`
(ADR 0131). The gate was added, not flipped, and a component using it is Burroughs-only, because the Canonical ABI
requires an unshared canonical memory. The milestone's outcome witness is C3
([#1345](https://github.com/scttfrdmn/burroughs/issues/1345)): a Go program at GOMAXPROCS 4, built by the Phase 4
fork (which is not published), runs inside a component under `burroughs run --inherit-network`, on four agents at once, and its output and its
`net/http` server's answers match stock Go's byte for byte. The milestone's other named items were discharged: §6
R-1's wake clause ([#1048](https://github.com/scttfrdmn/burroughs/issues/1048), discharged by E4,
[#1338](https://github.com/scttfrdmn/burroughs/issues/1338)), R-3's cross-agent payload witness
([#1227](https://github.com/scttfrdmn/burroughs/issues/1227), discharged by E5,
[#1339](https://github.com/scttfrdmn/burroughs/issues/1339)), and the contract's R-1 amendment and R-4 and T-1
appends, on Scott's stamp on [#1334](https://github.com/scttfrdmn/burroughs/issues/1334). By default it also fixed
`v0.14.0`'s futures limit ([#1325](https://github.com/scttfrdmn/burroughs/issues/1325)). The plan and its rulings are
on [#1332](https://github.com/scttfrdmn/burroughs/issues/1332). At `v0.15.0` a multi-threaded Go component did not
run on Windows ([#1165](https://github.com/scttfrdmn/burroughs/issues/1165)), until `v0.18.0`'s reservation there;
its other known limits are on [Known limits and status](limits-and-status.md).

## Done in v0.14.0: WASI 0.3 for a single-threaded component

`v0.14.0` (2026-11-22) serves WASI 0.3 to a component that imports it: `wasi:cli`, `wasi:clocks`, `wasi:random`,
`wait-for` and `wait-until`, `wasi:sockets` TCP and name lookup, with the network denied unless granted
(`ComponentConfig.InheritNetwork` and `AllowNameLookup`, `burroughs run --inherit-network` and
`--allow-ip-name-lookup`). The Phase 4 Go fork, which is not published, builds programs for `GOOS=wasip3` against it
(ADR 0114). The milestone's outcome witness is C2 ([#1242](https://github.com/scttfrdmn/burroughs/issues/1242)): a
fork-built `net/http` server serves a client outside the instance under `burroughs run --inherit-network`, and every
response is byte-identical to what the same source built by stock Go serves, and to what wasmtime 49.0.3 serves. The
plan and its rulings are on [#1140](https://github.com/scttfrdmn/burroughs/issues/1140). Its known limits are on
[Known limits and status](limits-and-status.md).

## Done in v0.12.0: guest-started threads, and four flips

`v0.12.0` (2026-10-28) delivered its milestone's headline, issue
[#1122](https://github.com/scttfrdmn/burroughs/issues/1122): *a fork-built Go program runs with real threads through
the public paths, with nothing supplied beyond the module*. It also fixed
[#1128](https://github.com/scttfrdmn/burroughs/issues/1128) and
[#1129](https://github.com/scttfrdmn/burroughs/issues/1129), and turned four Wasm 3.0 proposals on by default:
extended constant expressions, tail calls, multi-memory and memory64. Its open known limit on the threads side was the
Phase 4 fork's `LockOSThread` crash ([#1157](https://github.com/scttfrdmn/burroughs/issues/1157)), which the fork's
fix cleared for `v0.13.0`.

The open v1 issues around it then included engine-native safepoints and `stop(deadline)` as public surface (#515),
and the contract's open question on cancelling blocked host calls (§10.4, H-3, #13). Both were closed for `v0.18.0`
(above), and the per-thread execution context (#514) was closed on 2026-11-07. Host-started threads (a spawn in the
Go API) are not built.

## Default-off gate flips

**Three proposals stay gated off by default: GC, exception handling and, since `v0.19.0`, stack switching.** GC and
exception handling each have open work (#95; #172, #262). Stack switching's own suite is green on its lane, which is
its acceptance condition and not its flip, and since `v0.20.0` a `wasip1` guest opts into it, with GC and exception
handling, through `FeatureStackSwitching`. The
conformance harness runs a per-gate lane for each default-off gate, measuring what turning that gate on alone would
change (stack switching's lane is off the board: the proposal's own four files, with GC and exception handling on
beside it), and the forecasts for the six original flips are on [#1131](https://github.com/scttfrdmn/burroughs/issues/1131).
Four of the six flipped in `v0.12.0`, each its own stamped event with a stated rollback (`BURROUGHS_<GATE>=0`), and
each listed in `CHANGELOG.md` under **Added** with its `gate:` name. **Of the 182 vectors that need two or more gates
at once, none was answered by those four alone**: each also needs EH or GC.

Turning a gate on by default and adding a public `Feature` to request it are separate things, and `v0.20.0` did the
second without the first: `FeatureStackSwitching` opens `gate:stack-switching`, `gate:gc` and
`gate:exception-handling` for one `wasip1` guest's decode, and none of the three defaults on (ADR 0166). GC and
exception handling have no `Feature` of their own: each is reachable only as that capability's side effect.

**Since `v0.25.0`, `gate:compiler` is off too,** and `v0.26.0` keeps it off. It is not a proposal but a build tag,
`burroughs_compiler`, and a default build does not contain the tier. Its flip would make the tag's behaviour the
default, and it is its own stamp-tier event, with its forecast pre-registered and its rollback stated (ADR 0203). ADR
0196 makes threshold X necessary for it, and reports Y beside it. Y's first reading is on
[#1904](https://github.com/scttfrdmn/burroughs/issues/1904), and X is not read.

## Later

- **The compiler tier** (v5) is no longer later work: since 2026-12-22 it is the phase, `v0.25.0` opened it
  ([above](#done-in-v0250-v5-opens)), and `v0.26.0` runs Go programs on it
  ([above](#done-in-v0260-the-compiler-tier-runs-go-programs)). Its method, ADR 0196, pre-registers the two thresholds
  the tier is judged by, measured on `janus.local` through pueue's `measured` group. Its form is ADR 0202's, behind an
  off build tag (ADR 0203), and threads on it are the next plan's ([above](#next-not-yet-planned)).
- **The rest of WASI 0.3** (v3): what contract §6 asks beyond what `v0.26.0` serves. What `v0.26.0` names as not yet
  reached includes a host-to-host stream copy, so a served response can be a body the host produced
  ([#1386](https://github.com/scttfrdmn/burroughs/issues/1386)). The Phase 4 fork's streaming and trailers, which
  `v0.16.0` named as not built, are built as its row F14, and `v0.17.0`'s C5 reads them. CM 0.3.1 is deferred
  (above). Of the contract's component-model questions, §10.2 is resolved in `v0.21.0` (ADR 0173: the engine owns the
  Canonical ABI in-house). §10.6 (`GOOS=wasip3` ABI negotiation: which clauses become reference host requirements in
  an eventual Go port proposal; [#15](https://github.com/scttfrdmn/burroughs/issues/15)) is no longer later work: it
  was the subject of v4, the phase from 2026-12-19 to 2026-12-22, and is resolved in `v0.24.0`, on Scott's stamp of 2026-12-21
  ([above](#done-in-v0240-v4s-census)).
- **The rest of stack switching** (v2): `v0.19.0` built the engine's half of contract §7, §10.5 is resolved, and
  `v0.20.0` gave it its consumer on the `wasip1` path (above). What v2 carries open, off its closed milestone, waits on
  a trigger: the component path's refusal (#1592) on a component guest that needs the capability, and the walk's
  limits (#1559, #1563) on Go's wasm backend no longer clobbering locals at calls, so that Go's GC needs the walk.
  v2's closing conditions held (#1570, #1598), and the phase line moved to v3 on 2026-12-11. (Named a `v0.17.0` candidate by
  ruling 1 on #1370, stack switching was left out of `v0.17.0` by Scott's direction on #1422.)
- **More component value kinds**: the component value surface grows when a guest needs a kind (ADR 0085's
  guest-driven rule). No specific next kind is scheduled.
- **Preview 1 retirement**: `WASIP1Config` is described as an on-ramp, to be retired once a Go toolchain that emits
  WASI 0.3 is usable (#688, now closed, was the recon of that condition).

## Not on the roadmap

- Peak-throughput parity with optimizing compilers such as Cranelift's or V8's (contract §1.1). The compiler tier, v5,
  is judged against the interpreter instead, by a threshold pre-registered before its first measurement (ADRs 0194
  and 0196). Scott's bar beside it, parity with wazero's compiler, single-threaded, is consistent with §1.1, since
  wazero's compiler is neither of those (ADR 0195).
- Browser embedding (contract §1). ADR 0200 records how a threaded Go program would reach a browser, as a separate
  host outside Burroughs, and nothing in the engine module runs in a browser.
- Production hardening against hostile modules, for contract v0.1 (§1.4).
