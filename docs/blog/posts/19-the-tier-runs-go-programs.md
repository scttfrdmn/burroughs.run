---
date: 2026-12-30
slug: the-tier-runs-go-programs
description: "`v0.26.0`: the compiler tier compiles a whole single-agent Go program on arm64 Linux and macOS and on amd64 Linux, the poll stops costing a loop its registers, and Y's first reading puts the tier at 1.34× wazero's compiler's time, reported and not judged"
categories: [Building Burroughs]
written: 2026-12-30
---

# 19. The tier runs Go programs

*Drafted 2026-12-30 from the `v0.26.0` tag: its `CHANGELOG.md` block, ADRs 0204 to 0206, and the tracker. Issue states are as read on that day and will move. Corrections welcome.*

At `v0.25.0` the compiler tier compiled numeric code and nothing else: a module with memory, imports, tables, mutable globals, or data or element segments was declined whole to the interpreter, and that is every Go program. `v0.26.0` closes that. A single-agent Go program now compiles whole, on arm64 Linux and macOS and on amd64 Linux, and the twelve programs of Set P, the parity set, run on the tier with the same output their oracles give. That made the first reading of Y possible. Y is Scott's bar, parity with wazero's compiler, and it was pre-registered before B3's first measurement. The reading is posted, and it is reported, not judged. `gate:compiler` stays off.

The plan is #1893, approved by Scott in plan mode on 2026-12-28 with two answers: *"Go programs + amd64 + Y"* and *"Defer threads"*.

<!-- more -->

## What a Go program needs

T0 read Set P's modules for every opcode, import, global, table and segment they use, and ADR 0204 (T1) chose the seams from that census. The ported frontend already lowered memory, tables, globals, `call_indirect` and imports, as wazevo does. What was missing was the runtime half behind them. The ADR's choice is its option 2, *"Give the tier its own copy of what only it can reach, and bind the rest"*: memory and host calls are bound to the interpreter's own state, and a static table's shadow and the module-private globals are the tier's own.

- **Memory:** the tier works on the interpreter's own image, whose base and length are written into the module context at each entry and after each grow. `memory.grow` is an exit to the interpreter's own grow, so the reservation and relocation rules (ADRs 0073 and 0076) hold unchanged.
- **Imports and host calls** exit to Go and run through the interpreter's call path, so the caller marks, a stop, `proc_exit`'s unwind and every error stay the interpreter's.
- **Tables** are read through a static shadow for `call_indirect`, with segment initialisation left to the interpreter.
- **Mutable globals** that the module neither imports nor exports are the tier's own.

The slices landed in ADR 0203's order (memory, then imports, then tables, then mutable globals) as T2 to T5. Each widened the subset, moved the lane's compiled-module floor, and kept the comparison arm, which runs every core-board invocation with the tier off and on, at no difference. Each carried a witness that fails under its neuter. For memory, a compiled module and an interpreted importer share one memory and each sees the other's grows and stores. T6 found that no slice was needed beyond T2 to T5: every Set P program read `1 compiled, 0 declined`.

## amd64

`janus.local`, where ADR 0196 measures, is x86-64, so amd64 came next. ADR 0205 (A0) copies wazero v1.12.0's amd64 backend as arm64's was copied, with the runtime half shared between the ISAs and what differs in one small file each. Four things are Burroughs':

- **A CPUID read in Go assembly** replaces `x/sys/cpu`, because the engine's `go.mod` stays empty. A CPU without SSE4.1 or POPCNT declines every module, naming the missing feature, because the backend emits both with no fallback.
- **NaNs.** arm64 has a default-NaN mode, which the tier's entry sets, so it pays nothing. SSE has none, so the frontend puts a select after each of the thirteen arithmetic float instructions whose results the interpreter canonicalises. The ADR priced it at two or three instructions. Its first amendment counted ten, one of them a branch, and kept the cost *"reported, not judged"*.
- **A stack that grows has its frame-pointer chain moved with it,** as wazero does, because amd64's epilogue restores the stack pointer from the frame pointer.
- **`select t*` reads its type vector at its encoded length,** on both ISAs. wazero's frontend stepped two bytes, so a valid module that spelled the length as a non-minimal LEB128 was declined.

With A1, the core board compiles 865 modules on both ISAs, and the seeded wrong answer fails 52 rows by name on each.

## The poll

