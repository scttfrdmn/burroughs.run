---
date: 2026-12-11
slug: goroutines-on-continuations
description: "`v0.19.0` and `v0.20.0`: v2's stack switching, what a frame record cost, and a fork-built Go program parking its goroutines through `switch`"
categories: [Building Burroughs]
written: 2026-12-22
---

# 14. Goroutines on continuations

*Drafted 2026-12-22 from the `v0.19.0` and `v0.20.0` tags, their `CHANGELOG.md` blocks, ADRs 0162 to 0168, and the issues they cite. Issue states are as read on that day and will move. Corrections welcome.*

Post 10 listed contract §7 as not started: `binary.Features` had *"no stack-switching field"*, and the v2 milestone held one issue, #14. Scott moved the phase line to v2 on 2026-12-04 (ADR 0161). A week later, `v0.20.0` ran a Go program built by the Phase 4 fork whose goroutines park through the proposal's `switch`, across agents, printing stock Go's stdout byte for byte.

`v0.19.0` (2026-12-09) built the engine half, and `v0.20.0` (2026-12-11) gave it a consumer. Neither flipped a gate.

<!-- more -->

## The option v0 left open

Before `v0.19.0`, every Wasm call nested a Go call, and a frame's position lived in Go locals. §7 asks for continuations that grow (S-1), a switch with *"no host-call round trip"* (S-2), and stacks *"enumerable and walkable at a §3 stop"* (S-3). As ADR 0162 puts it, *"Go offers no walk of another goroutine's locals."*

The way out had been named in v0. When ADR 0026 built tail calls as a trampoline, it rejected an explicit frame stack *"for v0, and deliberately not foreclosed"*, and named v2's continuations as the consumer that would force it. Scott's stamp read: *"the door is not closed, it is labeled."* ADR 0162 took the option on that trigger. Every Wasm frame became a record on its stack, and calls, returns and tail calls became turns of one frame loop.

The contract's note on S-1 says why it matters here: *"A stack-switching implementation with fixed-size continuations forces a goroutine model into overallocate-or-die."*

## What the record cost

ADR 0162 wrote its forecast before any figure existed, for four slices, F1 to F4, each A/B'd on janus against it. Among their benchmarks was `callbench`, the tree's first benchmark of a Wasm-to-Wasm call. It also pre-registered a fallback, option D: the root stack keeps recursing, and only continuations run the record loop.

F1 broke its forecast on both of its builds, and the repair still read Fib +6.87% per call and invokebench `Empty` +4.35%. Its records had no reader until F2 and nothing to pay for them until F3, so F1 alone was *"a transitional double cost"*. Scott ruled *"Judge F1–F3 together"*.

The first judged run broke `Empty` at **+10.73%**. Option D would not have answered that: it keeps F1's records on a recursing root, the state already measured breaking `Empty`. F3 had moved the stack every `Invoke` allocates from Go's 320 B size class to its 640 B class, and the old base padded to F3's size read +10.59%: *"The cost was the bytes an `Invoke` allocates."* The repair folded the root's record and frame struct into one allocation with its first label array, cutting `minLabels` from 16 to 14 so the block fits the array's old size class.

The second judged run:

- callbench's worst row: +0.27% per call;
- TailChain: −67.83% per call, at 0 allocations a call;
- ThrowAcross8: −38.52%;
- the Serve rows: −5% to −13%;
- `Empty`: +2.37%, about 12 ns an `Invoke`, which Scott ruled the line's amended value.

The fallback was not taken. This is the one `v0.19.0` change an embedder runs: the Go stack under guest code no longer grows with Wasm call depth, and every lane reads what it read before that change.

## A test that waited for nothing

Re-running its neuters, F3 found grave #1545. `TestStopBringsATailCallLoopToASafepoint`, whose 60 s bound post 8 described being set from measurement, passed 10 of 10 on main with the poll it guards deleted. It called `Stop` before the guest's call was counted, and `Stop`'s predicate, `blocked == callers`, is true at zero callers with nothing running. The repaired test waits for `callers == 1`, and under the neuter it now fails 10 of 10. Its closing comment names the shape, which is the lesson of post 8's grave #1118: *"a witness reads its premise, it does not order it."*

## A continuation is a fiber

The plan had already rejected a goroutine per continuation, because every switch would be a scheduler handoff. ADR 0164 also set aside a copy of the records, whose cost grows with depth, *"which is exactly what S-2's checkable reading forbids."* It chose a fiber per continuation: the operands, labels, locals and records its frames use, exchanged with the agent's by one swap. One-shot is a generation compare-and-swap.

E1 to E3 ran the seven instructions, `switch` last. The proposal's own suite, off the 256-file board, went from 0 pass, 157 fail and 5 unsupported at its first reading to 159 pass and 0 fail. That is the gate's acceptance condition, not its flip. The gate stayed internal, because Scott had ruled that *"public reach is decided when a consumer (the fork) needs it."*

