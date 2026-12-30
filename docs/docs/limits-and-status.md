---
wip: true
---

# Known limits and status

*This list is as of `v0.26.0` (its release notes dated 2026-12-30 (UTC)). It is drawn from that release's **Known
limits** in `CHANGELOG.md`, from the repository README, and from behaviour observed while writing these docs; observed
items are marked. The issue states were read from GitHub's issues API on 2026-12-30 (UTC), after the tag. For
anything later, check the newest release block in `CHANGELOG.md`.*

## Phase

Burroughs is in **v5, a compiler tier**, since 2026-12-22, on Scott's word in plan mode at the approval of the v0.25.0
plan ([#1845](https://github.com/scttfrdmn/burroughs/issues/1845)): *"Move to v5 at approval"* (ADR 0195,
[recorded on #1847](https://github.com/scttfrdmn/burroughs/issues/1847#issuecomment-7974695090), superseding ADR
0190). v5's end point is ADR 0194's: every suite and lane green on the tier, with no answer differing from the
interpreter's; every census requirement witness passing on it; the reference set faster under it than under the
interpreter, by a threshold pre-registered before the first measurement; and its flip its own stamped event. Scott's
bar is registered beside the speedup, not instead of it: parity, single-threaded, with wazero's compiler, with
wasmtime as context. **Go assembly counts as pure Go**, on his answer *"Yes, assembly allowed, no cgo"*, and cgo, a C
toolchain and any dependency in the engine's `go.mod` stay excluded. v5's first plan is the v0.25.0 plan, and its v5
rows are on milestone 25 (`v5 compiler tier`). **`v0.25.0` was v5's opening.** ADR 0196 fixed v5's method before
anything was measured, with both thresholds pre-registered, and B3's baselines, posted on
[#1850](https://github.com/scttfrdmn/burroughs/issues/1850), put the interpreter 74.9× slower than wazero's compiler
on Set P by geomean. ADR 0202 chose the tier's form: machine code for amd64 and arm64 from an SSA pipeline ported from
wazero's, with the interpreter on every other platform. **§10.1 is resolved** on Scott's sign-off of 2026-12-27
([recorded on #1851](https://github.com/scttfrdmn/burroughs/issues/1851#issuecomment-8130839982)). `gate:compiler`'s
first slice compiled only modules with no memory (ADR 0203). **`v0.26.0` runs Go programs on the tier**, on the plan
[#1893](https://github.com/scttfrdmn/burroughs/issues/1893), approved by Scott in plan mode on 2026-12-28 with his
answers *"Go programs + amd64 + Y"* and *"Defer threads"*, its rows on milestone 25. The tier compiles the whole of a
single-agent Go program, on arm64 Linux and macOS and on amd64 Linux (ADRs 0204 and 0205), and Set P's twelve programs
run on it with their oracles' output. **`gate:compiler` stays off:** a default build does not contain the tier, and
its limits are [listed separately](#behind-gatecompiler-off-by-default). **Y's first reading** is posted on
[#1904](https://github.com/scttfrdmn/burroughs/issues/1904): the tier's time is 1.340× wazero's compiler's on Set P by
geomean, against a pre-registered 1.10, and its largest ratio is 1.798 (nbody), against 1.50. It is reported, not
judged, since judging belongs to the flip. v5's end point is not reached: threads stay the interpreter's, by Scott's
answer, so Set R and threshold X are not read on the tier. No gate flipped with the move, in `v0.25.0` or in
`v0.26.0`. The v0.26.0 plan's closing conditions are
[read against main on #1893](https://github.com/scttfrdmn/burroughs/issues/1893#issuecomment-8214087835): all six are
met, and four issues are carried past the tag with their reasons, #1831, #1921, #1925 and #1928. v4's remainder runs
beside v5 on milestone 23 (`v4 Go port host contract`), and [#1831](https://github.com/scttfrdmn/burroughs/issues/1831)
is the one row of it still open, carried past the cut with its two order rows mapped `flaky`
([below](#limits-on-default-on-paths-from-v0260s-release-notes)).

v4, **the Go port's host contract**, ran from 2026-12-19 to 2026-12-22, on Scott's word after `v0.23.0` (ADR 0190,
[recorded on #1777](https://github.com/scttfrdmn/burroughs/issues/1777#issuecomment-7882910349)). v4 answered contract
§10.6: which clauses of §§2–8 a Go port requires of its host, and which stay Burroughs extensions. A clause is a
requirement only when a Go program the Phase 4 fork builds exercises it on a public path, judged by stock Go's output,
the witness shows the clause was reached, and every other mechanism a Go port could use instead is ruled out with its
reason ([amended before the ADR merged](https://github.com/scttfrdmn/burroughs/issues/1777#issuecomment-7893188517)).
**`v0.24.0` is v4's census**, on the plan [#1804](https://github.com/scttfrdmn/burroughs/issues/1804), approved by
Scott in plan mode on 2026-12-20 with his answers *"wasip3, two profiles"* and *"A table under §10.6"*. Each clause has
one row per profile in a registry, `internal/testenv/testdata/host-clause-census.tsv`, whose control reads the clause
IDs from the contract (ADR 0191). The **single** profile is the stock-shaped `GOOS=wasip3` port an upstream proposal
would start from, and the **threaded** profile is the fork's `burroughsspawnp3` build, run with
`gate:cm-shared-memory` opted in. No row is open. The single profile has 9 requirements and 30 extensions, and the
threaded profile 19 and 20, each requirement witnessed on a Go program the fork builds. **§10.6 is resolved**, on
Scott's stamp of 2026-12-21 ([recorded on #15](https://github.com/scttfrdmn/burroughs/issues/15#issuecomment-7932539284)):
contract §10 carries the census as a table, which the control holds equal to the registry. The same stamp amended §8
M-2's MUST to a SHOULD ([recorded on #1809](https://github.com/scttfrdmn/burroughs/issues/1809#issuecomment-7932539943)).
v4's six closing conditions are
[read as met against main on #1804](https://github.com/scttfrdmn/burroughs/issues/1804#issuecomment-7938168662) for
the cut, and Scott moved the line on 2026-12-22, at the v0.25.0 plan's approval (above). The census's own limits are
[on the list below](#limits-on-default-on-paths-from-v0260s-release-notes). **The rung after v4 was drawn** on Scott's
word of 2026-12-21 ([recorded on #1833](https://github.com/scttfrdmn/burroughs/issues/1833#issuecomment-7932540237),
ADR 0194): v5, a compiler tier behind a gate, with the interpreter kept as its oracle, which is the phase now (above).

v3, **the component-model and WASI 0.3 phase**, ran from 2026-12-11 to 2026-12-19, on Scott's word after `v0.20.0`
(ADR 0168, [recorded on #1598](https://github.com/scttfrdmn/burroughs/issues/1598#issuecomment-7640520915)). v3's
artifacts were built ahead of the phase line, and its closing conditions are on the v0.21.0 plan
([#1617](https://github.com/scttfrdmn/burroughs/issues/1617)), on Scott's answer *"Read and mapped"*. **`v0.21.0` was
v3's instruments:** both upstream suites for the component model are read on lanes, with every non-pass mapped to a
filed defect or to the ruling that refuses it. Contract §6's clauses are witnessed on public paths or recorded vacuous
on the default path with the reason, and §10.2 is resolved (ADR 0173). The lanes' mapped fails were wrong answers in
default-on gates. **`v0.22.0` repaired them**, on the plan [#1687](https://github.com/scttfrdmn/burroughs/issues/1687):
at `v0.22.0` the component-model lane had no failing row outside the files upstream itself excludes, and no row that
passed or failed by run, and the WASI 0.3 lane's two failures were upstream's. Since `v0.24.0` two of the
component-model lane's rows are mapped `flaky` ([#1831](https://github.com/scttfrdmn/burroughs/issues/1831)), and at
`v0.26.0` they still are. All five of v3's closing conditions are read as met
against main on #1687. Scott held the line at v3 for one more release, and **`v0.23.0` repairs six async divergences
found off the lanes' rows and builds the five largest declines**, on the plan
[#1731](https://github.com/scttfrdmn/burroughs/issues/1731). The conditions are read as met again on #1731, and
Scott's ruling on [#1777](https://github.com/scttfrdmn/burroughs/issues/1777) drew the rung after v3 and moved the
line to it. Milestone 5 is closed, its last open issue moved to milestone 23. No gate flips in any of the three
releases, and none flipped with the move. v2, the stack-switching
phase, ran from 2026-12-04, on Scott's word after `v0.18.0` (ADR 0161,
[recorded on #1514](https://github.com/scttfrdmn/burroughs/issues/1514#issuecomment-7431147624)). **`v0.19.0` was
v2's engine half**, on the plan [#1517](https://github.com/scttfrdmn/burroughs/issues/1517): the stack-switching
proposal decodes, validates, reads as text and runs behind `gate:stack-switching`, and its own suite is green on its
lane, which is the gate's acceptance condition and not its flip. **`v0.20.0` is v2's consumer**, on the plan
[#1570](https://github.com/scttfrdmn/burroughs/issues/1570): a `wasip1` guest reaches the proposal by naming one
capability, `FeatureStackSwitching`, which opens GC and exception handling with it, and Go programs built by the Phase
4 fork under `burroughsswitch` park their goroutines through `switch` on that path, across agents (ADRs 0166 and
0167). No gate flips: the gate stays off by default, and the component path refuses the capability by name
([below](#behind-gatestack-switching-off-by-default)). **`v0.20.0` discharged v2's closing conditions**, read against
main on #1570. Scott's ruling on #1598 counts §7 S-3, the continuation walk, as held by the engine's own map, so a
public walk waits for a consumer. Milestone 4 (`v2 stack switching`) is closed. As with v1, the release did not move
the phase line; Scott's word did. v0's closure conditions were all discharged at `v0.4.0`.
**`v0.18.0` discharged v1's closing conditions**: the issues they named are closed, milestone 3 (`v1 threads +
safepoints`) is closed, and C6 is green on the Linux, macOS and Windows lanes. That release did not move the phase
line; Scott's word did. `1.0.0` is reserved: closing v1 is a `0.x` release, and `v1.0.0` waits
for Scott's separate word (ADR 0004, amended). A minor carries no milestone claim of its own: ADR 0004's
2026-08-28 amendment decoupled the digit from the milestone mapping, so what a release claims is written in its own
changelog block.

## What works

- **Core WebAssembly**, MVP and Wasm 2.0, plus SIMD, relaxed SIMD, and since `v0.12.0` extended constant
  expressions, tail calls, multi-memory and memory64, through `Instantiate` / `Instance.Call` and `burroughs run`. The
  spec suite's core board reported 0 failures at `v0.26.0`, unchanged from `v0.25.0`, `v0.24.0`, `v0.23.0`, `v0.22.0`,
  `v0.21.0`, `v0.20.0`, `v0.19.0`, `v0.18.0`, `v0.17.0`, `v0.16.0`, `v0.15.0`, `v0.14.0`, `v0.13.0` and `v0.12.0` (see [Conformance](concepts.md#conformance-the-spec-suite-board)).
  Since `v0.18.0` a core `Instance` has `Close`, `Fault`, `Stop` and `Resume` (ADR 0150). Since `v0.19.0` Wasm calls
  no longer recurse on the Go stack, since every Wasm frame is a record on its stack (ADR 0162). That is on by
  default, and what a guest observes is unchanged.
- **WASI preview 1 commands**, such as Go programs built with `GOOS=wasip1`, through `WASIP1Config.Run` and
  `burroughs run`, with args, env, the standard streams, read-only preopens and writable scratch preopens. Since
  `v0.25.0` a guest's `fd_read`, `fd_pread` and `random_get` check every buffer before reading: a buffer outside guest
  memory is `EFAULT` and nothing is read, so the host's allocation is bounded by the guest's memory (ADR 0197).
- **Guest-started threads on that path** (since `v0.12.0`, [#1122](https://github.com/scttfrdmn/burroughs/issues/1122)).
  A module that imports `"burroughs" "spawn"`, with type `(i32) -> ()` or `(i32) -> (i32)`, and exports `mstart`
  of type `(i32) -> ()`, starts a new agent on an OS thread over its shared memory each time it calls the import.
  Contract §2 T-1 names the door. `v0.12.0`'s end-to-end witness is a fork-built Go program whose output matches
  stock Go's, with several agents executing at once. Since `v0.17.0` it asserts that at a rendezvous the guest
  reaches and at the engine's exact high-water mark of executing agents, not a timed sample
  ([#1448](https://github.com/scttfrdmn/burroughs/issues/1448); see [the witness](threads-witness.md)). **Since
  `v0.25.0` they are measured for throughput** (ADRs 0199 and 0201), on janus's `measured` queue: a module the Phase 4
  fork builds, computing three Benchmarks Game benchmarks, is 6.77× faster at GOMAXPROCS 8 than at 1, by geomean, and
  go-notebook's eight-cell ensemble notebook is 6.87× faster. Pinned to one host core at GOMAXPROCS 8, each is about
  2% slower than at width 1, so the speedup is the cores'.
- **A host reaches those threads** (since `v0.18.0`, ADR 0152). `WASIP1Config.Start` returns a `*WASIP1Process`
  whose `Wait`, `Threads`, `Join`, `Fault`, `Stop`, `Resume` and `Close` reach `_start` and every thread the guest
  started. `WASIP1Config.Run` and `burroughs run` end on the first trap of such a thread, and return it as
  `ErrThreadFault` wrapping the `*Trap`, exit 4 from the CLI (ADR 0156,
  [#1474](https://github.com/scttfrdmn/burroughs/issues/1474)). `v0.18.0`'s witness is C6
  ([#1479](https://github.com/scttfrdmn/burroughs/issues/1479)): threads012, a fork-built Go program with real
  threads, is stopped and resumed through the handle while `_start` is inside its first write, the threads it started
  are named, and it completes with stock Go's output.
- **Stack switching on that path** (since `v0.20.0`, ADR 0166). A `wasip1` guest whose host names
  `FeatureStackSwitching` (through `WASIP1Config.Run`, `Start` or `IsCommand`, or `burroughs run
  --features=stack-switching`) is decoded with stack switching, GC and exception handling on. `v0.20.0`'s witness is
  C8 ([#1579](https://github.com/scttfrdmn/burroughs/issues/1579)): a Go program built by the Phase 4 fork, run
  through `WASIP1Config.Run` with the capability, parks its goroutines through `switch` across agents at
  `GOMAXPROCS=4` and prints stock Go's stdout byte for byte. Its limits are
  [listed separately](#behind-gatestack-switching-off-by-default).
- **Components**: loading, typed calls with `u32` / `string` / `list` / `record` values, the async component ABI,
  cancellation through `context`, `Close`, `wasi:cli/run` worlds, and since `v0.16.0` `wasi:http/handler` worlds,
  served by `Component.Handler()` and `burroughs serve`. Since `v0.17.0` a component is decoded and validated once
  and every instance it makes is walked from that loaded form (ADR 0141), and a served instance can hold up to
  `ComponentConfig.MaxInstanceTasks` requests at once (`--max-instance-tasks`), whose default is one (ADR 0148).
  Since `v0.21.0` a component is given an environment by `ComponentConfig.Env` (`--env`; ADR 0170), and a call from
  one component to another crosses its values as the Canonical ABI does: words normalized, pointers aligned, `f32`,
  `f64`, `char` and `flags` results carried, and a string encoding other than utf8 declined by name (#1638, #1643,
  #1644, #1676). **Since `v0.22.0` a component is validated at load** (ADR 0177): one that breaks the component
  model's validation rules (names, indices, kinds and core module types, instantiation arguments, resources, external
  visibility and canon options) or its binary grammar is refused as `ErrInvalid` at every door, and `burroughs run`
  exits 3. A call from one component to another past a side's flat limit crosses behind a pointer on that side. A
  public call whose components can make no further progress still waits, as `wasmtime run` does (ADR 0128): the
  "deadlock detected" trap of ADR 0178 answers only a call marked exclusive, which `Component.Call`,
  `ComponentConfig.Run` and `burroughs run` are not. **Since `v0.23.0`** a guest defines its own resources
  (`resource.new`, `resource.rep`, and a destructor that runs as a sync call into the defining instance, ADR 0188); a
  nested component type and an instance type's core types and aliases are read and judged; `thread.yield` runs; a
  sync `stream.read` or `stream.write` waits for its own event (ADR 0189); and a stream or future end of a number
  element moves across a call from one component to another (ADR 0187). A cross-component callee that declines or
  fails with an engine error locks the instance as a trap does (ADR 0186), and the caller's call ends with
  `ErrInstanceLocked` wrapping that failure. **Since `v0.24.0`** a sync `canon lower` of another component's async
  lift runs, and so does a sync cross-component call into an async-typed function that blocks before returning: the
  callee starts off the caller's goroutine, as an async lower starts it, and the caller waits for its resolution, as
  ADR 0126's blocking sync lower waits (ADR 0192). A host call of an export lifted with the sync ABI whose result is a
  stream or future runs: its end is lifted with the reference's traps, and a trap there is the call's own and locks
  the store. An end that lifts cleanly is dropped, and the call is declined by name (ADR 0193). A
  store's lock exists before its walk runs guest code, so a trap in a start function locks the store, as a trap in
  any later call does. The load fails either way, as it did (ADR 0192's point 8). **Since `v0.25.0`** a component
  instantiates a core module or a component it imports or aliases, as it does one it defines; a top-level core module
  import is still refused by name, since the outermost host supplies no core module. A string crosses to another
  component in utf16 and latin1+utf16 as well as utf8, as the reference model's `load_string_from_range` and
  `store_string` do, where it was declined by name; a lower of a host import is still declined when it is not utf8. A
  sibling's canon lift of `resource.new`, `resource.drop` or `resource.rep` is called as any lift is. An own or borrow
  parameter crosses an async cross-component call, moved on the callee's entry, with the caller's lend ending where
  the resolution is delivered, as the pin places it (ADR 0198); wasmtime 49.0.3 ends the lend at the resolution. A
  caller's `thread.yield` gives its callee's waiting segment a turn (grave
  [#1872](https://github.com/scttfrdmn/burroughs/issues/1872)). A canon over a 64-bit memory is declined by name,
  where it was refused as invalid (grave [#1887](https://github.com/scttfrdmn/burroughs/issues/1887)).
- **The upstream component suites, read** (since `v0.21.0`). WebAssembly/component-model's `test/` at `fcdecfa3` runs
  on one lane (ADRs 0172 and 0175), and wasi-testsuite's `wasm32-wasip3` tests at de056c60 run against the
  `burroughs` CLI on another (ADR 0169). Every non-pass has a row in its lane's map, naming a filed issue or the
  ruling that keeps it refused. At `v0.26.0`, as at `v0.25.0`, the component-model lane reads 1508 pass, 2 fail, 132
  unsupported and 238 blocked, and 1 fail in the files upstream's `nyi.txt` excludes, which *"land ahead of the
  implementation and fail for a while"* (`values/post-return:309`). The two fails are
  `async/async-calls-sync.wast:250` and `:251`, mapped
  `flaky`: their guest asserts an order of work across two instances that wasmtime's first-in-first-out scheduler
  always makes, and the reference's `Store.tick`, which picks at random, allows the other
  ([#1831](https://github.com/scttfrdmn/burroughs/issues/1831)). The WASI 0.3 lane reads 53 pass and 2 mapped
  failures, both upstream's: wasmtime fails them too. At `v0.24.0` the component-model lane read 1437 pass, 2 fail,
  156 unsupported and 285 blocked, at `v0.23.0` 1404 pass, 0 fail, 191 unsupported and 285 blocked, at `v0.22.0` 1112 pass, 384 unsupported and 384 blocked, and at `v0.21.0` 795 pass
  and 273 fail, with the WASI 0.3 lane at 47 pass and 8 mapped; what repaired the difference is
  [under No longer limits](#no-longer-limits). The declines are
  [limits below](#limits-on-default-on-paths-from-v0260s-release-notes).
- **Component-model threads** (`gate:cm-threads`, phase 1) start through the component paths. They are cooperative
  and run one at a time per instance.
- **WASI 0.3 for a component** (since `v0.14.0`): `wasi:cli`, `wasi:clocks`, `wasi:random`, `wait-for` and
  `wait-until`, `wasi:sockets` TCP and name lookup, and since `v0.16.0` `wasi:filesystem` beneath granted
  directories, `wasi:http` outgoing and incoming, and UDP. Each grant denies by default. A Go program built by the
  Phase 4 fork for `GOOS=wasip3` runs on it. `v0.14.0`'s witness is C2
  ([#1242](https://github.com/scttfrdmn/burroughs/issues/1242)), a fork-built `net/http` server under
  `burroughs run --inherit-network` whose every response is byte-identical to what the same source built by stock Go
  serves, and to what wasmtime 49.0.3 serves. `v0.16.0`'s witness is C4
  ([#1380](https://github.com/scttfrdmn/burroughs/issues/1380)), a fork-built Go `net/http` service under `burroughs
  serve --dir` that reads its configuration from the preopened directory on every request and proxies through
  `http.DefaultTransport`. Its client's stdout matches stock Go's reading byte for byte, 9 of 9 `burroughs serve`
  runs in the tree and the same under `-race`, and at the fork step 10 of 10 under Burroughs and 10 of 10 under
  wasmtime 49.0.3 `serve`. `v0.17.0`'s witness is C5 ([#1430](https://github.com/scttfrdmn/burroughs/issues/1430)),
  `p3hold`, a fork-built Go `net/http` service under `burroughs serve --max-instance-tasks 8 --scratch STATE:/state`.
  It holds eight requests in one instance, by the guest's own count, streams a response its client reads in pieces,
  sends and reads trailers, and sees a departed client end its request context. Its client's stdout is stock
  go1.26.9's byte for byte in 10 of 10 runs, except on five lines, which are wasmtime 49.0.3's: `/trailers-out`
  without `TE`, `/continue`'s `[100]` and `/remote`'s three. At the default ceiling it reads one task per instance,
  10 of 10. The fork's serving rows behind it are F14 (streamed bodies, trailers both ways, the transmission future
  and cancel) and F15 (N tasks on one instance), and the fork is not published. By default a component executes
  guest code on one agent at a time, and a served instance holds one request at a time. Details are under
  [WASI coverage](#wasi-coverage).
- **WASI 0.3 across more than one thread, behind `gate:cm-shared-memory`, off by default** (since `v0.15.0`,
  `BURROUGHS_CM_SHARED_MEMORY=1`). A component's canonical memory may be shared (ADR 0129), its agents execute guest
  code at once, each a thread of its spawner's task (ADR 0130), and it starts them itself through the spawn door
  `burroughs:threads/spawn@0.1.0` (ADR 0131). `v0.15.0`'s witness is C3
  ([#1345](https://github.com/scttfrdmn/burroughs/issues/1345)): a Go program at GOMAXPROCS 4, built by the Phase 4
  fork, runs inside a component under `burroughs run --inherit-network`, and its output and its `net/http` server's
  answers to a client outside the instance match stock Go's native reading byte for byte, 10 of 10. Its 4-way
  rendezvous of spinning goroutines closed 4 of 4 in every run, which only four agents executing at once can reach.
  Such a component is **Burroughs-only**: the Canonical ABI requires an unshared canonical memory, so no other engine
  or validator accepts it. Its limits are [listed separately](#behind-gatecm-shared-memory-off-by-default).
- **A compiler tier, behind `gate:compiler`, off by default** (since `v0.25.0`, ADRs 0202 and 0203). The gate is the
  build tag `burroughs_compiler`, so a default build does not contain the tier. **Since `v0.26.0`** it compiles the
  whole of a single-agent Go program, on arm64 Linux and macOS and on amd64 Linux, where `v0.25.0`'s first slice
  compiled only numeric code with no memory on arm64. That covers memory with its data segments, `memory.copy` and
  `memory.fill`, imports and host calls through the interpreter's call path, tables with `call_indirect` and element
  segments, and private mutable globals (ADRs 0204 and 0205). amd64 needs SSE4.1 and POPCNT, read in Go assembly. A
  module outside that set, or one with a shared memory or importing `spawn`, is declined whole to the interpreter.
  Set P's twelve Go programs run on it, each compiled whole on both ISAs, with their oracles' output (T6,
  [#1901](https://github.com/scttfrdmn/burroughs/issues/1901), and A1,
  [#1903](https://github.com/scttfrdmn/burroughs/issues/1903)). The poll no longer costs a loop its registers (ADR
  0206). Its lane, `make test-compiler`, runs the tree under the tag: 865 of the core board's modules compile on
  darwin/arm64 and 1424 are declined, linux/amd64 compiles 865 too, and on all 56864 of the board's invocations no
  answer differs from the interpreter's. Y's first reading, on janus's `measured` queue, has the tier's time at 1.340×
  wazero's compiler's on Set P by geomean, and the tier 56× faster than the interpreter
  ([#1904](https://github.com/scttfrdmn/burroughs/issues/1904)). Its limits are
  [listed separately](#behind-gatecompiler-off-by-default).

## Limits on default-on paths (from v0.26.0's release notes)

Forty-six issues, every one read open on 2026-12-30 (UTC), and limits that have no issue of their own and are recorded by
an ADR (0128, 0136, 0137, 0138, 0140, 0149, 0154, 0155 and 0158) or by the release notes alone. The release notes'
Known limits for default-on paths cite all forty-six. `v0.26.0` takes nothing off `v0.25.0`'s list, and adds one CI
read not reproduced locally, the WASI 0.3 lane's closed-port collision (#1921), a harness defect. The rest is
`v0.25.0`'s list, with the declines' counts unchanged.

- **The component-model lane's declines, mapped,** each to the filed defect whose repair would answer it:
  - an inline export of a type, a component or a core module, 3
    ([#1669](https://github.com/scttfrdmn/burroughs/issues/1669));
  - a cross-component lower's stream or future result, 4
    ([#1746](https://github.com/scttfrdmn/burroughs/issues/1746)). Three of the rows moved here in `v0.24.0`, once a
    sync lower of an async lift ran far enough to reach its result (ADR 0192);
  - a stream or future of a non-number element crossing an instance, 2
    ([#1747](https://github.com/scttfrdmn/burroughs/issues/1747));
  - a promote of a callback task's implicit Thread at its YIELD arm, where that Thread is ready, 1
    ([#1759](https://github.com/scttfrdmn/burroughs/issues/1759));
  - a switch from a callback that `subtask.cancel` resumed, 1 ([#1745](https://github.com/scttfrdmn/burroughs/issues/1745));
  - `backpressure.inc`, 1 ([#1665](https://github.com/scttfrdmn/burroughs/issues/1665));
  - a component the suite asserts malformed or invalid, declined by name rather than rejected, 1
    ([#1670](https://github.com/scttfrdmn/burroughs/issues/1670)).

  That is 13 rows to 7 filed defects. The lane's other 109 declines are refused by rulings, which are not defects:
  CM 0.3.1's features (#1370's ruling 2), `version-suffix` (ADR 0171), fixed-length lists (ADR 0102), the stackful
  async lift (ADR 0086), the cancellable thread built-ins (ADR 0100), and exception handling, whose gate is off (ADR
  0008).
- **A canon over a 64-bit memory is declined by name** (new in `v0.25.0`): the runtime carries only 32-bit pointers
  into a canonical memory. Only `values/transcode-memory64.wast`, in `nyi.txt`'s files, reaches it
  ([#1888](https://github.com/scttfrdmn/burroughs/issues/1888)). Until grave
  [#1887](https://github.com/scttfrdmn/burroughs/issues/1887)'s repair it was refused as invalid
  ([below](#no-longer-limits)).
- **The lane's order rows** (new in `v0.24.0`): `async/async-calls-sync.wast:250` and `:251` read, in some runs, an
  order of work across two instances that the reference model allows and wasmtime never makes, and are mapped `flaky`
  ([#1831](https://github.com/scttfrdmn/burroughs/issues/1831)). Their guest asserts the order wasmtime's
  first-in-first-out scheduler always makes; the reference's `Store.tick` picks at random. The rows run since
  `v0.24.0`'s sync lower of an async lift, and the lane's pass floor is set with both failing.
- **Off the lane's rows, refused by name:**
  - **in `gate:async`, a first segment's switch to another task's implicit Thread**
    ([#1743](https://github.com/scttfrdmn/burroughs/issues/1743)). That Thread ends the chain by returning from its
    lift, and it traps under #1743's reason, where wasmtime 49.0.3 reads 500;
  - **a guest handle in an async call's result, in a spilled parameter list, or as a parameter of an async-typed sync
    lift, and a guest own handed to the embedder** (new in `v0.25.0`), which is what the build of #1763 left refused
    ([#1869](https://github.com/scttfrdmn/burroughs/issues/1869)).
- **Two properties with no witness yet:**
  - a fenced Thread's reader, keyed by its caller's chain, admits the caller's own writer mid-segment through the
    re-entry rule. No row is known to reach it ([#1768](https://github.com/scttfrdmn/burroughs/issues/1768));
  - an entry that waits, between its take and its admission, is #1787's analog: there #1759's refusal could read a
    YIELD arm's re-entry as held by no one ([#1791](https://github.com/scttfrdmn/burroughs/issues/1791)). #1787's
    repair answers this analog by the same rule, by #1791's comment of 2026-12-19, and the issue stays open for its
    witness, since no test reaches the wait branch's span with a promote in it. It is not a known live defect.
- **CI reads not reproduced locally.** The first two were each read once under `-race`, in the default-on `async`
  gate, and the instruments now print every goroutine at both failures, so the next sighting carries its stacks:
  - a call of `async/cancel-targeted-resume:97`'s `run` did not answer within the lane's 2 s bound, on
    `ubuntu-24.04`. It passed in about 4000 janus lane runs and 980 local ones
    ([#1795](https://github.com/scttfrdmn/burroughs/issues/1795));
  - `TestCloseEndsAnEntryWaitingForTheExclusiveHold`, a witness of an entry waiting behind a suspended holder, read
    one of the two callees' calls returned before `Close`, on `ubuntu-24.04-arm`. It passed in 4000 local runs
    ([#1797](https://github.com/scttfrdmn/burroughs/issues/1797));
  - `TestSyncSubtaskCancelBoundIsNamedNotAHang` writes `subtaskCancelBound` while an earlier test's lift goroutine
    reads it, and `-race` fails it. The race is the test's, not the engine's
    ([#1866](https://github.com/scttfrdmn/burroughs/issues/1866), new in `v0.25.0`);
  - `TestEightHoldsParkInOneInstance` read nine instances in service for eight holds
    ([#1867](https://github.com/scttfrdmn/burroughs/issues/1867), new in `v0.25.0`);
  - the WASI 0.3 lane's closed address can be drawn by the case's own `burroughs serve`, so `send-errors`'s dead-port
    request reaches that server and the driver times out, once on CI's arm64 runner. It is a harness defect
    ([#1921](https://github.com/scttfrdmn/burroughs/issues/1921), new in `v0.26.0`).
- **WASI 0.3, off the lane's tests** (new on the list in `v0.22.0`):
  - a `tcp-socket` closed by a failed connect answers `invalid-state`, where wasmtime answers the connect's error
    ([#1682](https://github.com/scttfrdmn/burroughs/issues/1682));
  - on Windows, `ERROR_PATH_NOT_FOUND` answers `not-directory`, where wasmtime answers `no-entry`
    ([#1685](https://github.com/scttfrdmn/burroughs/issues/1685)).

  The WASI 0.3 lane's two mapped failures are upstream's: wasmtime fails them too.
- **The census's limits** (new in `v0.24.0`; the census is [above](#phase)):
  - **The threaded profile's requirements are read only with `gate:cm-shared-memory` on,** which ADR 0129 says may
    never flip. They say what a threaded `wasip3` port needs of a host, not that Burroughs offers it by default.
  - **§8 M-2's SHOULD is unmet:** the engine has no decommit hook, so a guest's RSS high-water mark is a ratchet. No Go
    program on wasm would call one: stock Go's `sysUnusedOS` is empty on wasm, and so is the fork's. The amendment's
    trigger names when one would: memory control's `memory.discard` reaching Phase 3, or a Go port's runtime calling a
    decommit.
  - **No `wasip3` Go program reaches SP-1.** A goroutine spinning with no call hangs a collection on every wasm Go
    port, stock `wasip1` and both `wasip3` profiles, since Go's wasm ports have no asynchronous preemption
    ([#1814](https://github.com/scttfrdmn/burroughs/issues/1814)). Stock Go built natively prints `ok` for the same
    program. SP-1 is an extension on both profiles, and this is its recorded reason.
  - **The census is Burroughs's reading.** Anything proposed to Go upstream is Scott's, and its trigger is the Go
    project's issue 77141.

- **Shutdown** (new in `v0.18.0`):
  - **One host wait `Close` cannot end is named** (contract §2 T-5.4, ADR 0158): a path that `Stat`s as a regular
    file or directory and is swapped for a FIFO before its open. `Close` then waits out its bound and returns
    `ErrCloseIncomplete`.
  - **A host call `Close` ended still runs:** the writer's `Write`, the reader's `Read`, or the FIFO's open runs until
    it returns, and what it returns reaches no one.
  - **A component call that `Close` ends at a parked wait reports `ErrTerminated` or a host trap, by a race**
    ([#1508](https://github.com/scttfrdmn/burroughs/issues/1508)). Whether a public caller ever sees the second as a
    `*Trap` is unread.
  - **ADR 0155's limits:** a stopper that touches memory through another agent's open host call, or a host function
    that stops its own world and then touches memory through its own, waits for a `Resume`. No site does either.
  - **ADR 0154's open question:** the two HTTP-timeout timers cancel a round trip whose own goroutine then stores its
    result off any agent, during a stop.
- **Cost:** a `call_indirect` allocates once per call, a trap description formatted whether or not the call traps
  ([#1535](https://github.com/scttfrdmn/burroughs/issues/1535), new on the list in `v0.19.0`). A preview-1 write to a
  pipe from a spawned thread costs ×4.4, since `v0.18.0` runs a write that can block
  on a goroutine of its own so that `Close` can end it ([#1503](https://github.com/scttfrdmn/burroughs/issues/1503)).
  A served Go guest's p99 is its own GC cycle at interpreter speed, which splits across two requests about once in 55
  per instance. The levers are [#1505](https://github.com/scttfrdmn/burroughs/issues/1505).
- **Serve:**
  - **Body accounting:** a response body the guest ends before its declared `Content-Length` reads as whole, and a
    declared length never reached, such as a HEAD response's, is unread on wasmtime
    ([#1438](https://github.com/scttfrdmn/burroughs/issues/1438)).
  - **A response whose body is a stream the host produces**, such as a `client.send` response's body handed straight
    back, is answered with the 500 page ([#1386](https://github.com/scttfrdmn/burroughs/issues/1386)), since a
    host-to-host copy is not built ([#1273](https://github.com/scttfrdmn/burroughs/issues/1273)).
  - **ADR 0149's drain:** a client that withholds the rest of a declared body until it has read the response's end
    waits on the drain; past `net/http`'s bound the close still resets, as `net/http`'s does; `ReadTimeout` no longer
    bounds a drain after a cut Read; and `Close` ends no drain already begun.
  - **ADR 0137's postscript:** once every declared byte is written, a guest that keeps its stream open is waited on
    after its client has gone. For a body its client cuts, Burroughs resolves the transmission future
    `connection-terminated`, and for trailers resolved as an error, their own code, where wasmtime 49.0.3 resolves
    `ok` for both.
- **Components:** a nested component's core modules decode with the default feature set, not the configuration's
  `Features` ([#1440](https://github.com/scttfrdmn/burroughs/issues/1440)).
- **Tail calls into a canon lower:** a `return_call` to a canon-lowered import would dereference nil, since the
  tail-call arm for a host import calls a function a canon adapter does not have. Tail calls are on by default, and no
  fixture reaches it ([#1446](https://github.com/scttfrdmn/burroughs/issues/1446)).
- **WASI 0.3 gaps:**
  - **Host-to-host copy:** a host-produced stream handed to `write-via-stream` is refused at call (#1273), serve's
    limit above.
  - **Async host import results:** the result type isn't checked against the host's declaration
    ([#1279](https://github.com/scttfrdmn/burroughs/issues/1279)).
  - **Zero-length reads:** a zero-length read of a host-produced stream diverges from wasmtime
    ([#1302](https://github.com/scttfrdmn/burroughs/issues/1302)).
- **Futures and streams**, carried from `v0.16.0` ([#1389](https://github.com/scttfrdmn/burroughs/issues/1389),
  items 2–4). Item 1, the sync `stream.write` bound as the async form, was repaired in `v0.23.0` (ADR 0189).
  - a stream handle passed to a host import stays in the guest's table, where the pin's lift removes it;
  - `future.write`'s `def:GuestBuffer` alignment and range traps aren't modelled;
  - `waitable.join`'s sync-waiter check does not cover a waiting sync `subtask.cancel`.
- **Canonopt validation:** since `v0.22.0` a lift's and a lower's options and core types are judged at load, but only
  where the reader resolves the types (ADR 0177's rule 6). These are not judged
  ([#1321](https://github.com/scttfrdmn/burroughs/issues/1321)): a lower of an aliased function; a type reached
  through an alias or an import bound `eq`; an async lift's core signature; and a lift whose core function or memory
  is not an export of a module this component defines. The "realloc is required" rule is judged for a lift and a
  lower only, so a string-carrying `stream.read` that declares none fails at the first name it lowers, and
  `future.read`'s realloc is dropped at decode ([#1393](https://github.com/scttfrdmn/burroughs/issues/1393)).
- **Error classes:** a `flags` type with no labels or more than 32, and a cross-component handle refusal, reach an
  embedder unclassified through some doors, so `burroughs run` exits 1 for the first
  ([#1331](https://github.com/scttfrdmn/burroughs/issues/1331)). `ErrUnsupportedForm`'s doc says it is unreachable
  from outside, and `burroughs run` reaches it ([#1346](https://github.com/scttfrdmn/burroughs/issues/1346)).
- **Stdin:** a stdin producer blocked in `Read` at `Close` consumes one more chunk of the reader. A cancellable
  reader is a public-API question ([#1274](https://github.com/scttfrdmn/burroughs/issues/1274)).
- **Sockets:** IPv6 and wildcard listeners, the listen backlog, and the remaining accept errors are unmeasured
  ([#1285](https://github.com/scttfrdmn/burroughs/issues/1285)). Name lookup does no IDNA or percent-decoding
  ([#1287](https://github.com/scttfrdmn/burroughs/issues/1287)). UDP's named limits are ADR 0140's: a send blocks its
  agent when the kernel cannot take the datagram at once, wasmtime's Linux and Windows readings are unmeasured, and
  `disconnect` is `not-supported` on the BSDs other than darwin.
- **`wasi:http`:** the client diverges from wasmtime 49.0.3 in a `DNS-error`'s `rcode`, which is none where
  wasmtime's is a string, in response header order, which is sorted since Go's `Header` is a map, and in a value
  carried through a transmission future, whose strings are made none. Several of its error rows are unmeasured
  ([#1395](https://github.com/scttfrdmn/burroughs/issues/1395)). Denying `send` at the call rather than refusing the
  link is Scott's ruling on [#1375](https://github.com/scttfrdmn/burroughs/issues/1375), not a limit. When the host
  calls an async export, `task.cancel` resolves the caller at the task's exit, where the pin resolves at the call,
  and only a top-level own argument crosses (ADR 0136).
- **`wasi:filesystem`:** an append is not atomic against another process's (ADR 0138), and `wasi:filesystem@0.2`'s
  `get-directories` still answers an empty list.
- **Cross-component calls:** since `v0.23.0` a top-level stream or future end of a number element moves (ADR 0187),
  and a guest type's own and borrow cross a sync call (ADR 0188). The rest is still refused by name rather than
  moved: a host resource's borrow, a handle nested in an aggregate, the async arms' handles past a parameter end, and
  `error-context` ([#1317](https://github.com/scttfrdmn/burroughs/issues/1317)). A sync cross-component caller waiting for its
  callee's run slot counts as executing, so a Stop of the caller would wait on it
  ([#1406](https://github.com/scttfrdmn/burroughs/issues/1406)).
- **Close:** a stackless park has no Close arm, so a delivery that Close's stop drops would leave its waiter parked
  until the 30 s park bound. No result store is such a delivery today
  ([#1405](https://github.com/scttfrdmn/burroughs/issues/1405)).
- **ADR 0128's limit:** after a guest wait ends, an embedder program that later deadlocks outside any guest wait
  may hang where it would have died with Go's fatal, because the wait's stopped timer stays in a P's heap for a
  while. It has no issue of its own; ADR 0128 records it.
- **Carried from earlier releases, still open:**
  - **A Phase 4 fork guest whose goroutine spins without allocating is never preempted**
    ([#1064](https://github.com/scttfrdmn/burroughs/issues/1064), unscheduled). Its stop-the-world never completes.
    Stock Go completes the same program. The work is fork-side preemption. Contract §3 SP-1 says the guest should not
    need to instrument itself.
  - **A Go runtime fatal on CI's arm64 runner** in `internal/spec`
    ([#1089](https://github.com/scttfrdmn/burroughs/issues/1089)), specific to that runner's CPU so far as anything
    has measured. `v0.13.0`'s notes give the measured picture: it shows only on GitHub's `ubuntu-24.04-arm` runners
    (Azure Cobalt 100), in about 1 in 1,315 whole-package runs, and was not seen on AWS Graviton3, 4 or 5, on two
    DGX Sparks, or on x86-64. What a CI run sees is an occasional arm64 red that passes on re-run.

### Behind `gate:stack-switching`, off by default

These are not on a default-on path. The gate was `v0.19.0`'s subject, and since `v0.20.0` a `wasip1` guest opts into
it by naming `FeatureStackSwitching` (ADR 0166). Without the capability, a module that uses the proposal is refused
as `ErrGated`, naming stack switching (observed at `v0.26.0`, as at `v0.25.0`: `burroughs run` exits 6 on a core
module declaring a `cont` type, and on a `wasip1` command declaring one, which exits 0 under
`--features=stack-switching`).

- **The component path refuses the capability by name**, as `ErrUnsupported` (exit 5), until ADR 0164 (f)'s question
  is answered: whether an async lower's later realloc can run on a continuation's fiber
  ([#1592](https://github.com/scttfrdmn/burroughs/issues/1592), new in `v0.20.0`).
- **GC and exception handling are reachable only as the capability's side effect.** GC is one gate, so such a guest
  gets all of GC's region, and #1138's stop latency (below, behind the GC gate) applies to it. New in `v0.20.0`.
- **The proposal's own suite is the only Wasm-level oracle.** wasmtime 51 refuses the proposal on darwin/arm64
  (*"not supported on this compiler configuration"*), and janus has no wasmtime. C8's oracle is stock Go's output.
- **The walk (contract §7 S-3) is internal**, and has no public surface. Its consumer trigger is Go's wasm backend no
  longer clobbering locals at calls, so that Go's GC needs the walk:
  - it assumes one world reaches its continuations ([#1559](https://github.com/scttfrdmn/burroughs/issues/1559));
  - a running agent's innermost frame is presented at its last call's or entry's pc, not at the poll it parked at
    ([#1563](https://github.com/scttfrdmn/burroughs/issues/1563));
  - a fresh continuation's bound values are not presented (ADR 0165 (h)).
- **A parked continuation keeps every label array its frames grew through**, so it is 6.53 KiB at depth 1, above
  S5's forecast band ([#1583](https://github.com/scttfrdmn/burroughs/issues/1583), new in `v0.20.0`).
- **A call under the fork's `burroughsswitch` arm costs 5.9 to 7.6% more per frame** than under its unwind arm, on
  identical guest code. Its two candidate causes, the continuation's stack and the module's GC declarations, are not
  separated ([#1589](https://github.com/scttfrdmn/burroughs/issues/1589), new in `v0.20.0`).
- **S-2's departure:** a fresh continuation's first run allocates about 4.1 KB, and its collector cost grows with the
  live stack's depth. `switchbench`'s NewToCompletion row read +16.27% from depth 1 to 1000 on its registered run, on
  janus (ADR 0164).
- **The walk's registry costs a weak handle per suspended continuation:** +2 allocs/op on SuspendResume and +4 on
  Switch, at depth 1.

### Behind `MaxInstanceTasks` above one, off by default

These are not on a default-on path: the ceiling's default is one, at which every rule of the pool is ADR 0137's.

- **F15's guest-side neuters are not read on Burroughs**, ADR 0148's row 7, deferred by Scott's ruling because the
  neuter builds were never made ([#1453](https://github.com/scttfrdmn/burroughs/issues/1453)).
- **The guest's support is asserted, not checked** (ADR 0148), and serve has no public place for a park, so C5 asserts
  that eight requests share an instance and not that they share it promptly. Tasks of one instance never run in
  parallel.

### Behind `gate:cm-shared-memory`, off by default

These are not on a default-on path. The first is new in `v0.25.0`, the second in `v0.24.0`, and the rest are carried
from `v0.16.0`; all of those but the last were `v0.15.0`'s, whose subject the gate was. **Its Windows limit is gone in
`v0.18.0`:** a linear memory reserves address space there, so the 128-page cap on a shared memory no longer binds on
the default build (ADR 0153; [#1165](https://github.com/scttfrdmn/burroughs/issues/1165) and its repair
[#674](https://github.com/scttfrdmn/burroughs/issues/674) are closed).

- **SP-3's threaded witness hangs on CI in some runs** ([#1871](https://github.com/scttfrdmn/burroughs/issues/1871)).
  The defect is diagnosed in the fork's netpoller, which arms its break lazily, so a wake that lands before the break
  exists is dropped. The repair is the fork's, and the engine is unchanged. Since `v0.25.0` the witness prints the
  guest's stdout and its last async built-in calls when it hangs.
- **A `Close` that ends a parked spawned agent through the component's kill is recorded as a thread fault** in some
  runs, where it was ended by shutdown ([#1825](https://github.com/scttfrdmn/burroughs/issues/1825)). No public
  reader of a component's thread faults exists.
- **A loop with no call holds off a stop-the-world** in a multi-threaded `wasip3` guest until it ends, as in a
  `wasip1` one. Go's wasm `blockGeneric`, hashing one large write, is such a loop, and C3 hashes in 4 KiB writes for
  that reason ([#1064](https://github.com/scttfrdmn/burroughs/issues/1064)).
- **Refused by name, not built** (ADR 0130): a spawned agent's late result store that would need `cabi_realloc` off
  its own goroutine, and a spawned agent's `thread.new-indirect`, `thread.resume-later`, `thread.suspend` and
  switching calls.
- **The spawn door must be imported by the core module that exports `mstart`.** Another shape is refused at link
  (ADR 0131).
- **ADR 0132's named limit:** an agent's exit or trap tears down its own core instance's agents. A run lifted from
  another core instance and parked inside this one's code is not reached. No committed guest has that shape.
- **A host goroutine's list-carrying result store is refused** in an instance whose agents run free: a UDP receive's
  datagram and a name lookup's address list go through the off-agent store, which refuses a realloc. Since `v0.17.0`
  the receive's refusal is measured, and pinned as the limit by `TestAUDPReceiveInAFreeInstanceIsRefusedAtItsStore`;
  its repair is not designed. A resolution there can also still land before the lower's status check
  ([#1417](https://github.com/scttfrdmn/burroughs/issues/1417), new in `v0.16.0`).

**Behind the GC gate, also off by default:** `array.new*`'s backing allocation is not polled, so a stop can take
more than 1 ms on a GC array of roughly 64 Ki elements or more (ADR 0104,
[#1138](https://github.com/scttfrdmn/burroughs/issues/1138), open). It matters only with GC, which is gated off by
default. Since `v0.20.0` a `wasip1` guest that names `FeatureStackSwitching` gets GC with it, and so this limit.
Since `v0.18.0` the release notes list it, as a named limit by Scott's ruling of 2026-12-03 that SP-1 reading (a) is
complete.

### Behind `gate:compiler`, off by default

None is on a default-on path: the gate is the `burroughs_compiler` build tag, and a default build does not contain
the tier (ADR 0203). The list is `v0.26.0`'s. Of `v0.25.0`'s three items, the first slice's subset and its poll's
cost are answered [under No longer limits](#no-longer-limits), and the census's witnesses are in the last item below.

- **It compiles a single-agent module only, on arm64 Linux and macOS and on amd64 Linux.** A module with a shared
  memory, or one that imports `spawn`, is declined whole to the interpreter, by Scott's answer *"Defer threads"*. So
  are multiple memories, a 64-bit memory or table, a tag, an imported or exported mutable global, an imported or
  exported table, a table of anything but `funcref` or past the frontend's table and type caps, a `return_call` to an
  import, a body with more than 65536 locals, and any type, value type or instruction outside the slices' set. On
  every other platform, a module inside the subset is declined as `isa`. Under the tag on darwin/arm64, 865 of the
  core board's modules compile and 1424 are declined, the largest reasons being an instruction outside the set (369),
  a module with no function (304) and a 64-bit table (283).
- **The tier's startup includes compiling the module:** `empty`, M1's startup control, runs 4.61× slower on the tier
  than on the interpreter, in Y's first reading ([#1904](https://github.com/scttfrdmn/burroughs/issues/1904)).
- **On amd64, every arithmetic float result pays a NaN select,** ten instructions with one branch (ADR 0205,
  Amendment 1, item 1). It is a candidate cause, not measured, for the three Set P programs over 1.50 in Y's first
  reading: nbody (1.798), mandelbrot (1.741) and spectralnorm (1.636).
- **Two agents invoking one unshared compiled instance** read and write its private mutable globals with plain loads
  and stores, which are not synchronised in the Go memory model's sense
  ([#1925](https://github.com/scttfrdmn/burroughs/issues/1925), new in `v0.26.0`). §4 on the tier is the next plan's.
- **The poll's own cost on a tight loop is recorded, not repaired:** +50% on arm64 and +117% on amd64 against no poll,
  on loopbench's Tight, unmeasured (ADR 0206, Amendment 1, item 7). It is the poll's few instructions per trip, and
  `PollInterval` stays 1<<20.
- **On amd64, a select on a compare lowers the compare twice,** a defect copied from wazero v1.12.0 and tracked
  upstream in wazero's open pull request 2529 ([#1928](https://github.com/scttfrdmn/burroughs/issues/1928), new in
  `v0.26.0`). Answers are unaffected.
- **X is not read:** Set R is not measured on the tier, and which of the census's witnesses it compiles is not
  counted. Y's first reading is reported, not judged: judging belongs to the flip.

### No longer limits

**As of `v0.26.0`:**

- **The compiler tier compiles Go programs**, on the v0.26.0 plan
  ([#1893](https://github.com/scttfrdmn/burroughs/issues/1893)). `v0.25.0`'s first slice compiled only a module with
  no memory, imports, tables, mutable globals, or data or element segments, on arm64 alone, so none of Set P's
  programs compiled. Under the tag, a single-agent Go program now compiles whole on arm64 Linux and macOS and on amd64
  Linux (ADRs 0204 and 0205), Set P runs on it (T6, [#1901](https://github.com/scttfrdmn/burroughs/issues/1901), and
  A1, [#1903](https://github.com/scttfrdmn/burroughs/issues/1903)), and Y is read
  ([#1904](https://github.com/scttfrdmn/burroughs/issues/1904)). The gate stays off.
- **The tier's poll no longer costs a loop its registers** (ADR 0206,
  [#1885](https://github.com/scttfrdmn/burroughs/issues/1885), closed; on `v0.25.0`'s list behind `gate:compiler`). A
  poll that fires calls a trampoline that saves every register the allocator can assign, through an instruction the
  allocator does not treat as a call. loopbench's Wide loop reads no difference from no poll on either ISA, where it
  read +77% on arm64. These readings are unmeasured: local on arm64, and in janus's `build` group on amd64.
- **A served response's transmission future no longer races the end of the call that sent it** (grave
  [#1920](https://github.com/scttfrdmn/burroughs/issues/1920), closed, never on a release's list). Its delivery read
  the sending call's named result after that call returned, so when the body's setup had failed, a response sent
  whole could resolve its future `connection-terminated` instead of `ok`. It now reads its own copies. This is the one change a default build makes:
  `burroughs serve` and `Component.Handler()` resolve a whole response's future `ok` however late its delivery runs.
- **Five harness defects, never on a release's list,** each closed: §2 T-2's witness failed a run in which the host
  agent never waited ([#1908](https://github.com/scttfrdmn/burroughs/issues/1908)); §4 B-MM-1's host-call-return
  witness failed a round whose publisher ran late ([#1912](https://github.com/scttfrdmn/burroughs/issues/1912)); the
  tier's yield witness failed when a loaded runner slowed the collection
  ([#1914](https://github.com/scttfrdmn/burroughs/issues/1914)); citecheck's ported-file control read a fixture
  commit's SHA as its probe ([#1918](https://github.com/scttfrdmn/burroughs/issues/1918)); and the global tear controls
  ran their agents on the tier in a tagged build, where no trial overlapped
  ([#1923](https://github.com/scttfrdmn/burroughs/issues/1923)).

**At `v0.25.0`:**

- **The three largest declines of the component-model lane are built**, on the v0.25.0 plan
  ([#1845](https://github.com/scttfrdmn/burroughs/issues/1845)), and the lane's declined rows fall from 37 to 13. Each
  issue is closed:
  - a component instantiates a core module or a component it imports or aliases, as it does one it defines
    ([#1668](https://github.com/scttfrdmn/burroughs/issues/1668), 10 rows at `v0.24.0`). A top-level core module
    import is still refused by name, since the outermost host supplies no core module;
  - a string crosses from one component to another in utf16 and latin1+utf16, as well as utf8
    ([#1663](https://github.com/scttfrdmn/burroughs/issues/1663), 8 rows). A lower of a host import is still declined
    when it is not utf8;
  - a guest type's handle crosses an async call's arms ([#1763](https://github.com/scttfrdmn/burroughs/issues/1763),
    6 rows): an own or borrow parameter moves on the callee's entry, and the caller's lend ends where the resolution
    is delivered (ADR 0198). A sibling's canon lift of `resource.new`, `resource.drop` or `resource.rep` is called as
    any lift is, and an embedder's call of a sync export whose result is an own traps where the model's `lift_own`
    would, before refusing the own by name. What it left refused is #1869, on the list above.
- **A preview-1 read checks every guest buffer before it reads** (ADR 0197, grave
  [#1498](https://github.com/scttfrdmn/burroughs/issues/1498), closed; on `v0.24.0`'s list). `fd_read`, `fd_pread`
  and `random_get` each sized a host buffer by the guest's length before checking the buffer's range, so a one-page
  guest could make the host allocate 4 GiB in one call. Now every non-empty buffer and the count's word are checked
  first, and a buffer that does not fit is `EFAULT`, with nothing read.
- **Fixed in `v0.25.0`, and never on a release's list,** each closed:
  - a caller's `thread.yield` gives its callee's waiting segment a turn, where on one P the callee could never run
    (grave [#1872](https://github.com/scttfrdmn/burroughs/issues/1872));
  - a canon over a 64-bit memory is declined by name, where the suite's valid `values/transcode-memory64.wast:6` and
    `:121` were refused as invalid, and such a canon with no realloc instantiated with 32-bit pointers (grave
    [#1887](https://github.com/scttfrdmn/burroughs/issues/1887)). The release's fact pass found it behind `nyi.txt`'s
    exclusion, and it was repaired before the cut;
  - three harness defects: `xcheck` reported a running task as never queued when its waiter was ended
    ([#1874](https://github.com/scttfrdmn/burroughs/issues/1874)), the pad arm's moved count was inexact on janus
    ([#1880](https://github.com/scttfrdmn/burroughs/issues/1880)), and the C4 closed-port witness wanted exactly two
    attempts, where a third is right (part of [#1432](https://github.com/scttfrdmn/burroughs/issues/1432), which stays
    open).

**At `v0.24.0`:**

- **The three largest declines of the component-model lane are built**, on the v0.24.0 plan
  ([#1804](https://github.com/scttfrdmn/burroughs/issues/1804)), and the lane's declined rows fall from 71 to 37. Each
  issue is closed:
  - a sync `canon lower` of another component's async lift runs: the callee starts off the caller's goroutine, as an
    async lower starts it, and the caller waits for its resolution as ADR 0126's blocking sync lower waits, judged by
    its own sync tail (ADR 0192, [#1675](https://github.com/scttfrdmn/burroughs/issues/1675), 14 rows at `v0.23.0`);
  - a sync cross-component call into an async-typed function that blocks before returning runs, by the same wait (ADR
    0192, [#1776](https://github.com/scttfrdmn/burroughs/issues/1776), 10 rows). Three of these two declines' rows
    moved to #1746's decline above, once they ran far enough to reach their result, and two of #1675's are the order
    rows mapped `flaky` above (#1831);
  - a host call of an export lifted with the sync ABI whose result is a stream or future runs, where it was refused before the call: the end
    is lifted with the reference's traps, and an end that lifts cleanly is dropped and the call declined by name, since
    a host call has no table to hold it (ADR 0193, [#1673](https://github.com/scttfrdmn/burroughs/issues/1673)). All 13
    of its rows pass. An async (callback) lift with such a result is still refused before the call.
- **Four graves `v0.23.0` carries are repaired after its tag**, each closed: three found on main after the tag
  (#1786, #1787 and #1789), and #1783, filed before it and on `v0.23.0`'s Known limits:
  - a component's `Close` no longer waits for ever on a created Thread that ended holding no run slot
    ([#1783](https://github.com/scttfrdmn/burroughs/issues/1783), repaired in
    [#1796](https://github.com/scttfrdmn/burroughs/pull/1796)). CI read the hang once, and janus 3 times in about 4000
    lane runs under `-race`;
  - an embedder's sync call that fails with a trap locks the store before its run slot is released, so a Thread it made
    ready cannot lock it first ([#1786](https://github.com/scttfrdmn/burroughs/issues/1786), repaired in
    [#1788](https://github.com/scttfrdmn/burroughs/pull/1788)). Main's CI read it once, under `-race`:
    `async/during-sync-call-blocking-ops:239` to :247 failed where the lane declined them;
  - a promote to a callback task's Thread at its YIELD arm is declined by name in every run, not only when its read
    misses the task's own re-entry ([#1787](https://github.com/scttfrdmn/burroughs/issues/1787), repaired in
    [#1792](https://github.com/scttfrdmn/burroughs/pull/1792)). `async/during-sync-scheduling-candidates:237` had read
    `fail` in 1 of 200 local lane runs under `-race`, and 4 of 800 on janus;
  - a callee that exits before resolving releases its instance's exclusive hold before its caller resumes
    ([#1789](https://github.com/scttfrdmn/burroughs/issues/1789), repaired in
    [#1793](https://github.com/scttfrdmn/burroughs/pull/1793)). `async/exit-without-resolving:92` had read `fail` only
    with a 2 ms delay put into the engine, never in an unmodified run.
- **§10.6 is resolved** ([#15](https://github.com/scttfrdmn/burroughs/issues/15), closed), on Scott's stamp of
  2026-12-21: contract §10 carries the census as a table ([above](#phase)). `v0.23.0`'s list carried it as open.
- **Fixed in `v0.24.0`, and never on a release's list:** §8 M-1's threaded witness asserted which agent grew the
  memory, which is the guest allocator's choice, rather than the event the clause names; it now asserts an in-place
  grow made while a sibling agent could hold the image (grave
  [#1835](https://github.com/scttfrdmn/burroughs/issues/1835)). And `ciwatch.sh` read a Windows package that had timed
  out as green; it reads it as red ([#1827](https://github.com/scttfrdmn/burroughs/issues/1827)).

**At `v0.23.0`:**

- **The six divergences the async slices found off the lane's rows are shut**, on the v0.23.0 plan
  ([#1731](https://github.com/scttfrdmn/burroughs/issues/1731)), each with a witness that reads wasmtime 49.0.3's
  committed answer, and their issues are closed:
  - a value lowered into a caller traps where the caller's realloc returns a misaligned or out-of-bounds pointer, in
    the reference's order ([#1662](https://github.com/scttfrdmn/burroughs/issues/1662));
  - an async-typed sync lift holds its instance's exclusive hold until its implicit Thread exits, so a second call
    waits to enter (ADR 0184, [#1724](https://github.com/scttfrdmn/burroughs/issues/1724));
  - a switch in a callee's first segment runs the Thread it names under the caller's hold, where it was refused by
    name (ADR 0185, [#1723](https://github.com/scttfrdmn/burroughs/issues/1723)). A switch there to another task's
    implicit Thread is still refused by name, [on the list above](#limits-on-default-on-paths-from-v0260s-release-notes)
    ([#1743](https://github.com/scttfrdmn/burroughs/issues/1743));
  - a cross-component callee that declines or fails with an engine error locks the instance as a trap does, where it
    resolved its caller RETURNED with no value (ADR 0186, [#1717](https://github.com/scttfrdmn/burroughs/issues/1717)).
    `ErrInstanceLocked`'s text names a trap or a decline, and a lock whose cause is an unsupported form, whatever set
    it, wraps `ErrUnsupported` too, so `burroughs run` exits 5 for it;
  - a callee that waits to enter runs its entry on a fresh chain, and a lent first segment's wait is followed by a
    fenced later segment, so its caller resumes only between the callee's segments
    ([#1720](https://github.com/scttfrdmn/burroughs/issues/1720) and
    [#1725](https://github.com/scttfrdmn/burroughs/issues/1725)).
- **The five largest declines are built,** and the component-model lane's declined rows fall from 243 to 71:
  - guest-defined resources: `resource.new`, `resource.rep` and a guest type's destructor, which runs as a sync call
    into the instance that defined the type (ADR 0188, [#1251](https://github.com/scttfrdmn/burroughs/issues/1251));
    a borrow of a guest type crossing a sync call is lent for it, which answers
    [#1666](https://github.com/scttfrdmn/burroughs/issues/1666)'s row too;
  - a nested component type, and an instance type's core types and aliases, read and judged
    ([#1667](https://github.com/scttfrdmn/burroughs/issues/1667));
  - `thread.yield` ([#1672](https://github.com/scttfrdmn/burroughs/issues/1672));
  - the sync stream copy in both directions, which lifts ADR 0122's refusal of the sync `stream.read` (ADR 0189,
    [#1272](https://github.com/scttfrdmn/burroughs/issues/1272)); a sync `stream.write` is no longer bound as the async
    form ([#1389](https://github.com/scttfrdmn/burroughs/issues/1389)'s item 1);
  - a stream or future end of a number element crossing between components (ADR 0187,
    [#1674](https://github.com/scttfrdmn/burroughs/issues/1674)).
- **Nine graves the new rows exposed are repaired,** each reachable on main before `v0.23.0`: #1734, #1757, #1760, #1765,
  #1767, #1772, #1773, #1775 and #1778. A tenth, #1781, was found by the cut's own re-check and repaired before the
  tag: the scheduler panicked when `Close`'s sweep killed a Thread it had just requeued.
- **The cross-agent payload fixture's join is a stall bound**
  ([#1620](https://github.com/scttfrdmn/burroughs/issues/1620)), so a slow row under `-race` is not read as a lost
  event.

**At `v0.22.0`:**

- **The component-model lane's wrong answers are repaired**, on the v0.22.0 plan
  ([#1687](https://github.com/scttfrdmn/burroughs/issues/1687)), and their four issues are closed:
  - **A component is validated at load** (ADR 0177): what the model's validation rules reject no longer loads, and
    every door reads `ErrInvalid` ([#1634](https://github.com/scttfrdmn/burroughs/issues/1634), 229 rows). Observed at
    `v0.22.0`: a component importing `aBc`, which is not kebab case, and one importing `foo-bar` and `FOO-BAR`, both of
    which `wasm-tools validate` rejects, make `burroughs run` exit 3 naming the rule, where `v0.21.0` loaded each and
    exited 1 for want of a run export.
  - **What the binary grammar rejects where the decoder skipped it no longer loads**
    ([#1635](https://github.com/scttfrdmn/burroughs/issues/1635), 21 rows).
  - **The async and cm-threads rows answer what the reference model answers**
    ([#1637](https://github.com/scttfrdmn/burroughs/issues/1637), 22 rows), with six of the rules recorded by ADRs
    0178 to 0183: a zero-length stream copy is judged as the model judges it, a core start function's wait that nothing can answer traps, as wasmtime 49.0.3's does,
    an exclusive call whose store can make no further progress traps "deadlock detected", a callback task's implicit Thread
    may exit before its task resolves, a cross-component call past a side's flat limit crosses behind a pointer, a
    partly copied stream buffer stays attached, an async `subtask.cancel` resumes its callee as the sync form does, a
    cross-component callee that waits to enter starts when it enters, and an async lower of an async-typed sync lift
    returns at the callee's first suspension.
  - **The row that passed or failed by run passes every run**
    ([#1640](https://github.com/scttfrdmn/burroughs/issues/1640)), fixed by a scheduling rule (ADR 0180), not by
    timing: while a sync call is in progress, only its instance's Threads run. It had failed 14 of 40 runs, and fails
    0 of 40.
- **A sync cross-component call past the flat parameter limit is no longer declined**: it crosses behind a pointer
  ([#1664](https://github.com/scttfrdmn/burroughs/issues/1664), closed), and a realloc's answer of 0 is an address, as
  in the reference and wasmtime 49.0.3 ([#1661](https://github.com/scttfrdmn/burroughs/issues/1661), closed).
- **The WASI 0.3 lane's wrong answers are repaired,** each closed, and the lane reads 53 pass:
  - `open-at` gives the flags wasmtime 49.0.3 gives: with neither `read` nor `write` it reads, and a create implies
    `write` ([#1622](https://github.com/scttfrdmn/burroughs/issues/1622));
  - a path-with-query may be a query with no path, and an authority needs something after its `@`
    ([#1623](https://github.com/scttfrdmn/burroughs/issues/1623));
  - a TCP connect to the limited broadcast address answers `invalid-argument`
    ([#1624](https://github.com/scttfrdmn/burroughs/issues/1624));
  - `tcp-socket`'s keep-alive, hop-limit and buffer-size options are served (ADR 0176), where they were refused at
    link ([#1625](https://github.com/scttfrdmn/burroughs/issues/1625)), and a component's TCP connections no longer
    carry Go's own keep-alive, and its listener is never MPTCP on Linux;
  - a TCP receive before connecting resolves `err(invalid-state)` even when its stream is dropped unread
    ([#1626](https://github.com/scttfrdmn/burroughs/issues/1626));
  - on Windows, a filesystem error Go returns as a Win32 code is mapped as wasmtime 49.0.3 maps it
    ([#1631](https://github.com/scttfrdmn/burroughs/issues/1631)).
- **The deadlock judgement no longer locks a store with no call in flight** ([grave
  #1728](https://github.com/scttfrdmn/burroughs/issues/1728), found by the release's own Windows job): a public call
  could be refused with the "deadlock detected" trap when a store's last call ended inside the judgement.

**At `v0.21.0`:**

- **The fork guest's poll hang is repaired.** `TestForkWasip3PollMatchesWasmtime` had parked in
  `waitable-set.wait` with nothing pending on CI's race lanes
  ([#1486](https://github.com/scttfrdmn/burroughs/issues/1486), closed). The witness's new trace read the cause: p3poll's
  own phase 5, whose read deadline had passed before its read was issued, so its next write to the unbuffered pipe
  waited for a reader only it could be. The engine's answer was the reference's. p3poll is rebuilt so that phase
  cannot wait on its own write ([#1655](https://github.com/scttfrdmn/burroughs/issues/1655)).
- **A component whose core module uses a gated-off proposal is refused as `ErrGated`** at every component door, and
  `burroughs run` exits 6, naming the proposal, where it exited 1 unclassified
  ([grave #1596](https://github.com/scttfrdmn/burroughs/issues/1596), found by `v0.20.0`'s fact pass; observed at
  `v0.21.0` on a component whose core module declares a GC struct type).
- **A component using a type or name form the reader does not model is declined as `ErrUnsupported`**, exit 5,
  where it was rejected as if malformed, exit 1 ([#1636](https://github.com/scttfrdmn/burroughs/issues/1636)).
- **Fixed by the lanes' readings,** each found by one of them: a call from one component to another crosses its
  values as the Canonical ABI does (#1638, #1643, #1644, #1676); `resource.drop` traps on an index the table does not
  hold (#1639); a lowered argument's realloc result traps where the reference traps, rather than being declined
  (#1660); a component exporting more than one `wasi:cli/run` runs the highest version, every time
  ([grave #1618](https://github.com/scttfrdmn/burroughs/issues/1618)); and a UDP socket's buffer sizes read back as set
  on Linux, not doubled ([grave #1628](https://github.com/scttfrdmn/burroughs/issues/1628)).
- **`--env` reaches a component** (ADR 0170), where it was refused; see [CLI quirks](#cli-quirks-observed).

**At `v0.20.0`:**

- **Every limit on `v0.19.0`'s default-on list was carried into `v0.20.0`'s**, unchanged, each issue still open. Behind
  `gate:stack-switching`, `v0.20.0` adds four: the component path's refusal (#1592), GC and exception handling as the
  capability's side effect, a parked continuation's label arrays (#1583), and the `burroughsswitch` arm's call cost
  (#1589).
- **One limit behind the gate is gone, by ruling rather than by a fix.** A suspend or switch whose handler search
  reaches a canon lower's realloc is an unhandled suspension, the reference's outcome, where ADR 0162's stamped text
  said it traps by name. Scott ruled on 2026-12-09 that the outcome stands (option (a), recorded on
  [#1562](https://github.com/scttfrdmn/burroughs/issues/1562), closed). ADR 0162's two sentences now point to the
  ruling, and no code changed. Nothing an embedder runs reaches the case: only the component path runs a realloc,
  and it refuses `FeatureStackSwitching`.
- **Fixed in `v0.20.0`:** `burroughs run -h` names every capability `--features` accepts, where it read
  *"currently: threads"* (grave [#1588](https://github.com/scttfrdmn/burroughs/issues/1588)); and the cut
  procedure's `scripts/unfired.py` no longer counts its own previous posting as citations (grave
  [#1566](https://github.com/scttfrdmn/burroughs/issues/1566)). By default, the toolchain pin moved to go1.26.12,
  which clears three `net/http` advisories reachable through `wasi:http`'s outgoing client
  ([#1585](https://github.com/scttfrdmn/burroughs/issues/1585)).

**At `v0.19.0`:**

- **Every limit on `v0.18.0`'s list was carried into `v0.19.0`'s**, each issue then still open. `v0.19.0` added one
  on a default-on path, #1535's cost, and the limits behind `gate:stack-switching`.
- **No limit a release listed was fixed in `v0.19.0`**, and none of the four code fixes in its **Fixed** list
  changes what a guest observes: a served body's departure door, which only a test ever set, is now its server's
  (grave [#1547](https://github.com/scttfrdmn/burroughs/issues/1547)); a test that passed with the safepoint poll it
  guards deleted now checks the park it names (grave [#1545](https://github.com/scttfrdmn/burroughs/issues/1545)); an
  internal opcode list that the decline control counts returned each single-byte opcode twice, and no lane's verdict
  changes ([#1538](https://github.com/scttfrdmn/burroughs/issues/1538)); and a lab script's per-round table names each
  row's rounds ([#1534](https://github.com/scttfrdmn/burroughs/issues/1534)). Its fifth entry corrects six sentences
  that E1 made false, with no code change.

**At `v0.18.0`:**

- **Every limit on `v0.17.0`'s list was carried into `v0.18.0`'s**, each issue then still open, except the Windows
  limit behind `gate:cm-shared-memory` (#1165), which went.
- **Fixed in `v0.18.0`, and never on a release's list:**
  - `WASIP1Config.Run` reported success when `_start` returned and a thread the guest started had trapped, and hung
    when `_start` waited for that thread; it ends on the thread's trap and returns it
    ([#1474](https://github.com/scttfrdmn/burroughs/issues/1474), ADR 0156);
  - `burroughs run` exited a preview-1 trap and a refused preview-1 command with 1; they exit 4 and 3, and `Run`'s
    errors match the sentinels `Config.Instantiate`'s do (grave [#1475](https://github.com/scttfrdmn/burroughs/issues/1475));
  - `Close` waited out its bound on a preview-1 thread parked reading a stdin that never delivers, writing a stdout or
    stderr that never accepts, or opening or reading a FIFO, and on a component call parked in a stdio write, a WASI
    0.2 stdin read, an `open-at` of a FIFO or a sync `subtask.cancel`; it ends them (graves
    [#1492](https://github.com/scttfrdmn/burroughs/issues/1492), [#1499](https://github.com/scttfrdmn/burroughs/issues/1499)
    and [#1502](https://github.com/scttfrdmn/burroughs/issues/1502); ADRs 0157–0159);
  - a host function's guest-memory write could land during a held stop; it waits the stop out (grave
    [#1488](https://github.com/scttfrdmn/burroughs/issues/1488), ADR 0155);
  - a guest's spawn during a stop trapped; it waits the stop out
    ([#1476](https://github.com/scttfrdmn/burroughs/issues/1476), ADR 0151);
  - a preview-1 module whose `mstart` is a re-exported import linked and failed at its first spawn; it is refused at
    link, by name ([#1482](https://github.com/scttfrdmn/burroughs/issues/1482)).

**At `v0.17.0`:**

- **Two of `v0.16.0`'s default-on limits are fixed** (D1, [#1424](https://github.com/scttfrdmn/burroughs/issues/1424)),
  each read on wasmtime 49.0.3 before the code, and each issue closed:
  - `wasi:filesystem`'s `open-at` and `stat-at` answer `no-entry` for an empty path, as wasmtime does, where they
    answered `other` ([#1403](https://github.com/scttfrdmn/burroughs/issues/1403), ADR 0138);
  - a TCP `connect` and a name lookup return STARTED from their async lower every time, as wasmtime's do, where a
    dial or a hosts-file answer that resolved first made the lower return RETURNED
    ([#1416](https://github.com/scttfrdmn/burroughs/issues/1416)).
- **Every other limit on `v0.16.0`'s list was carried into `v0.17.0`'s**, each issue then still open.
- **Fixed in `v0.17.0`, and never on a release's list:**
  - a served fixed-length response its client read whole resolved its transmission future `err(connection-terminated)`
    and closed its instance; it resolves `ok` and its instance is reused, as on wasmtime 49.0.3
    ([#1434](https://github.com/scttfrdmn/burroughs/issues/1434), ADR 0137's postscript);
  - a declared-length request body the guest left unread, on a connection that closes after the reply, ended the
    connection in a reset, at which a Windows client could lose the response's body; it is drained to `net/http`'s
    own bound ([#1445](https://github.com/scttfrdmn/burroughs/issues/1445), ADR 0149);
  - a served body whose client left before its end could be read whole when the departure's abort landed late, so
    its transmission future resolved `ok` and its instance was reused; it is cut
    ([grave #1457](https://github.com/scttfrdmn/burroughs/issues/1457), ADR 0148's postscript).

**At `v0.16.0`:**

- **`v0.15.0`'s futures and streams limits are fixed** (D1, [#1373](https://github.com/scttfrdmn/burroughs/issues/1373)),
  each read on wasmtime 49.0.3 and on the pin before the code, and each issue closed:
  - a sync `future.read` or `future.write` waits for its own event, where it returned BLOCKED
    ([#1352](https://github.com/scttfrdmn/burroughs/issues/1352));
  - a future end carries its element type, and a future built-in naming another type traps
    ([#1282](https://github.com/scttfrdmn/burroughs/issues/1282) item 1, and item 4 of
    [#1364](https://github.com/scttfrdmn/burroughs/issues/1364));
  - `future.drop-readable` mid-copy, the sync `future.cancel-write` of a joined writer, a sync stream cancel on a
    joined end, and a `future.read` on a reader that is not idle each trap as the pin does (#1364, items 1, 2, 3 and
    5);
  - a `future.write` after a cancelled one is admitted, where it trapped
    ([#1353](https://github.com/scttfrdmn/burroughs/issues/1353));
  - a host import's `stream<u8>` argument lifts as the pin's does, so a handle of the wrong kind traps where it
    returned `ErrLinkRefused` ([#1367](https://github.com/scttfrdmn/burroughs/issues/1367));
  - not fixed: the other half of #1282's item 1, `future.write`'s `def:GuestBuffer` traps, carried as #1389 (above).
- **Every other limit on `v0.15.0`'s list was carried into `v0.16.0`'s**, each issue then still open.
- **Fixed in `v0.16.0`, and never on a release's list:**
  - a composed component's callee that returned and then waited for its caller deadlocked, and a callee's trap
    resolved its caller with nothing; the caller is resolved at the callee's `task.return`, and a trap locks the
    store ([#1384](https://github.com/scttfrdmn/burroughs/issues/1384), ADR 0136);
  - `Close` could not end a deadlock between two instances' run slots; it ends it at its stop
    ([#1398](https://github.com/scttfrdmn/burroughs/issues/1398), ADR 0139);
  - a `cabi_realloc` under an async lift shared its task's context slots, so every request a `wasm32-wasip3` Rust
    handler served trapped; it runs with context storage of its own
    ([grave #1400](https://github.com/scttfrdmn/burroughs/issues/1400), ADR 0137).

**At `v0.15.0`:**

- **`v0.14.0`'s futures limit is fixed** ([#1325](https://github.com/scttfrdmn/burroughs/issues/1325), closed):
  - a future read that meets a parked write completes both ends, where both parked for ever
    ([#1354](https://github.com/scttfrdmn/burroughs/pull/1354)). Two repairs ride with it: a future write's event
    payload is the bare result, where it packed `progress << 4`, and `future.cancel-write` on a write a read has
    completed, whose event is not yet taken, returns COMPLETED where it trapped;
  - a reader's drop notifies its writer DROPPED, so the writer's next write returns at once. `future.drop-writable`
    and `future.cancel-read` are bound, so a component importing either links, where it was refused by name
    ([#1362](https://github.com/scttfrdmn/burroughs/issues/1362));
  - the third item of #1325, a host import's wrong-kind stream argument, was not fixed then: it was split out as
    #1367, which `v0.16.0` fixed (above).
- **Every other limit on `v0.14.0`'s list was carried into `v0.15.0`'s**, each issue then still open.
- **Fixed in `v0.15.0`, and never on a release's list:** a waitable set delivered events in join order by scanning
  every member; it delivers them in the order they became ready, at O(1) per event
  ([#1338](https://github.com/scttfrdmn/burroughs/issues/1338)). With the gate off, a shared canonical memory's
  refusal said the pin set no rule; it names the pin's rule and the variable that admits the extension
  ([#1335](https://github.com/scttfrdmn/burroughs/issues/1335)).

**At `v0.14.0`:** nothing on `v0.13.0`'s list was resolved; #1064 and #1089 are both still carried.

- **Fixed in `v0.14.0`, and never on a release's list:**
  - a guest wait that nothing can wake ended the host process with Go's deadlock fatal; it now blocks, as in
    wasmtime 49.0.3 ([#1303](https://github.com/scttfrdmn/burroughs/issues/1303), ADR 0128);
  - a handle in a cross-component call crossed as a raw table index, so the callee used whatever its own table held
    there; a host resource's `own` now moves, and the rest are refused by name
    ([#1281](https://github.com/scttfrdmn/burroughs/issues/1281));
  - canon options the component model's validation refuses, such as `async` on a sync function type, loaded and
    ran; they are `ErrInvalid` at load ([#1314](https://github.com/scttfrdmn/burroughs/issues/1314));
  - an exit through `Component.Call` read as *"host function trapped"*; it names the exit
    ([#1265](https://github.com/scttfrdmn/burroughs/issues/1265)).
- **Dropped at `v0.13.0`, and still off the list:** a shared-everything-threads encoding is refused by name as
  `ErrUnsupported` ([#1120](https://github.com/scttfrdmn/burroughs/issues/1120), closed); a guest that calls
  `runtime.LockOSThread` and then needs another M runs on the Phase 4 fork, whose fix is merged, with the torture
  suite's `c4lock` as its witness ([#1157](https://github.com/scttfrdmn/burroughs/issues/1157)); and `Close` with a
  zero bound on Windows ([#945](https://github.com/scttfrdmn/burroughs/issues/945), open under the Windows ruling).

## Limits of the public surface

- **Threads start only where a guest asks.** The `"burroughs" "spawn"` door is served on the WASI preview-1 paths
  (`WASIP1Config.Run`, `WASIP1Config.Start`, `burroughs run`). Since `v0.18.0` a host joins, fault-checks, stops,
  resumes and closes the threads a preview-1 guest starts, through `Start`'s handle (ADR 0152). The rest:
  - core `Instantiate` supplies no imports, so a core module's shared memory has one agent, and
    `memory.atomic.wait` on it can only time out (observed: [tutorial 4](tutorials/04-traps-and-refusals.md)), or,
    with no timeout, block until `Instance.Close` ends the call (since `v0.18.0`; observed);
  - the public API has no host-side spawn and no host-function registration: Scott's ruling on
    [#657](https://github.com/scttfrdmn/burroughs/issues/657) declined both, and embedder host functions are
    [#804](https://github.com/scttfrdmn/burroughs/issues/804). So contract §4 B-MM-4 and §5 H-1 and H-2 stay vacuous
    for an embedder;
  - a component's `thread.spawn-ref` is refused by name, and `thread.spawn-indirect` is refused at decode;
  - since `v0.15.0`, a component starts agents through `burroughs:threads/spawn@0.1.0`, but only behind the
    default-off `gate:cm-shared-memory`, and no `ComponentConfig` field or `Feature` turns that gate on: only
    `BURROUGHS_CM_SHARED_MEMORY=1` does.
- **No host imports on the core path.** `Config` has no import set and no feature set. Any import is
  `ErrUnlinkable` at load. The only host APIs a guest can reach are WASI preview 1 (via `WASIP1Config`) and the WASI
  0.2 and WASI 0.3 subsets for components.
- **Stack switching is reachable on the `wasip1` path only** (since `v0.20.0`, ADR 0166): through
  `FeatureStackSwitching`, which `WASIP1Config.Run`, `Start` and `IsCommand` accept. The component path refuses it by
  name (#1592), the core path takes no `Feature`, and the gate has no environment variable. The walk (§7 S-3) has no
  public surface.
- **GC and exception handling have no capability of their own.** Through the public API they open only with stack
  switching, for a `wasip1` guest that names `FeatureStackSwitching`. Every other path refuses them as `ErrGated`,
  the component path included since `v0.21.0`, as it refuses any gate-off proposal in a core module (CLI exit 6,
  observed at `v0.26.0`, as at `v0.25.0`; until `v0.21.0` exit 1, unclassified,
  [grave #1596](https://github.com/scttfrdmn/burroughs/issues/1596)).
  The `Feature`s are `threads` and `stack-switching`. (The four Wasm 3.0 proposals that flipped in `v0.12.0` are on by
  default, and can only be turned *off*, by their environment rollbacks.)
- **Core calls cannot be cancelled.** `Instance.Call` takes no `context`. Since `v0.18.0` a call in flight can be
  ended, by `Instance.Close`, which is terminal: the call returns `ErrTerminated`.
- **No exported-global enumeration** and no global writes. Memories and tables are not exposed.
- **Component values**: only `u32`, `string`, `list` and `record` cross the boundary (a `tuple` arrives as a record).
  `bool`, the other integer and float widths, `char`, `variant`, `enum`, `option`, `result`, `flags` and resource
  handles are refused by name as `ErrUnsupported`.
- **Calls into one `Component` execute one at a time** (ADR 0101), as the component model specifies. With
  `gate:cm-shared-memory` on, the agents a call spawns run in parallel inside it, but calls still serialise
  (ADR 0130). Requests through `Component.Handler()` run in parallel, by default each on an instance of its own
  (ADR 0137). With `MaxInstanceTasks` above one, an instance holds up to that many, and its tasks still never run in
  parallel (ADR 0148).
- **`Component.Call` refuses an async export whose result carries an `own`**, by name and before the guest runs
  (since `v0.16.0`, [#1384](https://github.com/scttfrdmn/burroughs/issues/1384)): it has no table to take the handle
  into. So, still, is an export with an async (callback) lift whose result is a stream or future (ADR 0193). A sync
  export whose result is an own runs, and since `v0.25.0` the handle is read with the model's `lift_own` traps first:
  an index the table does not hold, another resource type, a lend in progress, and a borrow. A handle that passes is
  still refused by name and left in the guest's table, so the embedder is handed nothing new (part of
  [#1763](https://github.com/scttfrdmn/burroughs/issues/1763); a guest own handed to the embedder is
  [#1869](https://github.com/scttfrdmn/burroughs/issues/1869)).
- **`Component.Call` cannot hold a stream or future end either.** Since `v0.24.0` a call of an export lifted with the sync ABI,
  whose result is a stream or future of a number element or none, runs the guest and lifts the end with the reference's
  traps. An end that lifts cleanly is dropped, and the call returns `ErrUnsupported` naming it (ADR 0193,
  [#1673](https://github.com/scttfrdmn/burroughs/issues/1673)). A trap in that lift is the call's own trap and locks
  the store. The decline does not lock it, but the export's side effects have happened. Before, the call was refused
  before the guest ran, as one whose end has a non-number element still is
  ([#1747](https://github.com/scttfrdmn/burroughs/issues/1747)).
- **`Component.Handler()` does not refuse a component with no handler**: every request is answered with the 500
  page. Check `Component.Exports()` first, as `burroughs serve` does.
- **Whether two `Call`s may run at once on one `Instance` is not decided** (ADR 0150 leaves it open). Since
  `v0.18.0`, `Close`, `Fault`, `Stop` and `Resume` are documented as safe from any goroutine, concurrently with a
  `Call`.

## WASI coverage

- **Preview 1**: reads under granted directories, the standard streams, args, env and `proc_exit`. Under a
  `Writable` grant, `path_create_directory`, `path_unlink_file`, `path_remove_directory`, `fd_pwrite` and
  `path_open`'s create and truncate modes also work. Twenty functions still answer `ENOSYS` (ADR 0091's amendment counts 21; the host refuses 20).
- **WASI 0.2 for components is partial.**
  - `wasi:cli`: run, exit, stdout, stderr and stdin. `environment.get-arguments` returns `ComponentConfig.Args`, and
    since `v0.21.0` `get-environment` returns the pairs of `ComponentConfig.Env` (ADR 0170), where it returned an
    empty list.
  - `wasi:io`: output-stream `write`, `check-write`, `blocking-write-and-flush` and `blocking-flush`; input-stream
    `blocking-read`; `error.to-debug-string`.
  - `wasi:filesystem`: only `preopens.get-directories`, which returns **an empty list** whatever the component is
    granted (`Preopens` and `--dir` reach WASI 0.3 only), and descriptor drop.
  - **Absent**: clocks, random, sockets and http, and filesystem operations beyond the above.
- **WASI 0.3 for components is served** (since `v0.14.0`). An import is keyed by its
  name and its semver class, so a 0.2 import and a 0.3 import of the same interface never bind each other's
  implementation (ADR 0115).
  - `wasi:cli`: run, `exit` and `exit-with-code`, stdin (`read-via-stream`), stdout and stderr (`write-via-stream`),
    `environment.get-arguments`, and since `v0.21.0` `get-environment`, which returns the pairs of
    `ComponentConfig.Env`, in order, each split at its first `=` (ADR 0170), where it returned an empty list.
    `get-initial-cwd` and the `terminal-*` getters return none.
  - `wasi:clocks`: the monotonic clock (`now`, `get-resolution`, `wait-for`, `wait-until`) and the system clock.
  - `wasi:random`: `random`, `insecure` and `insecure-seed`.
  - `wasi:sockets`: TCP (`create`, `connect`, `bind`, `listen`, `set-listen-backlog-size`, `send`, `receive` and
    the address getters, and since `v0.22.0` the keep-alive, hop-limit and buffer-size getters and setters, ADR 0176)
    and, since `v0.16.0`, UDP (all fifteen `udp-socket` functions: create by address family,
    `bind`, `connect` and `disconnect`, `send` and `receive`, the address getters, the address family, the unicast
    hop limit and both buffer sizes), both granted by `ComponentConfig.InheritNetwork`; and `ip-name-lookup`'s
    `resolve-addresses`, granted by `AllowNameLookup`. With neither, the network is denied.
  - `wasi:filesystem` (since `v0.16.0`): `preopens.get-directories`, which mints a descriptor per grant at each call
    and answers an empty list with no grant, and every `descriptor` method that wasip3 0.8.0's WIT declares, each
    confined by its grant's `os.Root` (ADR 0133, 0134 and 0138). Granted by `ComponentConfig.Preopens`, or `--dir`
    (read-only) and `--scratch` (writable).
  - `wasi:http` (since `v0.16.0`): `wasi:http/types`' `fields`, `request`, `request-options` and `response`, every
    method, with their body streams and trailer futures, and `wasi:http/client`'s `send` over Go's `net/http`,
    granted by `AllowHTTP` and answering `HTTP-request-denied` without it (ADR 0135); and `wasi:http/handler`'s
    `handle`, called once per request by `Component.Handler()` and `burroughs serve` (ADR 0137), by default on an
    instance of its own, or with up to `MaxInstanceTasks` requests in one instance (ADR 0148).
  - **Across more than one thread**, since `v0.15.0`, behind `gate:cm-shared-memory`, off by default: the same
    host, served to agents running at once. A `waitable-set.wait` blocked on one agent returns when another agent
    makes its event ready, and at shutdown (contract §6 R-1 as amended,
    [#1338](https://github.com/scttfrdmn/burroughs/issues/1338)), and an event one agent takes carries the payload
    another agent wrote ([#1339](https://github.com/scttfrdmn/burroughs/issues/1339)).

## CLI quirks (observed)

- **`inspect` does not understand components** (it reports them as malformed).
- **A component takes no function name**: it is refused by name as a usage error (exit 2), and its arguments go after
  `--`. A core module refuses `--features` by name (exit 2). These were
  [#1128](https://github.com/scttfrdmn/burroughs/issues/1128), fixed in `v0.12.0`, which also routes a component
  correctly whatever flags are given. `--dir` and `--scratch` were refused on a component the same way until
  `v0.16.0`, which grants them, and `--env` until `v0.21.0`, which gives the component its environment (ADR 0170;
  observed at `v0.26.0`, as at `v0.25.0`). Details are in the [CLI reference](cli.md#components-through-the-cli).
- **`--allow-http`, `--inherit-network` and `--allow-ip-name-lookup` are refused by name on a wasip1 command or a
  core module** (exit 2). `burroughs serve` takes no `--allow-http`, since it grants outgoing HTTP itself.
- **Caller mistakes on `Instance.Call`** (arity, type, unknown export) match no sentinel, and the CLI maps them to
  exit 1. Since `v0.12.0` a mistyped `Component.Call` argument is classed the same way, as the caller's error
  ([#1129](https://github.com/scttfrdmn/burroughs/issues/1129), fixed).

## Platforms

- **Built and tested:** 64-bit Linux (`ubuntu-24.04`, x86-64 and arm64 runners) and macOS (development, plus a darwin
  CI job). `v0.26.0`'s platforms are unchanged from `v0.25.0`'s for a default build, and those from `v0.24.0`'s,
  `v0.23.0`'s, `v0.22.0`'s, `v0.21.0`'s, `v0.20.0`'s, `v0.19.0`'s and `v0.18.0`'s. Since
  `v0.21.0` the build job on all three runners also fetches both upstream component suites and holds their lanes to
  exact bounds.
- **Under the `burroughs_compiler` build tag** (new in `v0.25.0`, off by default), arm64 Linux and macOS compile, and
  since `v0.26.0` amd64 Linux does too, on a CPU with SSE4.1 and POPCNT. Every other platform, darwin/amd64 and
  windows/amd64 included, declines each module and runs the interpreter
  ([above](#behind-gatecompiler-off-by-default)).
- **Windows** runs the test suite in a separate CI workflow that is measured, not a gate, and does not block a merge. Treat it as unsupported.
  **Since `v0.18.0` a linear memory reserves address space on Windows**, through `VirtualAlloc` (ADR 0153,
  [#674](https://github.com/scttfrdmn/burroughs/issues/674) and
  [#1165](https://github.com/scttfrdmn/burroughs/issues/1165), both closed), so `memory.grow` no longer copies there
  and a shared memory is no longer capped at 128 pages: a threaded Go guest no longer runs out of memory there. The
  workflow gains a non-race job on the default build, `windows-reserve`. Its race job keeps the `burroughs_noreserve`
  build, the only lane with guest memory on the Go heap, so the 128-page cap still binds there, and the three tests
  that reach it are mapped to [#1494](https://github.com/scttfrdmn/burroughs/issues/1494) (open) and pass on
  `windows-reserve`. C6 is green on the Windows lane. C8's cross-agent row is not created on that race job's
  fallback build, where the same cap stops its guest. Since `v0.24.0` `internal/component` runs alone on the race
  job, in a step with a 60-minute bound, and `ciwatch.sh` reads a Windows package that timed out as red, even beside
  mapped failures ([#1827](https://github.com/scttfrdmn/burroughs/issues/1827)). Of the four Windows limits `v0.16.0` added, three stand and
  `v0.22.0` narrows the third:
  - C4's stock-Go arm reads `other` at `/peer-down`: stock Go on Windows reports a refused dial as `Errno(10061)`,
    which `errors.Is` does not match to `ECONNREFUSED`; both Burroughs arms map it themselves and pass
    ([#1415](https://github.com/scttfrdmn/burroughs/issues/1415));
  - the filesystem rows that rest on POSIX are not asked on Windows, by name, and each is logged. On Windows,
    `metadata-hash` hashes the type, size and modification time and is not an identity, a file opened without `write`
    cannot have its times set, and a directory's `sync` does nothing (ADR 0138);
  - a filesystem error was recognised only through Go's `os` sentinels (`no-entry`, `exist`, `access`,
    `bad-descriptor`, `unsupported`), so any other answered `other` where darwin and linux name it. Since `v0.22.0` a
    Win32 code is mapped as wasmtime 49.0.3 maps it ([#1631](https://github.com/scttfrdmn/burroughs/issues/1631),
    closed), except where the POSIX table, which still decides first, disagrees: `ERROR_PATH_NOT_FOUND` answers
    `not-directory` where wasmtime answers `no-entry` ([#1685](https://github.com/scttfrdmn/burroughs/issues/1685));
  - UDP never surfaces an ICMP error, so a receive after a send to a closed port waits, and the rows that need one are
    not asked there. A `disconnect` there is a connect to the all-zero address, which is unmeasured.
- **32-bit targets:** no claim.
- **Threads default**: ADR 0106's claim covers linux and darwin. `DefaultFeatures` itself does not check the OS, so a Windows build admits the grammar too, untested.

## Not started

- **Stack switching on the component path** (contract §7, the v2 rung). Since `v0.20.0` a `wasip1` guest reaches the
  gate, which stays off by default; the component path refuses the capability until ADR 0164 (f)'s question is answered
  ([#1592](https://github.com/scttfrdmn/burroughs/issues/1592),
  [above](#behind-gatestack-switching-off-by-default)).
- **Threads on the compiler tier, and its flip.** v5, the rung after v4, is a compiler tier (contract §10.1) behind a
  gate, with the interpreter kept as its oracle, drawn on Scott's word of 2026-12-21 (ADR 0194). It is the phase
  since 2026-12-22 (ADR 0195, [above](#phase)). Its method (ADR 0196), its cross-engine harness and its baselines
  ([#1850](https://github.com/scttfrdmn/burroughs/issues/1850)) came first. `v0.25.0` resolved §10.1 (ADR 0202) and
  built `gate:compiler`'s first slice, off by default (ADR 0203), and since `v0.26.0` the tier compiles a single-agent
  Go program and runs Set P (ADRs 0204, 0205 and 0206, [above](#behind-gatecompiler-off-by-default)). A module with a
  shared memory, or one that imports `spawn`, is declined to the interpreter, by Scott's answer *"Defer threads"*.
  Threads and §4 on the tier ([#1925](https://github.com/scttfrdmn/burroughs/issues/1925)) are the next plan's, and
  with them Set R and threshold X; that plan is not yet drawn. The gate's flip is its own stamped event.
- **Production hardening against hostile modules** is a stated non-goal of contract v0.1 (§1.4).
