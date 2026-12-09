---
wip: true
---

# Roadmap

***Subject to change**. This page states only what is decided or scheduled, without dates.
The authority is the GitHub tracker: milestones are the phase ladder, and an issue joins a milestone when it is
scheduled, not when it is filed. Read on 2026-12-09, after `v0.19.0`.*

## The phase ladder

The project moves through a sequence of artifacts. Each rung corresponds to sections of the contract:

| Rung | Contract | Artifact | State |
| --- | --- | --- | --- |
| **v0**: interpreter | — | decoder, internal form, validator, interpreter; the MVP core suite green; every Wasm 3.0 gate present with its default a recorded decision | **done**, at `v0.4.0` |
| **v1**: threads + safepoints | §§2–5 | OS-thread spawn, futex wait/notify, engine-native stop-the-world, the §4 boundary memory model and its litmus battery | **done**, closed with `v0.18.0`. Engine mechanism and battery built. Guest-started threads reach the public `wasip1` paths since `v0.12.0`, and a component's own spawn door since `v0.15.0`, behind the default-off `gate:cm-shared-memory`. Since `v0.18.0` a host joins, fault-checks, stops, resumes and closes the threads a `wasip1` guest starts, and a core `Instance` has the same lifecycle; host-started threads and embedder host functions are not built, by Scott's ruling on #657. **`v0.18.0` discharged its closing conditions**, and its milestone, `v1 threads + safepoints`, is closed. |
| **v2**: stack switching | §7 | growable continuation stacks (a `morestack` analog), walkable at a safepoint for a guest GC | **current phase**, since 2026-12-04 on Scott's word. **Its engine half is built, internal only, in `v0.19.0`**: the stack-switching proposal decodes, validates, reads as text and runs behind `gate:stack-switching`, which is off by default and has no public door, and its own suite is green on its lane. Contract §7 S-1, S-2 and S-3 are witnessed behind the gate, and §10.5 is resolved (ADR 0165). Wasm calls no longer recurse on the Go stack (ADR 0162), which is on by default. What reach a consumer needs, and the Phase 4 fork's half, are the next v2 milestone's, which no plan schedules yet. |
| **v3**: component model + WASI 0.3 | §6 | batch readiness (`poll_ready`), guest-pulled readiness, a host-owned event loop shared across component instances | the component model and async ABI are on by default. Since `v0.14.0`, WASI 0.3 is served to a component. Since `v0.15.0`, R-1 is amended so that `waitable-set.wait` and `.poll` discharge `poll_ready`, its cross-agent wake is built, and WASI 0.3 across more than one thread is built behind `gate:cm-shared-memory`, off by default. Since `v0.16.0`, `wasi:filesystem`, `wasi:http` outgoing and incoming, and UDP are served, and R-5 gains an append: a host's call of a component export is a call, not a delivery of readiness. Since `v0.17.0`, serving makes every instance from one loaded form, costs less per request, and lets an instance hold more than one request up to a ceiling whose default is one. Since `v0.18.0`, contract §10.4 is resolved: H-3's guest-visible cancel, its MAY, is the Component Model's own `subtask.cancel`, which the contract calls v3's. |

Engine releases are `0.x` minors, each mapped to a milestone. `1.0.0` is reserved and is not on this page.

## Next: not yet planned

