---
date: 2026-12-28
slug: v5-opens
description: "`v0.25.0`: v5 opens with its method, its baselines, a form for the compiler tier and its first slice behind an off build tag, contract §10.1 resolved, and v4's remainder beside it"
categories: [Building Burroughs]
written: 2026-12-28
---

# 18. v5 opens

*Drafted 2026-12-28 from the `v0.25.0` tag: its `CHANGELOG.md` block, ADRs 0194 to 0203, the contract's §10, and the tracker. Issue states are as read on that day and will move. Corrections welcome.*

`v0.25.0` is the first release of v5, the compiler tier. Scott moved the phase line at the v0.25.0 plan's approval (#1845, in plan mode on 2026-12-22) with *"Move to v5 at approval"*, and ADR 0195 records it. Post 17 covered the plan's thread figures and the single-threaded gap. This post covers what the release does about that gap. It chooses a form for the tier, builds the tier's first slice behind a build tag that is off, and resolves the contract's §10.1. A fact pass before the tag found one grave, which was repaired before the cut.

<!-- more -->

## Two thresholds, fixed first

ADR 0194 had said only that the tier must beat the interpreter by a threshold *"pre-registered in the tier's first decision doc, before its first measurement."* That doc is ADR 0196, merged on 2026-12-23, seven hours before B3's first timing task started. It fixes two thresholds:

- **X,** ADR 0194's condition, on Set R: every program faster under the tier at benchstat's p < 0.05, with a geomean of at most 0.5 against the interpreter.
- **Y,** Scott's bar, against the engine he named (*"wazero's compiler, wasmtime as context"*), on Set P: a geomean of at most 1.10 against wazero's compiler, single-threaded, with no program above 1.50.

B3 then measured the interpreter at 74.9× slower than wazero's compiler on Set P's twelve programs, by geomean. Y therefore needs a tier about 68× faster than the interpreter. Neither threshold is judged in this release, because the tier has not been measured on either set.

## A form chosen from the gap

ADR 0202 (B4) starts from the record. *"No interpreter form in the record moves a figure by 2×"*: ADR 0002 measured four representations and dispatch forms, and their whole spread was under 2×, with the shipped form the fastest of them. A faster interpreter might reach X, but it cannot reach Y. Ahead-of-time translation from Wasm to Go source, go-notebook's codegen pattern, cannot load into a running engine, because Go's `plugin` package needs cgo, and the no-cgo rule stands. A single-pass compiler would likely meet X, the ADR judges, and is unlikely to meet Y.

The ADR chose option 5b: machine code from an SSA pipeline with register allocation, **ported** from wazero's wazevo, with the runtime half written here. Its reason: *"the pipeline is the part where an optimizing compiler's lead lives, and it is the part least specific to Burroughs."* The runtime half is where Burroughs differs: entry through Go assembly onto a stack the collector never sees, an exit for every host call, trap and growth, and a **yield**. Go cannot preempt machine code, so compiled code polls at loop headers and function entries and leaves to Go at a bounded interval. Without the poll, *"one agent in a call-free loop would stall every collection."* wazevo's runtime half *"was not built for agents, and the port does not inherit it."*

Go assembly is admitted by Scott's plan-mode answer, *"Yes, assembly allowed, no cgo"*. The engine's `go.mod` stays empty, so the port replaces wazero's use of `golang.org/x/sys`.

## §10.1, resolved