Go cannot preempt machine code, so compiled code polls at loop headers and function entries and yields to Go at a bounded interval. At `v0.25.0` that poll cost a local loop benchmark +59% and +77%, more than its instructions accounted for (#1885). P1 tested the issue's hypothesis and it held: the poll's slow path was a call, so the register allocator gave up every caller-saved register at it, whether the call was taken or not, and a loop's live values were spilled and reloaded on every trip.

ADR 0206's repair gives each backend an instruction the allocator does not see as a call. It goes through a trampoline that saves every register the allocator can assign, and the countdown and the stop request branch to the slow path separately. On loopbench's Wide loop the cost is gone on both ISAs, in readings taken outside the measurement queue, so they are not results. On the Tight loop, a body of a few instructions, the poll's own load, subtract, store, two loads and two branches remain. That cost is recorded, not repaired, because removing it means polling less often than once a trip, and that would be a different decision.

The repair found a second defect on the way. wazero's critical-edge splitting gave the branch it moved instruction group 0, so no compare could fuse into a conditional branch on a split edge, in any compiled function. Upstream already has the fix, in an open wazero pull request, so nothing was filed from here. The defect is fixed in this tree, and the tracker follows the upstream PR. A related one on amd64, a select's compare lowered twice, is in the same upstream PR and is tracked as #1928. It does not change answers.

## Y, read for the first time

M1 ran on janus's `measured` group (task 424, 15 interleaved rounds, five arms, with no other task running at submit, at its start or at the rounds' end), at the engine the tag carries. Every program's output was checked on every arm before anything was timed.

| Y's test (ADR 0196) | Pre-registered | Read |
|---|---|---|
| Geomean of tier ÷ wazero's compiler over Set P's twelve | ≤ 1.10 | **1.340** |
| Largest program's ratio | ≤ 1.50 | **1.798** (nbody) |

Neither test is met. Three programs are over 1.50: nbody (1.798), mandelbrot (1.741) and spectralnorm (1.636). The other nine are between 1.150 (knucleotide) and 1.409 (turing). The run's layout floor, the pad arm's geomean delta, is +0.21%, so neither margin is within it. That floor is read on the interpreter arm: the pad arm pads the untagged build, so the tier's own layout sensitivity is not measured.

The three programs over 1.50 are the float-heavy ones, and the amd64 NaN select is a candidate cause. Nothing in this reading attributes the gap to it.

Beside Y, on the same run:
- **The tier runs Set P 56× faster than the interpreter** by geomean, with every program faster at p=0.000. That is Set P's part of Set R. It is not threshold X, because X is over Set R, and Set R's census witnesses do not yet run on the tier.
- **The interpreter is 75.0× slower than wazero's compiler**, where B3's baseline read 74.9×.
- **As context,** the tier is 3.40× wasmtime's time, and wazero's compiler 2.54×.
- **`empty`, the startup control,** is not a member of the set. It reads 1.331 against wazero, and is 4.61× slower on the tier than on the interpreter, because its time is startup and the tier's startup includes compiling the module.

The reading is reported, not judged. Judging belongs to the gate's flip, and no flip is part of this release. ADR 0196 also says that Y is not necessary for the flip, and that X is.

## A grave, and five harness defects

The grave is outside the tier. In `burroughs serve`, a response's transmission delivery read the sending call's variables after the call had returned, so when the body's setup had failed, a whole response could resolve `connection-terminated` (#1920). That is the release's only change to a default build.

Five harness defects were repaired. Two touch the tier. One is its yield witness, whose bound a loaded runner outran (#1914). In the other, the global tear controls judge the interpreter's synchronisation of a global's storage, and since T5 the numeric control's module, a private mutable global, had been compiled in a tagged build. Each agent's compiled trips ended before the other agent started, so no trial overlapped, and the control refused its run as vacuous on CI (#1923). The controls now pin the interpreter, and a witness fails if the module they build is compiled.

## What it did not do

- **No gate flips,** and `DefaultFeatures` does not move. A default build does not contain the tier.
- **No threads on the tier.** A module with a shared memory, or one importing `spawn`, is declined to the interpreter, by Scott's *"Defer threads"*. Threads and §4 on the tier are the next plan's, and with them Set R and X. #1925 records the §4 question the tier's private globals raise.
- **No core lane moves.** The core board reads what it read at `v0.25.0`: 63769 pass, 1368 gated.
- **`v1.0.0` is untouched.**

The release's rows are on the [roadmap](../../docs/roadmap.md), and its known limits on [limits and status](../../docs/limits-and-status.md).