No milestone after `v0.19.0` exists on the tracker. `v0.19.0` was cut on 2026-12-09
([#1564](https://github.com/scttfrdmn/burroughs/issues/1564)), and its plan
([#1517](https://github.com/scttfrdmn/burroughs/issues/1517)) is shut. Its
[milestone](https://github.com/scttfrdmn/burroughs/milestone/18) closes with the release issue once this site serves
the release. This page will name the next milestone when one is scheduled. Stack switching's public reach, the Phase
4 fork's half of v2, and a compiler are on no release milestone. The fork's half has had a read-only recon,
G1 ([#1533](https://github.com/scttfrdmn/burroughs/issues/1533)), as input to the next v2 milestone's plan. The
rulings of 2026-11-24 on `v0.16.0`'s plan stand: CM 0.3.1 is deferred *"to its own milestone once a Go guest needs
one of its features"*, and whether `gate:cm-shared-memory` ever defaults on is left open, so until Scott decides, no
flip is proposed.

## Done in v0.19.0: v2's engine half

`v0.19.0` (2026-12-09) is the engine's half of contract §7, on the plan
[#1517](https://github.com/scttfrdmn/burroughs/issues/1517) and Scott's rulings of 2026-12-05: the engine first, with
a WAT guest as the release witness, and the gate internal only. No gate flips.

- **The frame stack** (F1 to F4, [#1521](https://github.com/scttfrdmn/burroughs/issues/1521) to
  [#1524](https://github.com/scttfrdmn/burroughs/issues/1524); ADR 0162, on Scott's stamp on
  [#1520](https://github.com/scttfrdmn/burroughs/issues/1520)): every Wasm frame is a record on its stack, and Wasm
  calls no longer recurse on the Go stack. It is on by default, and what a guest observes is unchanged.
- **`gate:stack-switching`** (D1, [#1525](https://github.com/scttfrdmn/burroughs/issues/1525), ADR 0163): the proposal
  decodes, validates and reads as text, off by default and internal only. Its lane runs the proposal's own four files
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

It adds no public API: no file in the root package changed but a test, and the gate has no environment variable and
no public `Feature`. Public reach is decided when a consumer, the fork, needs it (ruling 2). Its known limits, among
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
exception handling each have open work (#95; #172, #262). Stack switching's gate is internal only, and its own suite
is green on its lane, which is its acceptance condition and not its flip. The
conformance harness runs a per-gate lane for each default-off gate, measuring what turning that gate on alone would
change (stack switching's lane is off the board: the proposal's own four files, with GC and exception handling on
beside it), and the forecasts for the six original flips are on [#1131](https://github.com/scttfrdmn/burroughs/issues/1131).
Four of the six flipped in `v0.12.0`, each its own stamped event with a stated rollback (`BURROUGHS_<GATE>=0`), and
each listed in `CHANGELOG.md` under **Added** with its `gate:` name. **Of the 182 vectors that need two or more gates
at once, none was answered by those four alone**: each also needs EH or GC.

Turning a gate on by default and adding a public `Feature` to request it are separate things. No `Feature` is decided
for GC or exception handling. For stack switching, Scott's ruling 2 on #1517 decided against an environment variable
and a public `Feature` for `v0.19.0`, and public reach is decided when a consumer, the fork, needs it.

## Later

- **The rest of WASI 0.3** (v3): what contract §6 asks beyond what `v0.19.0` serves. What `v0.19.0` names as not yet
  reached includes a host-to-host stream copy, so a served response can be a body the host produced
  ([#1386](https://github.com/scttfrdmn/burroughs/issues/1386)). The Phase 4 fork's streaming and trailers, which
  `v0.16.0` named as not built, are built as its row F14, and `v0.17.0`'s C5 reads them. CM 0.3.1 is deferred
  (above). The contract's open component-model questions include §10.2 (implement the canonical ABI in-house, or
  interoperate with wasm-tools/jco) and §10.6 (`GOOS=wasip3` ABI negotiation: which clauses become reference host
  requirements in an eventual Go port proposal).
- **The rest of stack switching** (v2): `v0.19.0` built the engine's half of contract §7 behind an internal gate
  (above), and §10.5 is resolved. What reach a consumer needs, and the Phase 4 fork's half, are the next v2
  milestone's, and neither is scheduled. (Named a `v0.17.0` candidate by ruling 1 on #1370, stack switching was left
  out of `v0.17.0` by Scott's direction on #1422.)
- **More component value kinds**: the component value surface grows when a guest needs a kind (ADR 0085's
  guest-driven rule). No specific next kind is scheduled.
- **Preview 1 retirement**: `WASIP1Config` is described as an on-ramp, to be retired once a Go toolchain that emits
  WASI 0.3 is usable (#688, now closed, was the recon of that condition).

## Not on the roadmap

- A compiler or JIT.
- Browser embedding (contract §1).
- Production hardening against hostile modules, for contract v0.1 (§1.4).
