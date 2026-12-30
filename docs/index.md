---
title: Burroughs
description: A WebAssembly runtime in pure Go, language-directed for Go itself.
hide:
  - navigation
  - toc
---

<div class="bx-hero" markdown>

<h1 class="bx-wordmark"><img src="assets/wordmark.png" alt="Burroughs" width="1150" height="741"></h1>

<p class="bx-pipeline">Go &rarr; Wasm &rarr; Burroughs</p>

<p class="bx-tagline"><strong>A WebAssembly runtime written in pure Go, designed around one guest language: Go.</strong>
Correctness-neutral, performance-partisan. The B5000 favored ALGOL. Burroughs favors Go.</p>

[Read the docs](docs/index.md){ .md-button .md-button--primary }
[Read the blog](blog/index.md){ .md-button }
[GitHub](https://github.com/scttfrdmn/burroughs){ .md-button }

</div>

**In v0.12.0, a fork-built Go program runs through `burroughs run` with `GOMAXPROCS > 1`, several agents executing
guest code at once on OS threads, and garbage collection across them.**
[How that is witnessed, and what the witness does not show.](docs/threads-witness.md)

## What it is

- **Pure Go.** No cgo, and no dependency outside the Go standard library. Since 2026-12-22 Go assembly counts as pure
  Go, on Scott's answer *"Yes, assembly allowed, no cgo"* (ADR 0195). The module is
  `github.com/scttfrdmn/burroughs`, and Burroughs is a library first: its CLI's `burroughs run` goes through the same
  public API and nothing else.
- **Go-partisan, correctness-neutral.** Burroughs' host contract (threads, preemption, the memory model at host
  boundaries, stacks, the WASI 0.3 event loop) is written around what the Go runtime needs from a host. Any guest
  that conforms to the spec should run correctly, and the upstream WebAssembly spec test suite is how that is
  checked. Where a design tradeoff exists, the choice that favours Go wins, in API surface and optimization
  priorities, never in correctness.
- **An interpreter.** The pipeline is decoder, internal form, validator, interpreter, and a default build has no
  compiler. Since 2026-12-21 the roadmap's ladder draws one as v5, the rung after v4: a compiler tier behind a gate,
  with the interpreter kept as its oracle (ADR 0194). Since 2026-12-22 v5 is the phase (ADR 0195). Since `v0.25.0` the
  tier's form is chosen, machine code for amd64 and arm64 from an SSA pipeline ported from wazero's (ADR 0202), behind
  the `burroughs_compiler` build tag, off by default (ADR 0203). Since `v0.26.0`, under that tag, a single-agent Go
  program compiles whole on arm64 Linux and macOS and on amd64 Linux (ADRs 0204 and 0205), and every module outside
  the tier's set, threads among them, is declined whole to the interpreter.
- **A research engine first.** Production hardening against hostile modules is a stated non-goal of the current
  contract (v0.1).

The name comes from the Burroughs Large Systems (the B5000, 1961), stack machines designed so that one high-level
language would run best on them. Wasm is a stack machine too.

## What works today, in plain terms

As of `v0.26.0` (the release quoted below, when this page was last re-read):

- **Core WebAssembly** (the MVP and Wasm 2.0 features, plus SIMD, relaxed SIMD, and four Wasm 3.0 proposals:
  extended constant expressions, tail calls, multi-memory and memory64) runs, from Go (`burroughs.Instantiate`) or
  from the command line (`burroughs run`). The spec suite's core board reports no failures.
- **Go programs built with `GOOS=wasip1 GOARCH=wasm`** run through `WASIP1Config.Run` or `burroughs run`, with
  arguments, an environment, the standard streams, and read-only or writable directory grants. Since `v0.25.0`,
  `fd_read`, `fd_pread` and `random_get` check every guest buffer before reading: a buffer outside guest memory is
  `EFAULT`, and nothing is read (ADR 0197).