Value representation and dispatch had been open in the contract since its first commit, on 2026-07-30. ADR 0202 proposed text for it and held it for Scott. On 2026-12-27 he approved a recommendation to sign it off with three amendments (#1851): the tier *"generates machine code for amd64 and arm64"*, since only arm64 is built; the interpreter runs *"every module the tier declines"*; and the pipeline is *"ported from wazero's"*. In the contract, the PR (#1890) changed only that item. All seven of §10's items now read resolved. The contract stays v0.1, and no normative text in §§0–9 changed.

## The first slice

ADR 0203 (B5) makes `gate:compiler` a build tag, `burroughs_compiler`, so a default build does not contain the tier at all. The tier either compiles a module whole or declines it whole to the interpreter, and each decline's reason is counted by name. The first slice compiles a module of numeric code with no memory, imports, tables, mutable globals, or data or element segments, and only on arm64, Linux and macOS. On amd64 it declines every module.

Its lane, `make test-compiler`, runs the tree under the tag. On the core board, 654 modules compile and 1635 are declined, the largest reasons being memory (745), table (266) and import (215). The compiled count is a floor, the 31st board bound, so a tier that silently declined everything would fail the lane rather than pass it. Its comparison arm runs all 56864 of the core board's invocations with the tier off and on, and none differ.

The first slice found two things worth recording:

- **NaN payloads.** On the comparison arm's first run, 1381 invocations answered differently. Every one was a NaN result's payload, which the rows accept, but the interpreter canonicalises arithmetic NaNs and arm64 propagates the hardware's payload. The repair sets the FPCR's default-NaN bit at entry and restores the caller's FPCR on every return to Go, *"because the FPCR is per thread and a goroutine can move between threads at any exit."* After the repair, the arm finds no difference.
- **The neuter's choice.** The lane's seeded wrong answer was first `i32.add`'s sum plus one. That hung the board: a loop in `float_exprs.wast` counts down by adding -1, and with the seeded wrong answer the counter never moved, so the lane failed by timeout and named no row. The seeded wrong answer is now `i32.mul`'s product plus one, which fails 25 rows and names each one. *"A wrong answer that can make a loop run forever is a poor neuter for a lane that names rows."*

The poll costs more than its instructions account for, +59% and +77% on a local loop benchmark. They were taken on the development machine, outside the lab's measurement queue, so the ADR records that they are not results, and the cost is filed as #1885.

## A grave the fact pass found

The release block was read before the tag by an independent agent, checking it against the tree, the issues and the board logs. It found that a component over a 64-bit memory, valid by the specification, was being refused as invalid (grave #1887). A4's utf16 work had moved two rows of `values/transcode-memory64.wast` from a decline onto a realloc check that assumed 32-bit pointers. The lane counted them as two fewer unsupported and two more fails in the files upstream's `nyi.txt` excludes. Fails in excluded files have no bound, so nothing went red, and the slice's report read the fall as progress.

#1889 repaired it before the cut: such a canon is now declined by name, and building 64-bit pointers is #1888. The closing lesson: *"a row that moves into an excluded bucket is a move nothing reviews."* What caught it: *"an independent read of the release note, before the tag."*

## v4's remainder, beside it

- **The open queue was read against main** (A0, #1844): 30 issues shut, each naming what overtook it, and 100 kept with fresh triggers.
- **A preview-1 read checks every guest buffer before it reads** (A1, ADR 0197). Before, a guest's iovec length sized a host allocation, up to 4 GiB a call (grave #1498).
- **The component-model lane's three largest declines are built** (#1668, #1663, #1763), and its declined rows fall from 37 to 13.
- **#1831 is carried.** Two rows read an order that the reference allows and that wasmtime's scheduler does not make. The question went upstream as component-model#786, and the rows stay mapped `flaky` until it is answered. The plan's closing condition 2 is unmet for it alone.

## A browser, from outside

Scott's answer on the browser was *"Separate host, outside Burroughs"*, so §1's second non-goal stands, and nothing in the engine module runs in a browser. D1 mapped each of the threaded profile's 19 requirements to a browser primitive. D2 ran a fork-built threaded `wasip1` guest under a JavaScript shim, in Node and in headless Chrome, from its own repository. ADR 0200 (D3) records that a threaded Go program reaches a browser as a `wasip1` module in Workers, behind a data port, and that `GOOS=js` stays single-threaded.

## What it did not do

- **No gate flips,** and `DefaultFeatures` does not move. `gate:compiler` is new, off, and absent from a default build.
- **No 0196 figure.** Nothing has measured the tier against X or Y, and amd64 compiles nothing yet.
- **No core lane moves.** The core board reads what it read at `v0.24.0`: 63769 pass, 1368 gated.
- **`v1.0.0` is untouched.**

The release's rows are on the [roadmap](../../docs/roadmap.md), and its known limits on [limits and status](../../docs/limits-and-status.md).
