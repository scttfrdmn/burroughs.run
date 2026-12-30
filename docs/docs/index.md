---
wip: true
---

# Burroughs user documentation

*Written against `v0.26.0` (its release notes dated 2026-12-30 (UTC)). Every example program, expected output and CLI transcript on these
pages is included from this site's `examples/` directory, which the site's CI runs against the latest Burroughs
release before anything publishes. A code block that is not run that way is labelled as a fragment.*

Burroughs is a WebAssembly runtime written in pure Go: no cgo, and no dependency outside the Go standard library. Its
module path is `github.com/scttfrdmn/burroughs`. It is **language-directed**: its host contract (threads,
preemption, the memory model at host boundaries, stacks, the WASI 0.3 event loop) is designed around what the Go
runtime needs from a host. Any guest that conforms to the spec should run correctly, and the upstream spec test suite
is how that is checked. Where a design choice has to favour one kind of guest, it favours Go.

The pipeline is decoder, then internal form, then validator, then interpreter. **A default build has no compiler.**
The published ladder draws one as v5, the rung after v4: a compiler tier behind a gate, with the interpreter kept as
its oracle (ADR 0194). Since 2026-12-22, after `v0.24.0`'s tag, v5 is the phase, on Scott's word, and Go assembly
counts as pure Go, with cgo still excluded (ADR 0195). **`v0.25.0` was v5's opening.** The tier's form is chosen:
machine code for amd64 and arm64 from an SSA pipeline ported from wazero's, with the interpreter on every other
platform (ADR 0202), and contract §10.1 is resolved on Scott's sign-off of 2026-12-27. **`v0.26.0` runs Go programs
on the tier:** behind the `burroughs_compiler` build tag, which is off, a single-agent Go program compiles whole on
arm64 Linux and macOS and on amd64 Linux (ADRs 0204 and 0205). Y's first reading has the tier's time at 1.340×
wazero's compiler's on Set P by geomean, against a pre-registered 1.10, reported and not judged
([#1904](https://github.com/scttfrdmn/burroughs/issues/1904)). Threads stay the interpreter's.

## Status at v0.26.0, in one screen

| Area | State |
| --- | --- |
| Core Wasm (MVP + Wasm 2.0 features) | Runs. The spec suite's core board has 0 failures (see [Conformance](concepts.md#conformance-the-spec-suite-board)). Since `v0.19.0` Wasm calls no longer recurse on the Go stack: every Wasm frame is a record on its stack (ADR 0162). That is on by default, and what a guest observes is unchanged. |
| Compiler tier (`gate:compiler`) | **Off since `v0.25.0`:** a default build does not contain it (ADR 0203). **Since `v0.26.0`**, under the `burroughs_compiler` build tag, a single-agent Go program compiles whole on arm64 Linux and macOS and on amd64 Linux, where `v0.25.0`'s first slice compiled only numeric code with no memory, on arm64. That covers memory with its data segments, `memory.copy` and `memory.fill`, imports and host calls through the interpreter's call path, tables with `call_indirect` and element segments, and private mutable globals (ADRs 0204 and 0205). A module with a shared memory, or one that imports `spawn`, is declined whole to the interpreter. Set P's twelve Go programs run on it with their oracles' output, and the poll no longer costs a loop its registers (ADR 0206). `BURROUGHS_COMPILER=0` runs the interpreter inside a tagged build. Its lane runs the tree under the tag: 865 of the core board's modules compile, and no answer differs from the interpreter's, on either ISA. Y's first reading is 1.340× wazero's compiler's time on Set P by geomean, against 1.10, reported and not judged ([#1904](https://github.com/scttfrdmn/burroughs/issues/1904)). Its limits are in [Known limits](limits-and-status.md#behind-gatecompiler-off-by-default). |
| SIMD, relaxed SIMD | On by default. |
| Extended constant expressions, tail calls, multi-memory, memory64 | On by default since `v0.12.0`, each with an environment rollback (`BURROUGHS_<GATE>=0`; see [Gates](concepts.md#gates)). |
| Threads (shared memory, atomics, wait/notify) | On by default, on every platform (the release *claim* covers linux and darwin; the default itself does not check the OS). **A `wasip1` guest starts its own threads** through the `"burroughs" "spawn"` import ([#1122](https://github.com/scttfrdmn/burroughs/issues/1122)). Since `v0.15.0` a component can start its own too, but only behind the default-off `gate:cm-shared-memory` (below). **Since `v0.18.0` a host reaches the threads a `wasip1` guest starts** through `WASIP1Config.Start`'s handle: it joins, fault-checks, stops, resumes and closes them (ADR 0152). Core `Instantiate` starts no second thread; since `v0.18.0` a core `Instance` has `Close`, `Fault`, `Stop` and `Resume` (ADR 0150). Host-started threads and embedder host functions are not built. **Since `v0.25.0` threads are measured for throughput:** a fork-built module computing three Benchmarks Game benchmarks is 6.77× faster at GOMAXPROCS 8 than at 1, by geomean (ADR 0199), and go-notebook's eight-cell ensemble notebook 6.87× (ADR 0201). Pinned to one host core at GOMAXPROCS 8, each is about 2% slower than at width 1, so the speedup is the cores'. |
| GC, exception handling | Gated **off**, with no capability of their own. **Since `v0.20.0`** a `wasip1` guest that names `FeatureStackSwitching` gets both with stack switching, for that guest's decode (ADR 0166); GC is one gate, so such a guest gets all of GC's region. Nothing else in the public API turns them on. |
| WASI preview 1 (`wasip1` commands) | Public path: `WASIP1Config.Run` and `burroughs run`, and since `v0.18.0` `WASIP1Config.Start`, which returns a `*WASIP1Process` with `Wait`, `Threads`, `Join`, `Fault`, `Stop`, `Resume` and `Close` (ADR 0152). Since `v0.18.0`, `Run` and `burroughs run` end on the first trap of a thread the guest started and return it as `ErrThreadFault` wrapping the `*Trap` (ADR 0156), `burroughs run` exits a preview-1 trap with 4 and a refused command with 3 ([#1475](https://github.com/scttfrdmn/burroughs/issues/1475)), and `Close` ends a thread parked in a host call that waits outside the engine (ADRs 0157 and 0158). `v0.18.0`'s witness is C6 ([#1479](https://github.com/scttfrdmn/burroughs/issues/1479)), below. Since `v0.20.0`, `Run`, `Start` and `IsCommand` accept `FeatureStackSwitching` (below). Since `v0.25.0`, `fd_read`, `fd_pread` and `random_get` check every guest buffer before reading: a buffer outside guest memory is `EFAULT`, and nothing is read (ADR 0197, grave [#1498](https://github.com/scttfrdmn/burroughs/issues/1498)). |
| Component model, async ABI, component-model threads | On by default. Values that cross the boundary: `u32`, `string`, `list`, `record`. A component whose core module the spec rejects is refused at load (since `v0.13.0`), and so, since `v0.14.0`, is one whose canon options break the component model's validation rules ([#1314](https://github.com/scttfrdmn/burroughs/issues/1314)). **Since `v0.21.0`** both upstream suites for the component model are read on lanes, with every non-pass mapped to a named refusal or a filed defect, and a component whose core module uses a gated proposal is refused as `ErrGated` (exit 6), where it matched no sentinel (grave [#1596](https://github.com/scttfrdmn/burroughs/issues/1596)). **Since `v0.22.0`** a component is validated at load (ADR 0177): one that breaks the component model's validation rules or its binary grammar is refused as `ErrInvalid`, at every door. The lanes' wrong answers in default-on gates are repaired, so at `v0.22.0` the component-model lane had no failing row outside the files upstream itself excludes. Since `v0.24.0` it has two, both in one order test and mapped flaky ([#1831](https://github.com/scttfrdmn/burroughs/issues/1831)), and at `v0.26.0` it still has them, carried past both cuts. Every other non-pass on it is a named refusal or a decline to a filed issue ([Known limits](limits-and-status.md#limits-on-default-on-paths-from-v0260s-release-notes)). **Since `v0.23.0`** a guest defines its own resources (ADR 0188), a nested component type is read and judged, `thread.yield` and the sync stream copy run (ADR 0189), and a stream or future end of a number element crosses a call between components (ADR 0187). A cross-component callee that declines locks the instance as a trap does, and `ErrInstanceLocked` then wraps that decline and `ErrUnsupported` (ADR 0186). **Since `v0.24.0`** a sync `canon lower` of another component's async lift, or of its async-typed sync lift that blocks, runs and waits for the callee's resolution (ADR 0192). A `Component.Call` of an export lifted with the sync ABI whose result is a stream or future runs the guest and lifts the result's end with the reference's traps: a trap there is the call's own and locks the store, and an end that lifts cleanly is dropped and the call returns `ErrUnsupported` naming it (ADR 0193). Between the two, the lane's declined rows fall from 71 to 37. **Since `v0.25.0`** a component instantiates a core module or a component it imports or aliases ([#1668](https://github.com/scttfrdmn/burroughs/issues/1668)), passes a string to another component in utf16 and latin1+utf16 as well as utf8 ([#1663](https://github.com/scttfrdmn/burroughs/issues/1663)), calls a sibling's canon lift of `resource.new`, `resource.drop` or `resource.rep` as it calls any lift, and moves an own or borrow parameter across an async cross-component call (ADR 0198). A `Component.Call` of a sync export whose result is an own traps where the reference's `lift_own` would, before the own is refused by name. A canon over a 64-bit memory is declined by name as `ErrUnsupported`, where it was refused as invalid (grave [#1887](https://github.com/scttfrdmn/burroughs/issues/1887)). The lane's three largest declines are built, and its declined rows fall from 37 to 13. A trap in a component's start function locks the store, as a trap in any later call does, and the load fails either way, as it did (ADR 0192's point 8). |
| WASI 0.3 host for components | **Since `v0.14.0`:** `wasi:cli` (stdin, stdout, stderr, environment, exit), `wasi:clocks`, `wasi:random`, `wait-for` and `wait-until`, `wasi:sockets` TCP, and name lookup. **Since `v0.16.0`:** `wasi:filesystem` (every `descriptor` method) beneath each granted directory, `wasi:http` outgoing and incoming, and UDP. Each grant denies by default: directories (`ComponentConfig.Preopens`; `burroughs run --dir`, read-only, and `--scratch`, writable), the network (`InheritNetwork`, which grants TCP and UDP, and `AllowNameLookup`; `--inherit-network` and `--allow-ip-name-lookup`), and outgoing HTTP (`AllowHTTP`; `--allow-http`). A component that imports `wasi:http` links and runs ungranted, and its `send` answers `HTTP-request-denied`. **Since `v0.21.0`** a component's environment is what `ComponentConfig.Env` (`--env`) gives it, none by default (ADR 0170). **Since `v0.22.0`** `wasi:sockets` TCP serves its keep-alive, hop-limit and buffer-size options (ADR 0176). `v0.14.0`'s witness is C2 ([#1242](https://github.com/scttfrdmn/burroughs/issues/1242)): a `net/http` server built by the Phase 4 fork for `GOOS=wasip3`, run under `burroughs run --inherit-network`, serves a client outside the instance, and every response is byte-identical to what the same source built by stock Go serves, and to what wasmtime 49.0.3 serves. By default a component executes guest code on one agent at a time. |
| Serving HTTP | **Since `v0.16.0`:** `burroughs serve` and `Component.Handler()` serve a component's `wasi:http/handler` export, by default each request on an instance of its own, as `wasmtime serve` does (ADR 0137). **Since `v0.17.0`:** every instance is walked from the component's one loaded form, which is decoded and validated once (ADR 0141), and `ComponentConfig.MaxInstanceTasks` (`burroughs serve --max-instance-tasks N`, default 1) lets one instance hold up to N requests, a request joining only while every task in it is parked; setting it above one asserts the guest supports concurrent tasks (ADR 0148). `v0.16.0`'s witness is C4 ([#1380](https://github.com/scttfrdmn/burroughs/issues/1380)): a Go `net/http` service built by the Phase 4 fork serves HTTP under `burroughs serve --dir`, reads its configuration from the preopened directory on every request, and makes outgoing requests, and its client's output matches stock Go's byte for byte. `v0.17.0`'s witness is C5 ([#1430](https://github.com/scttfrdmn/burroughs/issues/1430)): a fork-built Go `net/http` service under `burroughs serve --max-instance-tasks 8` holds eight requests in one instance, streams a response, sends and reads trailers, and sees a departed client end its request context, and its client's output matches stock Go's byte for byte except on five lines, which match wasmtime 49.0.3's. |
| WASI 0.3 across more than one thread | **Since `v0.15.0`, behind `gate:cm-shared-memory`, off by default** (`BURROUGHS_CM_SHARED_MEMORY=1`). With it on, a component's canonical memory may be shared (ADR 0129), its agents execute guest code at once, each a thread of its spawner's task (ADR 0130), and it starts them itself through the spawn door `burroughs:threads/spawn@0.1.0` (ADR 0131). **Burroughs-only:** the Canonical ABI requires an unshared canonical memory, so no other engine accepts such a component; with the gate off it is refused by name (exit 5). `v0.15.0`'s witness is C3 ([#1345](https://github.com/scttfrdmn/burroughs/issues/1345)). |
| WASI 0.2 host for components | Partial: `wasi:cli` and `wasi:io` streams, part of each. Filesystem, clocks, random, sockets and http are absent: a WASI 0.2 component's `get-directories` answers an empty list, whatever it is granted. |
| Platforms | 64-bit Linux and macOS are built and tested. Windows runs the tests in CI as a measurement, not a gate, and is unsupported. Since `v0.18.0` a linear memory reserves address space on Windows too, through `VirtualAlloc` (ADR 0153), so a shared memory is no longer capped at 128 pages there. `v0.26.0`'s platforms are unchanged for a default build. Under the `burroughs_compiler` build tag, arm64 Linux and macOS compile and, since `v0.26.0`, amd64 Linux with SSE4.1 and POPCNT, and every other platform runs the interpreter. |
| Stack switching (contract §7) | **Since `v0.19.0`, v2's engine half; since `v0.20.0`, reachable on the `wasip1` path.** The stack-switching proposal decodes, validates, reads as text and runs behind `gate:stack-switching`, which is off by default and has no environment variable. Its own suite is green on its lane, which is the gate's acceptance condition and not its flip. A `wasip1` guest reaches it by naming one capability, `FeatureStackSwitching`, through `WASIP1Config.Run`, `Start` and `IsCommand` or `burroughs run --features=stack-switching`, which opens GC and exception handling with it for that guest's decode (ADR 0166). That is an opt-in, not a flip. The component path refuses the capability by name as `ErrUnsupported` ([#1592](https://github.com/scttfrdmn/burroughs/issues/1592)). `v0.20.0`'s witness is C8 ([#1579](https://github.com/scttfrdmn/burroughs/issues/1579)), below. |

Details and issue links are in [Known limits and status](limits-and-status.md).

## The experimental apparatus

Burroughs' thesis is that a Wasm engine can be designed to the Go runtime's specification. Three things together
test it:

- **Burroughs**, the engine;
- **the Phase 4 Go fork**, a modified Go toolchain whose `wasip1` port starts real threads through Burroughs' spawn
  import. Stock Go's `wasip1` port is single-threaded. Since `v0.14.0` the fork also builds Go programs for
  `GOOS=wasip3` against WASI 0.3 (ADR 0114), and since `v0.15.0` its `wasip3` port also starts real threads inside a
  component, through Burroughs' component spawn door. For `v0.16.0` its `wasip3` port gained `os` file operations
  over `wasi:filesystem`, an `http.RoundTripper` over `wasi:http`'s `send`, UDP, and the first slice of a reactor
  that exports `handle`. For `v0.17.0` that reactor gained streamed bodies, trailers both ways, the transmission
  future and cancel (its row F14), and N tasks on one instance (F15). For `v0.20.0`, under GOEXPERIMENT
  `burroughsswitch`, its goroutines park through stack switching (ADR 0167). The fork is not published;
- **the Go-runtime torture suite** ([#406](https://github.com/scttfrdmn/burroughs/issues/406)): Go programs built with
  the fork, each of whose observable results must match the same program built with stock Go.

[The v0.12.0 threads witness](threads-witness.md) is one of the apparatus's readings, with what it does and does not
show. `v0.14.0`'s witness is C2 ([#1242](https://github.com/scttfrdmn/burroughs/issues/1242)), whose test is
[`cmd/burroughs/c2http_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.14.0/cmd/burroughs/c2http_test.go):
the fork-built `net/http` server above, against a reading taken from the same source built by stock Go and against
wasmtime 49.0.3. `v0.15.0`'s witness is C3 ([#1345](https://github.com/scttfrdmn/burroughs/issues/1345)), whose test
is [`cmd/burroughs/c3multim_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.15.0/cmd/burroughs/c3multim_test.go):
one Go source at GOMAXPROCS 4, built three ways (stock Go natively for the reading, and the fork's multi-M and
single-M `wasip3` builds), whose multi-M build runs on four agents at once under `burroughs run` with
`gate:cm-shared-memory` on, and matches the reading byte for byte. `v0.16.0`'s witness is C4
([#1380](https://github.com/scttfrdmn/burroughs/issues/1380)), whose tests are in
[`cmd/burroughs/c4svc_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.16.0/cmd/burroughs/c4svc_test.go):
`p3svc`, a Go `net/http` service built by the fork for `GOOS=wasip3` and served by `burroughs serve --dir`. It reads
its configuration from the preopened directory on every request, and proxies requests to a peer through
`http.DefaultTransport`. Its client's stdout matches stock Go's reading byte for byte, and at the fork step it read
the same under wasmtime 49.0.3 `serve`. The wasm was built before the reading was taken, so C4 does not claim C2's
and C3's reading-first order. `v0.17.0`'s witness is C5 ([#1430](https://github.com/scttfrdmn/burroughs/issues/1430)),
whose tests are in
[`cmd/burroughs/c5hold_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.17.0/cmd/burroughs/c5hold_test.go):
`p3hold`, F15's service, served by `burroughs serve --scratch STATE:/state` at the default ceiling and with
`--max-instance-tasks 8`, ten runs an arm, with its client outside the instance. At 8 it holds eight requests in one
instance, by the guest's own count. Its client's stdout is stock go1.26.9's reading byte for byte, except on five
lines, which are wasmtime 49.0.3's, and at the default ceiling one more, which reads one task per instance.
`v0.18.0`'s witness is C6 ([#1479](https://github.com/scttfrdmn/burroughs/issues/1479)), whose test is
[`c6_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.18.0/c6_test.go): threads012, the fork-built Go program
the v0.12.0 witness runs, through `WASIP1Config.Start`. It is stopped and resumed while `_start` is inside its first
write, the threads it started are named, and it completes with stock Go's output. `v0.19.0`'s witness is C7
([#1532](https://github.com/scttfrdmn/burroughs/issues/1532)), whose test is
[`internal/interp/release_v0190_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.19.0/internal/interp/release_v0190_test.go):
one WAT guest with `gate:stack-switching` on, driven through the engine's internal API, since at `v0.19.0` the gate
was internal. It runs green threads through `switch`, a generator through `suspend` and `resume`, 5000 frames of
recursion inside a continuation, a `resume_throw` caught inside the continuation, and a stop and resume of two agents,
one of which resumes the other's continuation. `v0.20.0`'s witness is C8
([#1579](https://github.com/scttfrdmn/burroughs/issues/1579)), whose test is
[`forkgoswitch_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.20.0/forkgoswitch_test.go): a Go program
built by the fork, committed under `internal/wasi/testdata/goswitch020/` with its `PROVENANCE`, run through the public
`WASIP1Config.Run` with `FeatureStackSwitching`. Built under `burroughsspawn` and `burroughsswitch`, at
`GOMAXPROCS=4`, it prints stock Go's stdout byte for byte, and the engine counts switches to a continuation another
agent suspended. Built under `burroughsswitch` alone, on one agent, it prints stock Go's stdout and counts none.
Without the capability it is `ErrGated`.
`v0.24.0`'s witnesses are the census's (ADR 0191): each requirement row of the registry,
[`internal/testenv/testdata/host-clause-census.tsv`](https://github.com/scttfrdmn/burroughs/blob/v0.24.0/internal/testenv/testdata/host-clause-census.tsv),
names a test that runs a Go program the fork builds on a public path, judges it by stock Go's output, and asserts
that the clause was reached, an assertion a neuter fails. `TestEveryHostClauseIsCensused` reads the clause IDs from
the contract, and refuses a missing row, a missing witness, or a witness with no `NEUTER` line.
`v0.25.0`'s Go-program witnesses are its thread measurements' (ADRs 0199 and 0201).
[`internal/wasi/c1threads_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.25.0/internal/wasi/c1threads_test.go)
runs a module the fork builds, computing the Benchmarks Game's mandelbrot, spectral-norm and fannkuch-redux, at
GOMAXPROCS 1 and 4. Every output has the Game's sha256; at width 1 one chunk is in flight at a time, and at width 4 at
least two are, with the engine's `PeakExecutingAgents` at least the module's count.
[`internal/wasi/c2ensemble_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.25.0/internal/wasi/c2ensemble_test.go)
runs go-notebook's eight-cell ensemble notebook, its generated main compiled by the fork, at GOMAXPROCS 1 and 4 and
under the notebook's own `--serial` neuter, and every output is its native build's byte for byte. What the second shows is
concurrency, not parallelism: the claim about cores is the measured speedup, with one host core as its neuter.
`v0.26.0`'s Go-program witness is Set P on the tier (T6, [#1901](https://github.com/scttfrdmn/burroughs/issues/1901),
and A1, [#1903](https://github.com/scttfrdmn/burroughs/issues/1903)): `xbench`'s tier arm checks each of Set P's
twelve programs, built by stock Go, under a tagged build, and refuses one that did not run whole on the tier, by a
reach report read from outside its process.
This site has no docs page on C2, C3, C4, C5, C6, C7 or C8, on the census's witnesses, or on `v0.25.0`'s or
`v0.26.0`'s, yet; [post 17](../blog/posts/17-the-first-measured-thread-speedup.md) on the blog covers `v0.25.0`'s.

## How these docs are organised

- **[Getting started](getting-started.md)**: install, build the CLI, and run your first module.
- **[CLI reference](cli.md)**: `burroughs run`, `serve`, `inspect` and `version`, every flag, the value syntax, how
  a file is routed, and the exit codes.
- **[Embedding guide](embedding.md)**: the Go API, type by type, with what each call does and returns.
- **Tutorials**, each ending in a run:
  1. [Call an exported function from WAT](tutorials/01-call-an-export.md)
  2. [Run a Go program built for WASI preview 1](tutorials/02-wasip1-go-program.md)
  3. [Load a component and call typed exports](tutorials/03-components.md)
  4. [Traps, refusals, gates and the environment switches](tutorials/04-traps-and-refusals.md)
  5. [A cancellable long job](tutorials/05-a-cancellable-long-job.md)
- **[Concepts](concepts.md)**: the contract in plain terms, gates, conformance, and the trap / refused / declined /
  unsupported / gated vocabulary.
- **[Known limits and status](limits-and-status.md)**: what is and is not supported, with issue numbers.
- **[Roadmap](roadmap.md)**: what is decided, without dates. Subject to change.

## The examples

Every example program lives in this site's repository under `examples/`. Each is its own Go module whose `go.mod`
requires `github.com/scttfrdmn/burroughs v0.26.0` from the Go module proxy, with no local `replace`. Before the site
publishes, its CI (`scripts/run-examples.sh`) resolves the latest Burroughs release tag, points each example at it,
runs it, and compares what it prints with the committed expected output; any difference fails the build. The
component fixtures that tutorial 3 and the CLI transcripts use are fetched from the engine repository's
`internal/component/testdata/` at that tag, and the `wasip1` Go guest is built with the stock toolchain
(`GOOS=wasip1 GOARCH=wasm`).

| Directory | What it shows |
| --- | --- |
| `examples/embed-core/` | `Instantiate`, `Call`, multiple results, argument checking, traps, `Global`, `ParseValue` |
| `examples/refusals/` | one module per error classification, and `BURROUGHS_THREADS=0` |
| `examples/wasip1/` | a Go `wasip1` guest (`guest/`) and a Go host that runs it (`host/`) |
| `examples/component/` | `LoadComponent`, record, string and list values, the trap lock, `Close`, `ComponentConfig.Run` |
| `examples/describe/` | tutorial 4's error-branching template, run over one error of each kind |
| `examples/cli/` | the `burroughs` CLI sessions whose transcripts these pages show, run with the CLI built at the tag |
| `examples/fs/` | not a module: the two files a component reads and writes through `--dir` and `--scratch` in the [CLI reference](cli.md#components-through-the-cli) |

## Where the authoritative text lives

These pages are a reader's guide. When they disagree with the source, the source wins:

- the package documentation (`go doc -all github.com/scttfrdmn/burroughs`);
- the repository's `README.md` and `CHANGELOG.md` (each release since `v0.7.0` has a **Known limits** list);
- `docs/burroughs-contract-v0.1.md`, the normative host contract;
- `docs/decisions/`, the decision records (ADRs) cited throughout, each with a `Status:` line.

Project state (issues, milestones, the roadmap) is kept on GitHub at
[scttfrdmn/burroughs](https://github.com/scttfrdmn/burroughs), not in files.

Burroughs is Apache 2.0, © 2026 Scott Friedman.
