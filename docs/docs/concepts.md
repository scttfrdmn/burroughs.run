---
wip: true
---

# Concepts

*Written against `v0.26.0`. The contract summaries below are simplifications. The normative text is
`docs/burroughs-contract-v0.1.md` in the repository, and wherever this page and that file differ, the file is
right.*

## The contract, in plain terms

Burroughs was designed around a document written **before** the engine: the *Burroughs Contract*, v0.1. It lists
what a host must promise a guest runtime like Go's. Most clauses trace back to a specific failure met while porting
the Go runtime to hosts that made no such promise.

The posture is in §0: **correctness-neutral, performance-partisan**. Any guest that conforms to the spec must run
correctly, and the upstream spec test suite is what checks that. Where a design tradeoff exists, the choice that
favours Go wins. "Partisan" applies only to API surface and optimization priorities, never to correctness.

The contract's non-goals (§1) are peak-throughput parity with optimizing compilers, browser embedding, ergonomics for
non-Go guests beyond conformance, and, for now, production hardening and sandboxing guarantees against hostile
modules. **Burroughs describes itself as a research engine first.** Keep that last non-goal in mind before running
untrusted code.

| § | Subject | What it promises (simplified) | State at v0.26.0 |
| --- | --- | --- | --- |
| §2 | Threads | Real OS threads for wasm threads (`spawn`). No main-thread special case, so any thread may block. Futex-backed `wait`/`notify`. A cheap per-thread slot (the Go `g` register analog). Defined exit, join and detach. | Built in the engine. **A `wasip1` guest reaches it** through the `"burroughs" "spawn"` import, which T-1 now names. Since `v0.15.0`, T-1's append names a component's door too, `burroughs:threads/spawn@0.1.0`, entering at the core export `mstart`; it is offered only behind `gate:cm-shared-memory`, which is off by default (ADR 0131). **Since `v0.18.0` the host-side join is public** for threads a `wasip1` guest starts: `WASIP1Config.Start`'s handle names them (`Threads`), joins them (`Join`), reports a fault (`Fault`) and ends them (`Close`) (ADR 0152). There is no host-side spawn in the Go API. **In `v0.24.0`'s census** (ADR 0191; [below](#the-census-of-28-v4)), T-1, T-2, T-3, T-4, T-5.3, T-5.4 and T-6 are requirements of the threaded `GOOS=wasip3` port, and every §2 clause is an extension of the single-agent port, which starts no thread. **Since `v0.25.0` threads are measured for throughput:** at GOMAXPROCS 8 a fork-built module computing three Benchmarks Game benchmarks is 6.77× faster than at 1, by geomean (ADR 0199), and go-notebook's eight-cell ensemble 6.87× (ADR 0201), each about 2% slower than width 1 when pinned to one host core. |
| §3 | Safepoints | Preemption is the engine's job. `stop(deadline)` brings every guest thread to a safepoint in bounded time, without the guest instrumenting its own code. A thread blocked in a host call or a `wait` counts as stopped. | Built in the engine, and **public since `v0.18.0`**: `Stop` and `Resume` on a core `Instance` (ADR 0150) and on `WASIP1Config.Start`'s handle (ADR 0152). SP-3 is discharged by the existing timer waits (ADR 0154). A Go guest's stop-the-world still depends on the fork compiler's loop checks (#1064). **In the census**, SP-3 is a requirement of both `wasip3` ports, since every Go timer there is a `wait-for` subtask. The rest of §3 is an extension of both, each with its own reason. SP-1's is that no `wasip3` Go program asks the engine to stop or preempt it and no public path stops a component; SP-2's, that the guarantee is the engine half of an engine stop, which no `wasip3` Go program has; and SP-4's to SP-6's, that no `wasip3` Go program has a stop. A goroutine spinning with no call hangs a collection on every wasm Go port, which is SP-1's recorded reason ([#1814](https://github.com/scttfrdmn/burroughs/issues/1814)). Since `v0.25.0`, under the off `burroughs_compiler` build tag, compiled code polls at every loop header and function entry (ADR 0203). Since `v0.26.0` a poll that fires calls a trampoline that saves every register the allocator can assign, so the poll no longer costs a loop its registers (ADR 0206, [#1885](https://github.com/scttfrdmn/burroughs/issues/1885)). |
| §4 | Boundary memory model | Every host↔guest crossing is a full fence: what one side wrote is visible to the other after the crossing. | Litmus battery (§§2–5): 23 of 23 cases implemented, witnessed with Go's race detector and scheduling. The 22nd, since `v0.19.0`, is B-MM-1's stack-switch crossing: a continuation resumed on a second agent sees the writes made before its suspend, and a racing second resume traps as consumed ([#1531](https://github.com/scttfrdmn/burroughs/issues/1531)). The 23rd, since `v0.20.0`, is the same crossing through `switch`: a `switch` to a continuation another agent suspended sees that agent's writes, and a racing second `switch` traps (E4, [#1573](https://github.com/scttfrdmn/burroughs/issues/1573)). Both run behind `gate:stack-switching`. A separate hardware reading (`scripts/hwlitmus.sh`) witnesses the ordering of aligned accesses on Apple arm64 only; B-MM-5 carries a note saying so. **In the census**, B-MM-1 and B-MM-3 are requirements of both `wasip3` ports, and B-MM-2, B-MM-4 and B-MM-5 are extensions. Under the off `burroughs_compiler` build tag, since `v0.26.0`, two agents invoking one unshared compiled instance read and write its private mutable globals with plain loads and stores, which are not synchronised in the Go memory model's sense; §4 on the tier is the next plan's ([#1925](https://github.com/scttfrdmn/burroughs/issues/1925)). |
| §5 | Blocking host calls | A blocking host call blocks only its own thread. Host calls never re-enter the guest on the caller's stack. | Engine-internal. The public API has no host-function registration, so H-1 and H-2 are vacuous for an embedder. **Since `v0.18.0` H-3's MUST is met:** `Close` ends a thread parked in any host call that waits outside the engine, on preview 1 and on the component path (ADRs 0157–0159), with one case named rather than ended, a target swapped for a FIFO between an open's `Stat` and the open. §10.4 is resolved (ADR 0160), and H-3's MAY, a guest-visible cancel, is the Component Model's `subtask.cancel`. **In the census**, H-2 is a requirement of both `wasip3` ports, and H-1 and H-4 of the threaded one. H-3 is an extension of both. |
| §6 | Event loop (WASI 0.3) | Readiness is pulled by the guest's scheduler in batches (`poll_ready`), never pushed into guest code by callback. | Async component ABI on by default. Since `v0.14.0`, WASI 0.3 is served to a component (`wasi:cli`, `wasi:clocks`, `wasi:random`, `wasi:sockets` TCP and name lookup), and since `v0.16.0` its `wasi:filesystem`, `wasi:http` outgoing and incoming, and UDP too. The Phase 4 fork's `GOOS=wasip3` runtime has a netpoller over one waitable set. **R-1 was amended on Scott's stamp on [#1334](https://github.com/scttfrdmn/burroughs/issues/1334) (2026-11-22):** `poll_ready` is discharged by `waitable-set.wait` and `.poll`, and the wake requirement stands in that vocabulary, across agents of one instance and at shutdown. That wake is built and witnessed in `v0.15.0` ([#1338](https://github.com/scttfrdmn/burroughs/issues/1338), which closed [#1048](https://github.com/scttfrdmn/burroughs/issues/1048)), and R-4 was appended: parallel agents share the instance's handle table. **R-5 gained an append on Scott's stamp on [#1382](https://github.com/scttfrdmn/burroughs/issues/1382) (2026-11-24):** a host-initiated call of a component export, such as `wasi:http/handler#handle` once per request or `wasi:cli/run#run`, is a call, not a delivery of readiness, so R-2's "never pushed by callback into guest code" does not reach it; and a guest that runs its own scheduler inside a stackless (callback) lift, as a Go program does when the lift's callback drives the Go scheduler, is a stackless lift. R-2's text is unchanged. `v0.16.0`'s serving of `wasi:http` builds to it, and so does `v0.17.0`'s, whose served instance may hold up to `ComponentConfig.MaxInstanceTasks` tasks at once (default one), admitting a request only where every task is parked; its tasks never run in parallel (ADR 0148). WASI 0.3 across more than one thread is behind `gate:cm-shared-memory`, off by default. **Since `v0.21.0` each of §6's five clauses is witnessed on a public path, or recorded vacuous on the default path with the reason:** R-1's cross-agent wake and R-4's #1334 append are vacuous with `gate:cm-shared-memory` off. Both upstream suites for the component model are read on lanes, and every non-pass is mapped to a named refusal or a filed defect. **Since `v0.22.0` the wrong answers they found in default-on gates are repaired**, and v3's five closing conditions are read as met on [#1687](https://github.com/scttfrdmn/burroughs/issues/1687). **Since `v0.23.0`** six async divergences found off the lanes' rows are repaired, the five largest declines are built, and the conditions are read as met again on [#1731](https://github.com/scttfrdmn/burroughs/issues/1731). Scott moved the phase line to v4 on 2026-12-19 (ADR 0190). **Since `v0.24.0`** a sync `canon lower` of another component's async lift runs and waits for its resolution (ADR 0192), and a host call of a sync-lifted export whose result is a stream or future runs before it is declined (ADR 0193, 13 rows). Between them the component-model lane's declined rows fall from 71 to 37. **Since `v0.25.0`** a component instantiates a core module or a component it imports or aliases ([#1668](https://github.com/scttfrdmn/burroughs/issues/1668)), passes a string to another component in utf16 and latin1+utf16 ([#1663](https://github.com/scttfrdmn/burroughs/issues/1663)), and moves an own or borrow parameter across an async cross-component call (ADR 0198), and a caller's `thread.yield` gives its callee's waiting segment a turn (grave [#1872](https://github.com/scttfrdmn/burroughs/issues/1872)). The lane's declined rows fall from 37 to 13. **In the census**, R-1, R-2, R-3 and R-5 are requirements of both `wasip3` ports, and R-4 of the threaded one. What the lanes still decline is under [Known limits](limits-and-status.md#limits-on-default-on-paths-from-v0260s-release-notes). |
| §7 | Stacks | Stack switching with growable continuation stacks (a `morestack` analog), walkable by a guest GC. | **v2's engine half is built since `v0.19.0`, and since `v0.20.0` a `wasip1` guest reaches it**: the stack-switching proposal runs behind `gate:stack-switching`, which is off by default, with no environment variable. A `wasip1` guest opts in by naming `FeatureStackSwitching`, which opens GC and exception handling with it for that guest's decode, and the component path refuses that capability by name (ADR 0166). A continuation is a fiber on the heap, which one swap installs (ADR 0164). It is created small and grows to the root stack's depth (S-1). A switch's cost is flat in stack depth (S-2), except that a fresh continuation's collector cost grows with the live stack's depth, recorded as S-2's departure. At a §3 stop, a walk presents every running stack and every suspended continuation's, frame by frame (S-3), and the walk is internal. To make a continuation capturable, every Wasm frame became a record on its stack, and Wasm calls stopped recursing on the Go stack (ADR 0162), which is on by default. Since `v0.20.0`, S-1 and S-2 are read at a goroutine's scale, with 1000 and 10000 live suspended continuations (S5), and a Go program built by the Phase 4 fork under `burroughsswitch` parks its goroutines through `switch` on the `wasip1` path, across agents. The fork keeps `callerSave`, so Go's GC needs nothing from S-3's walk (ADR 0167). **In the census**, every §7 clause is an extension of both `wasip3` ports: the component path refuses stack switching ([#1592](https://github.com/scttfrdmn/burroughs/issues/1592)), and no `wasip3` Go program reaches a continuation. |
| §8 | Memory | `memory.grow` is cheap (reserve address space, commit on grow). A decommit hook. memory64 and multi-memory. WasmGC for conformance only. | Address-space reservation is in the code (ADR 0076, accepted 2026-10-28). Since `v0.13.0`, on darwin and 64-bit linux, reservations are mapped at or above 16 TiB, clear of the band the Go race runtime needs for its heap (ADR 0113). Since `v0.18.0` Windows reserves too, through `VirtualAlloc`, committing each range before it is published (ADR 0153). memory64 and multi-memory are on by default since `v0.12.0`; GC is gated off. **Since `v0.24.0` M-2's MUST reads as SHOULD**, by an appended marker on Scott's stamp of 2026-12-21 ([#1809](https://github.com/scttfrdmn/burroughs/issues/1809)): the engine has no decommit hook, and no Go program on wasm would call one. It reads as MUST again when memory control's `memory.discard` reaches Phase 3, or a Go port's runtime calls a decommit. **In the census**, M-1 is a requirement of both `wasip3` ports, and M-2, M-3 and M-4 are extensions. |
| §9 | Gates and conformance | Every proposal sits behind a gate. A gate defaults on only after its own spec suite is green on both a TSO (x86-64) and a weakly-ordered (arm64) platform. | See below. |
| §10 | Open questions | Settled by decision records, never silently in code. | Every item reads resolved in the contract's text. **Since `v0.25.0`, item 1 (value representation and dispatch) is resolved** on Scott's sign-off on [#1851](https://github.com/scttfrdmn/burroughs/issues/1851) (2026-12-27, ADRs 0002 and 0202): the interpreter is an internal-form rewrite dispatched by a `switch`, over bare `uint64` slots with a parallel reference array, and the compiler tier, behind `gate:compiler`, generates machine code for amd64 and arm64 from an SSA pipeline ported from wazero's, entered through Go assembly. The interpreter runs every module the tier declines and every platform it does not target, and it is the tier's oracle on all of them. **Since `v0.24.0`, item 6 (`GOOS=wasip3` ABI negotiation) is resolved** on Scott's stamp on [#15](https://github.com/scttfrdmn/burroughs/issues/15) (2026-12-21): §10 carries the census of §§2–8 as a table, under a heading of its own ([below](#the-census-of-28-v4)). Item 3 (thread exit, join and detach) was resolved by ADR 0071, item 4 (cancelling blocked host calls) by ADR 0160 in `v0.18.0`, and item 5 (the continuation walk for GC scanning) by ADR 0165 in `v0.19.0`: the maps are engine-maintained, the record stack is the map, and the guest keeps its own pointer maps. **Since `v0.21.0`, item 2 (component model scope) is resolved by ADR 0173:** the engine owns the Canonical ABI's lifting and lowering and its async machinery, in pure Go, and wasm-tools is a toolchain and a committed cross-check, never a runtime dependency. Item 7 (contract versioning) is marked resolved too, by ADR 0004, which answered it on 2026-07-30. |

The contract versions **independently** of the engine. Every release states which contract it implements, and
`v0.26.0` implements contract v0.1, and the contract's file does not change between `v0.25.0` and `v0.26.0`. In
`v0.25.0`, on Scott's sign-off of 2026-12-27, §10's item 1 reads resolved
([#1851](https://github.com/scttfrdmn/burroughs/issues/1851)), and no normative text in §§0–9 changes. Before
`v0.25.0` the contract stood as `v0.24.0` left it. On Scott's stamp of 2026-12-21, §10's item 6 reads resolved and carries the census
table, and §8 M-2 carries an appended amendment marker, which keeps the clause's text and says its MUST reads as SHOULD
until its trigger fires ([#15](https://github.com/scttfrdmn/burroughs/issues/15) and
[#1809](https://github.com/scttfrdmn/burroughs/issues/1809)). §§2–8's text is otherwise untouched, and the version does
not move. Before `v0.24.0` the contract stood as `v0.21.0` left it, with the R-1 amendment and the R-4 and T-1 appends stamped on #1334, the R-5
append stamped on #1382, the H-3 clause amended in place on Scott's stamp on #13 (2026-12-04, ADR 0160), and one more
clause amended in place on Scott's stamp on #14 (2026-12-09, ADR 0165): §7 S-3 keeps its MUST and its *"(open:
§10.5)"* and gains the stamped resolution as a note, and §10 item 5 is marked resolved. In `v0.21.0`, §10 items 2 and
7 are marked resolved in place (ADRs 0173 and 0004, the first on Scott's stamp on
[#11](https://github.com/scttfrdmn/burroughs/issues/11)), and the version does not move. The contract
is appended to and amended in place, not re-versioned (ADR 0004), and each text an amendment follows stays visible.

### The census of §§2–8 (v4)

v4, the Go port's host contract, was the phase from 2026-12-19 to 2026-12-22 (ADR 0190), when Scott moved the line
to v5, a compiler tier (ADR 0195). It asked contract §10.6's question: which
clauses of §§2–8 a Go port proposal would require of its host, and which stay Burroughs extensions. `v0.24.0`
answers it for `GOOS=wasip3` (ADR 0191), and the answer is the table under §10.6 in the contract. Each clause has one
row per port:

- the **single** port, the stock-shaped one an upstream proposal would start from: a component the fork builds
  without `burroughsspawnp3`, run on the default path;
- the **threaded** port, the fork's `burroughsspawnp3` build, run through the same entry points with
  `gate:cm-shared-memory` opted in.

A clause is a **requirement** when three things hold: a Go program the fork builds exercises it on a public path,
judged by stock Go's output; its witness shows the clause was reached; and every other mechanism a Go port could use
instead is ruled out. Otherwise it is an **extension**, and its reason names the fork's choice where the fork
exercises the clause. The single port has 9 requirements and 30 extensions, and the threaded port 19 and 20:

| Section | Single port | Threaded port, adding |
| --- | --- | --- |
| §2 threads | none | T-1, T-2, T-3, T-4, T-5.3, T-5.4, T-6 |
| §3 safepoints | SP-3 | |
| §4 boundary memory model | B-MM-1, B-MM-3 | |
| §5 blocking host calls | H-2 | H-1, H-4 |
| §6 event loop | R-1, R-2, R-3, R-5 | R-4 |
| §7 stacks | none | |
| §8 memory | M-1 | |

The table in the contract gives every row with its one-line reason, and it is the registry
`internal/testenv/testdata/host-clause-census.tsv`, row for row: `TestEveryHostClauseIsCensused` fails when the two
differ, and it reads the clause IDs from the contract, so a clause added to §§2–8 fails it until the registry has
its rows. It reads IDs, not a clause's text: amending an existing clause does not fail it, and M-2's appended marker
did not. The threaded port's requirements are read only with a gate that ADR 0129 says may never flip, so they say what
a threaded `wasip3` port needs of a host, not what Burroughs offers by default. The census is Burroughs's reading, and
anything proposed to Go upstream is Scott's.

## Gates

A **gate** is a switch around one proposal. Two rules govern gates (contract §9, the project's behaviour 4):

1. **Nothing defaults on without its own suite green.** A proposal lands behind a gate that is off.
2. **A flip is its own event.** Turning a gate on by default is a separate, stamped decision by Scott Friedman, with
   a forecast registered beforehand and a stated rollback. It never rides in the same change as the code it enables.

There are three kinds of gate: **decoder feature gates**, which decide which binary constructs are admitted (from
`internal/binary.DefaultFeatures`), **config gates** for the component tiers, and **build tags**, which decide whether a build contains a
mechanism at all: `gate:endtable` (`burroughs_endtable`) and, since `v0.25.0`, `gate:compiler`, the compiler tier
(ADR 0203).

| Gate | Kind | Default in v0.26.0 | Rollback / enable |
| --- | --- | --- | --- |
| SIMD (`0xfd`, `v128`) | feature | **on** | none |
| relaxed SIMD | feature | **on** | none |
| `gate:threads`: shared memory, `0xfe` atomics, wait/notify | feature | **on** (the claim covers linux and darwin; the code does not check the OS) | `BURROUGHS_THREADS=0`. `FeatureThreads` re-admits it on the wasip1 and component paths. |
| `gate:components` | config | **on** | `BURROUGHS_COMPONENTS=0` |
| `gate:async` (async component ABI) | config | **on** | `BURROUGHS_ASYNC=0` |
| `gate:cm-threads` (component-model threads, phase 1) | config | **on** | `BURROUGHS_CM_THREADS=0` |
| `gate:cm-shared-memory` (a shared canonical memory, and the component spawn door) | config | off, since `v0.15.0` (ADR 0129). A **Burroughs-only extension**, not a proposal: the Canonical ABI requires an unshared canonical memory. | `BURROUGHS_CM_SHARED_MEMORY=1` enables it |
| extended-const | feature | **on** since `v0.12.0` (ADR 0107) | `BURROUGHS_EXTENDED_CONST=0` |
| tail calls (`return_call`, `return_call_indirect`) | feature | **on** since `v0.12.0` (ADR 0108) | `BURROUGHS_TAIL_CALL=0` |
| multi-memory | feature | **on** since `v0.12.0` (ADR 0109) | `BURROUGHS_MULTI_MEMORY=0` |
| memory64 | feature | **on** since `v0.12.0` (ADR 0110) | `BURROUGHS_MEMORY64=0` |
| exception handling | feature | off | no capability of its own. Since `v0.20.0`, `FeatureStackSwitching` opens it for a `wasip1` guest, with stack switching |
| GC (including `return_call_ref`) | feature | off | no capability of its own. Since `v0.20.0`, `FeatureStackSwitching` opens it for a `wasip1` guest, with stack switching; GC is one gate, so that is all of GC's region |
| `gate:stack-switching`: the `cont` composite type, the `cont` and `nocont` heap types, and the seven instructions at 0xe0–0xe6 | feature | off, since `v0.19.0` (ADR 0163) | no environment variable. Since `v0.20.0`, `FeatureStackSwitching` (`--features=stack-switching`) enables it for a `wasip1` guest, with GC and exception handling (ADR 0166); the component path refuses it by name (exit 5) |
| `gate:compiler`: the compiler tier, which runs a module it can compile as machine code and declines every other module whole to the interpreter | build tag | off, since `v0.25.0` (ADR 0203): a default build does not contain the tier | `-tags burroughs_compiler` builds it in, and compiles on arm64 Linux and macOS and, since `v0.26.0`, on amd64 Linux with SSE4.1 and POPCNT. Inside a tagged build, `BURROUGHS_COMPILER=0` runs the interpreter, and the CLI reports the tier's reach on stderr when `BURROUGHS_COMPILER_REPORT` is set |

Wasm 2.0's features (reference types, bulk memory, multi-value, and the rest) are not gated. Neither are WASI 0.3's
grants: a directory (`--dir`, `--scratch`, `ComponentConfig.Preopens`), the network (`--inherit-network`,
`--allow-ip-name-lookup`) and outgoing HTTP (`--allow-http`, `AllowHTTP`) are capabilities that deny by default, not
gates. Nor is `ComponentConfig.MaxInstanceTasks` (`burroughs serve --max-instance-tasks`), a setting whose default
is one (ADR 0148). Nor is `ComponentConfig.Env` (`--env` on a component, since `v0.21.0`), whose zero value gives
no environment. `v0.26.0` flipped no gate, and the default feature set does not move; it reports Y's first reading
without judging it ([#1904](https://github.com/scttfrdmn/burroughs/issues/1904)), and X is not read. `v0.25.0`
flipped none either; it added `gate:compiler`, off. Its flip will be its own stamped event, and ADR 0196
pre-registers the speed it needs: every program of Set R faster under the tier at p < 0.05, with a geomean of at most
0.5 against the interpreter, and Scott's bar, parity with wazero's compiler, reported beside it. Neither did `v0.24.0`,
`v0.23.0`, `v0.22.0` or `v0.21.0` flip one.
Validating a component at load (ADR 0177) has no gate and no rollback variable: each of its rules applies to what
the decoder admits, whichever gate admitted it. `v0.20.0` flipped none either:
`FeatureStackSwitching` is a caller's opt-in. `v0.19.0` added `gate:stack-switching`, off. Neither did `v0.18.0`,
`v0.17.0` or `v0.16.0` flip one.

A module using a default-off proposal is not broken, and Burroughs does not call it broken: it is refused as
`ErrGated` (CLI exit 6), naming the proposal. **Since `v0.21.0` that holds inside a component too:** a core module
using one is refused as `ErrGated`, and the CLI exits 6 (observed at `v0.26.0`, as at `v0.25.0`, with a GC struct
type). Until then it
was refused unclassified, matching none of the sentinels, and the CLI exited 1 (grave
[#1596](https://github.com/scttfrdmn/burroughs/issues/1596)). The repository's conformance harness runs an "all gates on" lane in
which no vector is left gated. It also runs a per-gate lane for each default-off gate, which is what each flip's
forecast is registered against. `v0.12.0`'s four flips each moved the core board by exactly their own lane's
reading, with no new failures, on both architectures. `gate:stack-switching`'s lane, since `v0.19.0`, is off the
board: it runs the proposal's own four files, at a third pinned reference, with GC and exception handling on. A module
that uses the proposal is refused as `ErrGated` like any other, unless it is a `wasip1` guest whose host names
`FeatureStackSwitching` (observed at `v0.26.0`, as at `v0.25.0`: a core module declaring a `cont` type exits 6 under `burroughs run`
with `burroughs: proposal gate is off in this build: stack switching: feature gate disabled`, and a `wasip1` command
declaring one exits 6 the same way, and 0 under `--features=stack-switching`).

**`gate:cm-shared-memory` refuses differently.** It admits something the Canonical ABI forbids, so with the gate off
the engine enforces the pin's rule as before: a component whose canonical memory is shared is refused as
`ErrUnsupported` (CLI exit 5), not `ErrGated`, and the message names `BURROUGHS_CM_SHARED_MEMORY=1`. It is added, not
flipped, and the spec suite's board does not reach component code, so it has no lane there.

**Threads: the grammar since `v0.10.0`, and guest-started threads since `v0.12.0`.** The `gate:threads` flip (ADR
0106) admitted shared memories and atomics, but at first no public path could start a second thread. Since `v0.12.0`
a `wasip1` guest starts its own, through the `"burroughs" "spawn"` import. Since `v0.15.0`, with
`gate:cm-shared-memory` on, a component starts its own too, through `burroughs:threads/spawn@0.1.0`, and its agents
execute guest code at once, each a thread of its spawner's task (ADR 0130). Since `v0.18.0` a host reaches a
`wasip1` guest's threads through `WASIP1Config.Start`'s handle (ADR 0152), and `WASIP1Config.Run` ends on the first
trap of one (ADR 0156). Core `Instantiate` still supplies no imports, so a core module's shared memory has one agent.

## The vocabulary: trap, refused, declined, unsupported, gated

The project keeps these distinct because each one asks someone different to act.

| Word | What happened | Who acts | Go | CLI |
| --- | --- | --- | --- | --- |
| **trap** | The module was accepted and executed correctly, and the *program* went wrong: divide by zero, `unreachable`, out of bounds. | the program's author | `*Trap` (`Reason` is the spec text) | 4 |
| **refused**: malformed | The bytes are not a module this decoder can read. | whoever produced the bytes | `ErrMalformed` | 3 |
| **refused**: invalid | Well-formed, but it breaks a typing rule. The spec says reject it. | the module's author | `ErrInvalid` | 3 |
| **refused**: unlinkable | It imports something this path does not supply. | the embedder | `ErrUnlinkable` | 3 |
| **declined** | The validator has **no rule yet** for a construct, so the module was neither accepted nor refused. By default it runs anyway and `Instance.Decline()` names the construct. With `Strict` it is refused. | Burroughs (an incomplete validator) | `ErrDeclined` / `Decline()` | 3 under `--strict` |
| **unsupported** | The engine reached something it does not implement in this phase. On the core path this is at the point of use, not at load. (Until `v0.12.0` a mistyped `Component.Call` argument also landed here, wrongly; it is the caller's error now: [#1129](https://github.com/scttfrdmn/burroughs/issues/1129).) | Burroughs (an incomplete engine) | `ErrUnsupported` | 5 |
| **gated** | Well-formed, and the spec would accept it, but this build has that proposal switched off. | whoever chooses the gates | `ErrGated` | 6 |

Why **declined** is its own outcome: the validator has been arriving in slices. Calling an unchecked module
"invalid" would refuse modules the engine runs correctly, and calling it "valid" would claim a check that never
happened. Decision 0029 records why running a partly unvalidated module is defensible in a Go host. Today no module
in the default feature set is known to trigger a decline, so you are unlikely to see one.

Component calls add four more outcomes: **cancelled** (`ErrCancelled`, 7), **closed** (`ErrComponentClosed`, 8),
**close incomplete** (`ErrCloseIncomplete`, 9) and **locked** (`ErrInstanceLocked`, 4 when a trap caused it). Since
`v0.23.0` a cross-component callee that reaches an **unsupported** form locks it too, which the engine's message calls
a *decline*. That is not the **declined** outcome above. A lock whose cause is an unsupported form, whatever set it,
also wraps `ErrUnsupported`, so it exits 5 (ADR 0186).
Since `v0.18.0` the lifecycle of a core `Instance` and of `WASIP1Config.Start`'s handle adds: **thread fault**
(`ErrThreadFault` wrapping the thread's `*Trap`, 4), **terminated** (`ErrTerminated`, a call `Close` ended, 7),
**closed** (`ErrClosed`, 8), **stop deadline** (`ErrStopDeadline`, 10) and **request refused** (`ErrStopInProgress`
or `ErrUnknownThread`, 11).

## Conformance: the spec suite board

The upstream WebAssembly spec test suite is the oracle. The project deliberately keeps spec-suite figures out of its
README, because a number typed into prose goes stale. Ask the instrument instead, from a checkout:

``` { .console .fragment }
$ make spec-tests                                    # vendor the suite (gitignored)
$ go test ./internal/spec/ -run TestPhase1Files -v   # print the board
$ make conformance                                   # assert it, default lane and all-gates-on lane
```

*These commands were not run for this page.* For reference, the `v0.26.0` release notes record every core lane as it
read at `v0.25.0`. The core board is **63769 pass, 0 fail, 0 unsupported, 1368 gated, 0 unimplemented over 256
files**, unchanged from `v0.25.0`, `v0.24.0`, `v0.23.0`, `v0.22.0`, `v0.21.0`, `v0.20.0`, `v0.19.0`, `v0.18.0`, `v0.17.0`, `v0.16.0`, `v0.15.0`, `v0.14.0`,
`v0.13.0` and `v0.12.0` (`v0.11.0`: 60957 pass, 4187 gated; `v0.12.0`'s four flips answered the difference). The
all-gates-on lane reads 65107 pass, 2 fail, 0 gated, as at `v0.25.0`, `v0.24.0`, `v0.23.0`, `v0.22.0`, `v0.21.0`, `v0.20.0` and `v0.19.0`, where it read 65109
and 0 at `v0.18.0`: the two are `tag.wast:18` and `:22`, which
the stack-switching proposal makes valid by allowing tag results, and both were pre-registered (ADR 0163's
amendment). The separate threads lane reads 576 pass, 41 fail and 2 bound, and all 41 failures are rows from a
superseded corpus, with no engine defects. The stack-switching lane, off the board, reads 159 pass, 0 fail, 0
unsupported, 0 unimplemented and 3 bound over the proposal's four files. `v0.19.0`'s frame stack is on the board's
path in every lane, and it left every figure unchanged; the continuation instructions are on the stack-switching
lane's path only. `FeatureStackSwitching` is a caller's opt-in and the default feature set does not move, so no
lane's gate set changes. C8, E4's litmus case, and S5's and M1's benchmark readings on janus are `v0.20.0`'s other
readings. **Under `burroughs_compiler`** (since `v0.25.0`, off by default), read on darwin/arm64 as `make
test-compiler` runs it, 865 of the core board's modules compile and 1424 are declined at `v0.26.0`, where `v0.25.0`
read 654 and 1635. The largest reasons are an instruction outside the set (369), a module with no function (304) and
a 64-bit table (283). linux/amd64 compiles 865 too, read on janus. The lane's comparison arm runs all 56864 of the
board's invocations with the tier off and on: none differs, on either ISA. A declined module runs on the interpreter
both times. `v0.21.0` added two lanes off the board, one per upstream suite for the component model, read on macOS
arm64 and held to the same exact bounds on CI's three platforms (ADRs 0169, 0172 and 0175). At `v0.26.0`, as at
`v0.25.0`, the component-model suite's lane, at `fcdecfa3` (81 files, 1881 commands), reads 1508 pass, 2 fail, 132 unsupported and
238 blocked, and 1 fail in the files upstream's `nyi.txt` excludes, which *"land ahead of the implementation and fail
for a while"* (`values/post-return:309`). The two fails are `async/async-calls-sync.wast:250` and `:251`, mapped
`flaky`: they read, in some runs, an order of work the reference allows and wasmtime never makes, and the pass floor
is set with both failing (#1831, carried past `v0.25.0`'s and `v0.26.0`'s cuts). Of its 132 unsupported rows, 13 are declined to 7
filed defects, 109 are refused by six rulings, and 10 are in `nyi.txt`'s files. Two of those 10,
`values/transcode-memory64.wast:6` and `:121`, are declined by name since grave #1887, where they had been refused as
invalid. `async/cancel-targeted-resume:97` hung once on CI, and no other run has reproduced it (#1795). Both are
[on the limits page](limits-and-status.md#limits-on-default-on-paths-from-v0260s-release-notes). At `v0.24.0` it read
1437 pass, 2 fail, 156 unsupported and 285 blocked, with 37 of the unsupported rows declined to 10 filed defects. At `v0.23.0` it read
1404 pass, 0 fail, 191 unsupported and 285 blocked, and three rows found after that tag to fail by timing are repaired
in `v0.24.0` (#1786, #1787 and #1789). At `v0.22.0` it read 1112 pass, 384 unsupported and 384 blocked, and at
`v0.21.0` 795 pass and 273 fail, with its one nondeterministic row failing.
wasi-testsuite's `wasm32-wasip3` lane, at `de056c60` (55 tests), reads 53 pass and 2 mapped failures, both upstream's:
wasmtime fails them too. At `v0.21.0` it read 47 pass and 8 mapped. Every non-pass on both is mapped: to a named
refusal, to a decline's filed issue, or, for the two order rows and the WASI 0.3 lane's two failures, to the issue
that names them. Those are that release's figures, quoted from `CHANGELOG.md`. Run the board for current
ones.

The board has five verdict columns:

- **pass**: answered, and right.
- **fail**: answered, and wrong. This is the work plan.
- **gated**: the engine could answer, but the proposal's gate is off.
- **unimplemented**: the harness asked, and no engine component exists to answer.
- **unsupported**: the harness cannot yet *ask*. This column is at zero, which is a fact about the harness's
  vocabulary, not an engine milestone.

Component-model behaviour is checked against two reference oracles: the component model's reference implementation
and a pinned wasmtime (49.0.3, checksummed since `v0.11.0`). Since `v0.21.0` it is also read against both upstream
suites, on the two lanes above. ADR 0173 names the judges: the pinned reference model and the component-model
suite's lane.

## Decisions and where they live

Design choices are recorded as ADRs in `docs/decisions/NNNN-*.md` **before** they are implemented. An ADR's `Status:`
cites the approval that accepted it, and stays `proposed` while there is no stamp to cite (0082 and 0083 still read
`proposed`; 0076 was accepted on 2026-10-28). The numbers these docs cite (0029 for the public boundary, 0082 for
refuse-at-link, 0083 for capabilities, 0085/0097 for the component value surface, 0088 for `Feature`, 0091 for scratch
grants, 0101 for one-task-at-a-time, 0106 for the threads flip, 0114 for the fork's `GOOS=wasip3`, 0123 and 0126 for
the network grants, 0128 for a wait nothing can wake, 0129 to 0132 for a shared canonical memory, parallel agents,
the component spawn door and an agent's exit or trap, 0133, 0134 and 0138 for `wasi:filesystem`, 0135 for outgoing
`wasi:http` and its grant, 0136 for a callee resolved at `task.return` and a host call of an export, 0137 for serving
`wasi:http`, 0139 for `Close` ending a cross-instance deadlock, 0140 for UDP, 0141 for a component loaded once and
every instance walked from that loaded form, 0142 to 0147 for `v0.17.0`'s validator and interpreter costs, 0148 for a
served instance's ceiling of tasks, 0149 for draining an unread request body, 0150 for a core `Instance`'s
lifecycle, 0151 for a spawn that waits out a stop, 0152 for the `wasip1` handle, 0153 for Windows' reservation, 0154
for SP-3, 0155 for a host call's memory access during a stop, 0156 for `Run` ending on a thread's trap, 0157 to 0159
for `Close` ending a host call that waits outside the engine, 0160 for §10.4, 0161, 0168, 0190 and 0195 for the phase line's moves to v2, v3, v4 and v5,
0162 for the frame stack, 0163 for `gate:stack-switching`, 0164 for a continuation, 0165 for §10.5's continuation
walk, 0166 for `FeatureStackSwitching`, 0167 for the Phase 4 fork's goroutine switch, 0169 for the WASI 0.3 lane,
0170 for a component's `Env`, 0171 for the component text reader, 0172 and 0175 for the component-model lane and its
mapping, 0173 for §10.2, 0174 for the internal call path the lane drives, which lowers every scalar, flags and
variant argument, while the public `ComponentValue` kinds are unchanged, 0176 for `wasi:sockets` TCP's options, 0177
for validating a component at load, 0178 for the deadlock verdict on an exclusive call, 0179 for a callback task's implicit
Thread exiting before its task resolves, 0180 for which Threads run while a sync call is in progress, 0181 for an
async `subtask.cancel`, 0182 for a cross-component callee starting when it enters, 0183 for an async lower of an
async-typed sync lift, 0184 for an async-typed sync lift's exclusive hold, 0185 for a switch in a callee's first
segment, 0186 for a cross-component callee's failure locking the instance, 0187 for a stream or future end moving
between instances, 0188 for guest-defined resources, 0189 for the sync stream copy, 0191 for v4's census of §§2–8,
0192 for a sync lower of a cross-component callee that can block, 0193 for a host call of a sync lift whose result is
a stream or future, 0194 for v5, the compiler tier, 0196 for v5's method, 0197 for a preview-1 read's buffer check,
0198 for a handle parameter crossing an async cross-component call, 0199 and 0201 for the first thread-scaling
figures, 0200 for a browser host, 0002 and 0202 for §10.1's interpreter and compiler tier, 0203 for
`gate:compiler`, 0204 for the tier's seams for a single-agent Go program, 0205 for its amd64 slice, and 0206 for its
poll's slow path) all resolve there. Work, bugs
("graves") and roadmap live in GitHub issues and milestones.