## A faster row that wasn't the code

Scott's stamp on #14 resolved §10.5: *"the maps are engine-maintained, and the record stack is the map."* The walk's A/B then broke on one row in the *faster* direction: NewToCompletion at depth 1000 read −3.59%, with fewer collections, and still −3.18% with code layout matched.

The ADR read that as a heap-goal effect and found a culprit. `leaveCall` removed a departed stack with `append`, which left it in the backing array and kept a depth-1000 fiber alive. `slices.Delete` fixed that, but the re-run still read −2.52%: at Go's 4 MB heap floor, a larger live heap does not raise the goal. A pacer trace showed the live heap the same to within 0.05% and the time outside the collector unchanged, and the ADR places the break in *"a second equilibrium of the pacer's feedback at a floor-sized heap."* The defect was real, and it was not the cause. Scott ruled *"proceed as recommended"*, and the figure is recorded as the collector's.

## One capability, and its consumer

ADR 0166 gives the gate one door: `FeatureStackSwitching`, on the `wasip1` path only ([CLI reference](../../docs/cli.md)). It opens GC and exception handling too, because a stack-switching module needs their reference types and tags. GC is one gate, so such a guest gets all of it. The component path refuses the capability by name (#1592).

ADR 0167 is the fork's half. Go's wasm backend switches goroutines by unwinding the Wasm stack and rebuilding it lazily, one frame per return. Under GOEXPERIMENT `burroughsswitch`, a goroutine parks through `switch` instead. The fork keeps `callerSave`, so no value is live in a local across a call and Go's GC needs nothing from S-3's walk. So its one named consumer, in its first form, does not need the walk, as G1's reading on #14 said three days before the walk's stamp. *"The walk becomes necessary when the backend stops treating calls as clobbering locals."*

Two forecasts moved. Before any figure existed, the plan's *"linear under unwind"* was corrected: the rebuild re-enters only the frames a goroutine returns through, so one parking again and again at one depth doesn't pay for it. And ADR 0167 forecast zero cross-agent switches at `GOMAXPROCS=1`, where K2 counted 16, because under `burroughsspawn` a GC cycle hands the one P between Ms.

## The thesis A/B

M1 compared arm S (`burroughsswitch`) with arm U (today's unwind) on janus, over ten interleaved rounds with a null arm. In ParkCycle, a goroutine descends d frames, parks, and returns through them:

| depth | U | S | S/U |
|---|---|---|---|
| 1 | 371.2 µs | 375.9 µs | 1.013 |
| 10 | 382.0 µs | 383.7 µs | 1.005 |
| 100 | 491.4 µs | 457.9 µs | 0.932 |
| 1000 | 1588.8 µs | 1193.7 µs | 0.751 |

In ParkSteady, a goroutine wakes and parks at one depth. It was flat in both arms, as forecast, and S was 1.8 to 3.1% slower there, which was not. ParkCycle crossed over as forecast, but one clause broke by 0.6%: U's per-frame slope was 1.491× S's, against a forecast of at least 1.5×. The park was not the cause, since parking through `switch` adds nothing per frame. S's *call* was: 5.9 to 7.6% dearer per frame on identical guest code (#1589).

The first ParkCycle run never parked at depth, because on one P a receive with a sender already waiting doesn't park. A count of `call_indirect`s caught it: 16 per op at depth 1 and at depth 1000, where an unwind should rebuild about 1000 frames. With the phase pinned, U makes 1017 per op at depth 1000, and S makes 8.

## The witness, and its cost

C8, the release witness, runs the committed fork-built program through `WASIP1Config.Run` with the capability. At `GOMAXPROCS=4` it prints stock Go's stdout, and the engine counts switches to continuations other agents suspended (14722 in one run). On one agent it counts none, and without the capability it is `ErrGated`.

On Windows' race job, the one CI lane that builds the Go-allocator fallback, the guest ran four agents for 284 s and 415 s before stopping at #1494's 128-page cap, and a neighbouring test's 60 s join timed out both times. The row is now left out there, and C8's closing comment draws the lesson: *"A triage row silences a failure's verdict, not its cost."*

## What was left

- A parked continuation is 6.53 KiB at depth 1, above its forecast band, because every label array its frames grew through stays live (#1583).
- The switch arm's extra call cost is not yet attributed between the continuation's stack and the module's GC declarations (#1589).
- The component path refuses the capability (#1592). The walk is internal, and #1598's ruling says why: *"A public walk waits for a consumer."* Its two named limits (#1559, #1563) are carried with it.
- arm64 is unmeasured throughout.

All five issues are open as of 2026-12-22. The core board read 63769 pass, 0 fail, 0 unsupported, 1368 gated and 0 unimplemented at both tags. On 2026-12-11, ruling on #1598, Scott counted S-3 as held by the engine-maintained map and moved the phase line to v3 (ADR 0168).