- **A WASI preview-1 guest can start its own threads.** A module that imports `"burroughs" "spawn"` and exports
  `mstart` starts agents on OS threads over its shared memory, through those same two paths. That is the door the
  Phase 4 Go fork uses, so a fork-built Go program runs with real threads. Since `v0.18.0`, a host that starts the
  program with `WASIP1Config.Start` can join, fault-check, stop, resume and close those threads through the handle it
  returns, and `WASIP1Config.Run` and `burroughs run` end on the first trap of one (exit code 4). `v0.18.0`'s witness
  is C6 ([#1479](https://github.com/scttfrdmn/burroughs/issues/1479)): threads012, a fork-built Go program with real
  threads, is stopped and resumed through the handle while `_start` is inside its first write, the threads it started
  are named, and it completes with stock Go's output. Core `Instantiate` supplies no imports, so it still starts no
  second thread; a core `Instance` can be closed, stopped and resumed. Host-started threads and embedder host
  functions are not built. Since `v0.25.0` threads are measured for throughput: a fork-built module computing three
  Benchmarks Game benchmarks is 6.77× faster at GOMAXPROCS 8 than at 1, by geomean, and go-notebook's eight-cell
  ensemble notebook 6.87× (ADRs 0199 and 0201). Pinned to one host core at GOMAXPROCS 8, each is about 2% slower than
  at width 1, so the speedup is the cores'.
- **Components** load, and their typed exports can be called from Go with `u32`, `string`, `list` and `record`
  values. The async component ABI, cancellation through `context`, and `wasi:cli/run` worlds work. Since
  `v0.13.0`, a component whose core module the spec rejects is refused at load, not run, and since `v0.22.0` so is a
  component that breaks one of the component model's own validation rules or its binary grammar (`ErrInvalid`). Since
  `v0.21.0`, a component gets the environment `--env` or `ComponentConfig.Env` gives it, and none by default. Since
  `v0.23.0`, a guest defines its own resources, a nested component type is read and judged, `thread.yield` and the
  sync stream copy run, and a stream or future end of a number element crosses a call from one component to another.
  Since `v0.24.0`, a sync `canon lower` of another component's async lift runs, and so does a sync call into another
  component's async-typed function that blocks: the caller waits for the callee's resolution (ADR 0192). A host call
  of an export lifted with the sync ABI whose result is a stream or future runs too, and its result's end is lifted
  with the reference's traps. A trap there is the call's own and locks the store. An end that lifts cleanly is
  dropped and the call declined by name, since a host call has nowhere to hold the end (ADR 0193). Since `v0.25.0`, a
  component instantiates a core module or a component it imports or aliases, passes a string to another component in
  utf16 and latin1+utf16 as well as utf8, and moves an own or borrow parameter across an async call from one component
  to another (ADR 0198). A canon over a 64-bit memory is declined by name, where it was refused as invalid.
- **Both upstream suites for the component model are read** (since `v0.21.0`): WebAssembly/component-model's `test/`,
  every directory of it, and wasi-testsuite's `wasm32-wasip3` tests, each on a lane where every non-pass is mapped to
  a named refusal or a filed defect. **At `v0.26.0`, as at `v0.22.0`, `v0.23.0`, `v0.24.0` and `v0.25.0`, neither
  lane reads a wrong answer in a default-on gate:** the WASI 0.3 lane's two failures are upstream's, which wasmtime
  fails too, and the component-model lane's only failing rows outside the files upstream itself excludes are two that
  read, in some runs, an order of work the reference model allows and wasmtime never makes, mapped `flaky`
  ([#1831](https://github.com/scttfrdmn/burroughs/issues/1831), carried past `v0.25.0`'s and `v0.26.0`'s cuts). Both
  lanes read at `v0.26.0` what they read at `v0.25.0`, which built the lane's three largest declines and took its
  declined rows from 37 to 13. **`v0.26.0` repairs one grave:** a served response's transmission future, which could
  resolve `connection-terminated` for a response sent whole when the body's setup had failed, now resolves `ok` however late its delivery runs (#1920).
  It is the one change a default build makes. Five failures CI read are not reproduced locally, one of them new, the
  WASI 0.3 lane's closed-port collision (#1921). What the lanes still decline, the two order rows and those five
  failures are on the [known limits page](docs/limits-and-status.md), each with its issue.
- **WASI 0.3 is served to a component** (since `v0.14.0`): `wasi:cli`, `wasi:clocks`, `wasi:random`, `wasi:sockets`
  TCP and name lookup, and since `v0.16.0` `wasi:filesystem`, `wasi:http` outgoing and incoming, and UDP. Each grant
  is denied unless given: a directory with `--dir` (read-only) or `--scratch` (writable), the network with
  `--inherit-network` (TCP and UDP) or `--allow-ip-name-lookup`, and outgoing HTTP with `--allow-http`, or their
  `ComponentConfig` fields. A component that exports `wasi:http/handler` is served over HTTP by `burroughs serve`,
  which grants outgoing HTTP as `wasmtime serve` does, or from Go by `Component.Handler()`, an `http.Handler`. By
  default each request runs on an instance of its own. Since `v0.17.0`, every instance is made from the component's
  one loaded form, and `--max-instance-tasks N` (or `ComponentConfig.MaxInstanceTasks`) lets up to N requests share an
  instance, each joining only while every request already in it is waiting; setting it asserts that the component
  supports that. `v0.14.0`'s witness is C2 ([#1242](https://github.com/scttfrdmn/burroughs/issues/1242)): a `net/http` server built
  by the Phase 4 fork for `GOOS=wasip3` serves a client outside the instance under `burroughs run --inherit-network`,
  and every response is byte-identical to what the same source built by stock Go serves, and to what wasmtime 49.0.3
  serves. `v0.16.0`'s witness is C4 ([#1380](https://github.com/scttfrdmn/burroughs/issues/1380)): a Go `net/http`
  service built by the fork serves HTTP through `wasi:http` under `burroughs serve --dir`, reads its configuration
  from the preopened directory on every request, and makes outgoing requests, and its client's output matches stock
  Go's byte for byte. `v0.17.0`'s witness is C5 ([#1430](https://github.com/scttfrdmn/burroughs/issues/1430)): a Go
  `net/http` service built by the fork, under `burroughs serve --max-instance-tasks 8`, holds eight requests in one
  instance, streams a response its client reads in pieces, sends and reads trailers, and sees a departed client end
  its request context. Its client's output matches stock Go's byte for byte, except on five lines where it matches
  wasmtime 49.0.3's. What serving cost against `v0.16.0` is measured in `v0.17.0`'s release notes. By default a
  component executes guest code on one agent at a time, and a served instance holds one request at a time.
- **WASI 0.3 across more than one thread** (since `v0.15.0`) is behind `gate:cm-shared-memory`, **off by default**
  (`BURROUGHS_CM_SHARED_MEMORY=1` turns it on). With it on, a component's canonical memory may be shared, and the
  component starts its own agents through the spawn door `burroughs:threads/spawn@0.1.0`; they execute guest code at
  once. `v0.15.0`'s witness is C3 ([#1345](https://github.com/scttfrdmn/burroughs/issues/1345)): a Go program at
  GOMAXPROCS 4, built by the Phase 4 fork, runs on four agents at once under `burroughs run`, and its output and its
  `net/http` server's answers match stock Go's byte for byte. Such a component is **Burroughs-only**: the Canonical
  ABI requires an unshared canonical memory, so no other engine accepts it.
- **Not yet:** stack switching on the component path, which refuses its capability by name
  ([#1592](https://github.com/scttfrdmn/burroughs/issues/1592)), and GC and exception handling as capabilities of
  their own: both stay gated off, and a `wasip1` guest reaches them only with stack switching (see the phase, below).
  A WASI 0.2 component is still granted no directory, and gets no clocks, random, sockets or http. Linux and macOS
  (64-bit) are built and tested; Windows
  runs the tests in a separate CI workflow as a measurement, not a gate, and is unsupported. Since `v0.18.0` a linear
  memory reserves address space on Windows too.
- **The phase.** Burroughs is in v5, a compiler tier, since Scott moved the phase line on 2026-12-22, after the
  `v0.24.0` cut. Approving the v0.25.0 plan ([#1845](https://github.com/scttfrdmn/burroughs/issues/1845)) in plan mode,
  he answered *"Move to v5 at approval"* (ADR 0195, superseding ADR 0190). v5's end point is ADR 0194's: every suite
  and lane green on the tier, with no answer differing from the interpreter's; every census requirement witness
  passing on it; the reference set faster under it than under the interpreter, by a threshold pre-registered before
  the first measurement; and its flip its own stamped event. Scott's bar is registered beside the speedup, not
  instead of it: parity, single-threaded, with wazero's compiler, with wasmtime as context. **`v0.25.0` was v5's
  opening.** ADR 0196 fixed v5's method before anything was measured, with both thresholds pre-registered, and the
  baselines, posted on [#1850](https://github.com/scttfrdmn/burroughs/issues/1850), put the interpreter 74.9× slower
  than wazero's compiler on Set P, ADR 0196's twelve programs, by geomean. ADR 0202 chose the tier's form, and
  **§10.1 is resolved** on Scott's sign-off of 2026-12-27 ([#1851](https://github.com/scttfrdmn/burroughs/issues/1851)).
  `gate:compiler`'s first slice compiled no Go program (ADR 0203). **`v0.26.0` runs Go programs on the tier**, on the
  plan [#1893](https://github.com/scttfrdmn/burroughs/issues/1893), with Scott's answers *"Go programs + amd64 + Y"*
  and *"Defer threads"*: Set P's twelve programs compile whole on arm64 Linux and macOS and on amd64 Linux and give their oracles' output, and
  Y's first reading ([#1904](https://github.com/scttfrdmn/burroughs/issues/1904)) has the tier's time at 1.340×
  wazero's compiler's by geomean, against a pre-registered 1.10, with nbody's 1.798 its largest ratio, against 1.50.
  It is reported, not judged, and the gate stays off. v5's end point is not reached: threads stay the interpreter's,
  so Set R and threshold X are not read on the tier. No gate flipped with the move, in `v0.25.0` or in `v0.26.0`. The
  plan's six closing conditions are
  [read as met against main on #1893](https://github.com/scttfrdmn/burroughs/issues/1893#issuecomment-8214087835), and
  four issues are carried past the tag with their reasons. v4's remainder runs beside v5 on milestone 23, whose one
  open issue is [#1831](https://github.com/scttfrdmn/burroughs/issues/1831).
  v4, the Go port's host contract, ran from 2026-12-19 to 2026-12-22, on Scott's ruling on
  [#1777](https://github.com/scttfrdmn/burroughs/issues/1777) after the `v0.23.0` cut (ADR 0190). v4 answered
  contract §10.6 clause by clause. A clause of §§2–8 is a reference host requirement when three things hold: a Go
  program the Phase 4 fork builds exercises it on a public path, judged by stock Go's output; the witness shows the
  clause was reached; and every other mechanism a Go port could use instead is ruled out with its reason. Otherwise it is a Burroughs
  extension, recorded with its reason. **`v0.24.0` is v4's census**, on the plan
  [#1804](https://github.com/scttfrdmn/burroughs/issues/1804): each clause is classed for two `GOOS=wasip3` ports, a
  single-agent one, the stock-shaped port an upstream proposal would start from, and the fork's threaded one, run with
  `gate:cm-shared-memory` opted in (ADR 0191). None is left open. The single port has 9 requirements and 30
  extensions, and the threaded port 19 and 20, each requirement witnessed on a Go program the fork builds. **§10.6 is
  resolved** on Scott's stamp of 2026-12-21 ([#15](https://github.com/scttfrdmn/burroughs/issues/15)): contract §10
  carries the census as a table, and the same stamp amended §8 M-2's MUST to a SHOULD, with the trigger that makes it
  a MUST again ([#1809](https://github.com/scttfrdmn/burroughs/issues/1809)). v4's six closing conditions are
  [read as met against main on #1804](https://github.com/scttfrdmn/burroughs/issues/1804#issuecomment-7938168662) for
  the cut. **The rung after v4 was drawn** on Scott's word of 2026-12-21
  ([#1833](https://github.com/scttfrdmn/burroughs/issues/1833), ADR 0194): v5, the phase now.
  v3, component model and WASI 0.3, ran from 2026-12-11, after `v0.20.0` discharged v2's closing conditions (ADR
  0168). v3's artifacts were built ahead of the line. **Its
  closing conditions are set on `v0.21.0`'s plan** ([#1617](https://github.com/scttfrdmn/burroughs/issues/1617)).
  `v0.21.0` was v3's instruments: both upstream suites read and mapped, with wrong answers in default-on gates still
  mapped rather than repaired (272 component-model rows to three defects and one row that passed or failed by run; 7
  WASI 0.3 tests to six defects). **`v0.22.0` repairs them,** and all five of v3's closing conditions are read as met
  against main on [#1687](https://github.com/scttfrdmn/burroughs/issues/1687). Scott held the line at v3 for
  `v0.23.0`, which repairs six async divergences found off the lanes' rows and builds the five largest declines, and
  the five conditions are read as met again on [#1731](https://github.com/scttfrdmn/burroughs/issues/1731). No gate
  flips in any of the three releases, none flipped with the move to v4, and none flips in `v0.24.0`. v2, stack switching, ran from 2026-12-04. **`v0.19.0` was v2's engine half:** the
  stack-switching proposal decodes, validates, reads as text and runs behind `gate:stack-switching`, and its own suite
  is green on its lane. To make a continuation capturable, Wasm calls stopped recursing on the Go stack (ADR 0162),
  which is on by default; what a guest observes is unchanged. **`v0.20.0` is v2's consumer:** a `wasip1` guest
  reaches the proposal by naming one capability, `FeatureStackSwitching` (`burroughs run --features=stack-switching`),
  which opens GC and exception handling with it for that guest's decode (ADR 0166). That is an opt-in, not a flip:
  all three gates stay off by default. `v0.20.0`'s witness is C8 ([#1579](https://github.com/scttfrdmn/burroughs/issues/1579)):
  a Go program built by the Phase 4 fork under `burroughsswitch` runs through `WASIP1Config.Run` with the capability,
  parks its goroutines through `switch` across agents, and prints stock Go's stdout byte for byte (ADR 0167). v2's
  closing conditions were read on [#1570](https://github.com/scttfrdmn/burroughs/issues/1570), and Scott's ruling on
  [#1598](https://github.com/scttfrdmn/burroughs/issues/1598) counts the continuation walk as held by the engine's own
  map.

The [known limits page](docs/limits-and-status.md) has the details, with issue numbers.

The release notes below are `v0.26.0`'s, quoted from the tag, and `v0.26.0` is the latest release.

--8<-- "generated/release.md"

## Where to go next

- **[Docs](docs/index.md)**: install, the CLI, the Go API, five tutorials, concepts, limits and the roadmap. Every
  example program on those pages is run by this site's CI against the latest Burroughs release.
- **[Blog](blog/index.md)**: *Building Burroughs*, a nineteen-part story of how the engine and its unusual process were
  built, from an empty repository to `v0.26.0`, where the compiler tier runs Go programs.
- **[GitHub](https://github.com/scttfrdmn/burroughs)**: the code, the `CHANGELOG.md`, the decision records, and the
  issue tracker, where the project's status lives.

Burroughs is licensed under Apache 2.0, &copy; 2026 Scott Friedman.
