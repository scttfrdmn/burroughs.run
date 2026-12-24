---
date: 2026-12-24
slug: the-first-measured-thread-speedup
description: "After `v0.24.0`: threads are measured for throughput for the first time, 6.77× and 6.87× faster at GOMAXPROCS 8 than at 1, no faster on one host core, and the single-threaded gap v5 has to close"
categories: [Building Burroughs]
written: 2026-12-24
---

# 17. The first measured thread speedup

*Drafted 2026-12-24 from main after `v0.24.0`, in work no release carries yet: ADRs 0195, 0196, 0199 and 0201, the `[Unreleased]` block of `CHANGELOG.md`, the v0.25.0 plan (#1845), and the comments that posted the figures on #1850, #1853 and #1854. Issue states are as read on that day and will move. Corrections welcome.*

A Go program built by the Phase 4 fork has run on more than one OS thread under Burroughs since `v0.12.0` (post 11). What no record had shown was that the threads made a program faster. ADR 0199 opens on that: *"Threads have never been measured for throughput."* Until then, parallelism had been shown only at particular places: a rendezvous inside one program (threads012's, #1448) and the engine's count of agents executing guest code at once. On 2026-12-24, two runs on janus, the project's x86-64 lab host, gave the first figures. Three of the Benchmarks Game's benchmarks ran 6.77× faster at GOMAXPROCS 8 than at 1, by geomean, and go-notebook's ensemble notebook ran 6.87× faster. Confined to one host core, neither ran faster at all.

<!-- more -->

## Why this figure, now

Scott approved the v0.25.0 plan, #1845, in plan mode on 2026-12-22. It quotes his inputs from that day's session, among them the project's purpose: *"the whole point of this project was to bring multi-threaded capability to projects like go-notebook"*. go-notebook is his reactive notebook, *"where the notebook is an ordinary Go package. A cell is a function"* (its repository's description). Its engine fans out the sibling cells on one level of a notebook's graph onto goroutines, and on a single-threaded Wasm port those goroutines take turns on one thread.

At the approval he also moved the phase line: *"Move to v5 at approval"*. ADR 0195 records that the project is in v5, a compiler tier. Track C of the plan measures threads for throughput, and the plan's closing condition 5 reads: *"The first thread-scaling figure is recorded, with its reached-witness and its neuter, on a reference program, and on a go-notebook notebook if C2's prerequisite holds."*

## C1: three benchmarks, written here

The plan's row asked for the Game's programs built by the fork and run at GOMAXPROCS 1, 2, 4 and 8, on one artifact. ADR 0199 read the Game's 27 Go programs for the seven benchmarks in the set and found that *"the Game's parallel Go programs choose their own parallelism."* Each one sets `GOMAXPROCS` itself, has no fan-out, or has a shape ADR 0196's anti-pass list excludes from measurement (allocation- or map-bound, or shaped by its I/O). A program that sizes itself by `NumCPU()` would run at one width everywhere, since on the fork's `wasip1` build `NumCPU()` reports 2, *"whatever the host has."* A fork-built module of the Game's source would also have to be committed, because no runner has the fork, and that would commit upstream material. So the module is written here, which departs from the row's words, and the ADR says so.

`c1threads.wasm` computes mandelbrot, spectral-norm and fannkuch-redux in the Game's output format. At the Game's test sizes its output is byte-identical to the Game's expected files, natively and on the engine. Eight workers take chunks from one atomic counter, whatever the width, and a chunk allocates nothing and calls nothing, so it keeps its P from entry to exit. The width comes from the `GOMAXPROCS` environment variable, passed with `burroughs run --env`.

Two instruments judge the run:

- **The reached-witness** is a high-water count of chunks in flight, taken at chunk entry. Two chunks in flight at once are *"two Ms inside guest code over overlapping intervals: §2's threads, reached."* The ADR is careful about what that does not show: *"That shows concurrency, not that two host cores ran at once. A host can time-slice two OS threads on one core, so the speedup is the claim about cores, and a neuter is needed for it, not only for the count."*
- **The neuter for the speedup** is `pin8`: the same module at GOMAXPROCS 8, with the host process confined to one core by `taskset -c 0`. Its reading was stated before the run: *"no program runs faster than at width 1 at benchstat's p < 0.05."*

The run was task 399 in janus's `measured` group: 10 interleaved, rotated rounds, with every output checked against stock Go's before anything was timed.

| benchmark (size) | GOMAXPROCS 1 | 2 | 4 | 8 | 8 on one core |
|---|---:|---:|---:|---:|---:|
| mandelbrot (1000) | 26.51 s | 1.90× | 3.69× | 6.92× | 1.45% slower |
| spectral-norm (700) | 17.275 s | 1.88× | 3.60× | 6.50× | 3.04% slower |
| fannkuch-redux (9) | 24.54 s | 1.90× | 3.68× | 6.89× | 1.53% slower |
| geomean | 22.40 s | 1.90× | 3.66× | 6.77× | 2.01% slower |

Every comparison is p=0.000 at n=10, with spreads of 1% or less. Every one of the 150 timed runs read a mark equal to its width, and the pin8 runs read 8: eight chunks in flight on one core, and slower than width 1. The forecast held, so the figure is recorded as the cores' speedup. No threshold was set in advance, so it is *"recorded and not judged."*

## C2: go-notebook's ensemble

go-notebook's own session did its half (scttfrdmn/go-notebook#259): a `wasip1` build target, a stats line whose `peakInFlight` is the most cells in flight at once, and an `ensemble` notebook of eight Gray-Scott regimes as eight sibling cells on one level, so one wave fans out eight ways. Every product in its kernel is wrapped in `float64()`, which forbids fused multiply-add, so its native and `wasip1` outputs are bit-identical. With the wrappers stripped, they differed in 9 of 10 cells.

The fork could compile the notebook, but go-notebook's CLI could not analyse it with the fork's go1.28 development standard library (*"120 load errors"*). So the CLI and its analysis run on stock go1.27.3, and a shim sends only the compile to the fork. The committed module's oracle is the notebook's native build, whose `--json` output is committed at 10 and 300 steps.

**The witness's finding is the one to keep.** ADR 0201 ran C1's serialising neuter, an engine that lets one agent execute at a time (never committed), against the notebook's in-tree witness. Every row passed, with native's output. At width 4 `peakInFlight` read 3, and the row took 3.06 s against width 1's 3.11 s. A cell allocates, and in the ADR's words, *"A collection's stop-the-world parks the M running a cell mid-cell, and the slot passes to an M that starts another."* So *"cells were in flight at once, and no two ran at once."* C1's witness fails under the same neuter, because its chunks do not allocate. For the notebook, a count of cells in flight is concurrency, and only the speedup, with pin8 beside it, is a claim about cores.

Task 400, 10 rounds at 300 steps:

| GOMAXPROCS | seconds | against GOMAXPROCS 1 |
|---|---:|---:|
| 1 | 135.46 | |
| 2 | 71.66 | 1.89× |
| 4 | 37.07 | 3.65× |
| 8 | 19.72 | 6.87× |
| 8, on one core | 138.3 | 2.13% slower |

Every comparison is p=0.000 at n=10. `peakInFlight` equalled the width on all 50 timed runs and read 8 under pin8. The comment that posted it reads the two runs side by side: *"A real Go program the phase serves, with cells that allocate, scales as the purpose-built chunks do."*

## What the figures do not say

- **They are about two shapes.** C1's chunks neither allocate nor yield, and ADR 0199 says its figure *"says nothing about allocation-heavy or I/O-heavy programs."* C2's is *"eight compute-bound sibling cells on one level"*, and says nothing about a notebook whose levels are narrow, or whose cells allocate heavily.
- **They are not the Game's numbers.** The programs are written here, so ADR 0199 says the figure is not comparable to the Game's published Go numbers, *"and is never quoted as one."*
- **No other engine is an arm.** Neither wazero nor wasmtime serves the fork's `"burroughs" "spawn"` import, so neither can run C1's module, and C2's is built the same way.
- **They come from one host.** janus is Linux x86-64, an i9-9960X, and only the measuring task was running at its start and at its rounds' end.

## The other half: one thread is still slow

Threads scale, and a single thread is slow. B3 (#1850, task 398, 12 rounds) timed the interpreter against wazero v1.12.0's compiler and wasmtime 49.0.3 on ADR 0196's Set P: the seven Game benchmarks, four standard-library test binaries and go-notebook's `turing`, each a stock-built single-threaded `wasip1` module. **By geomean the interpreter is 74.9× slower than wazero's compiler and 190× slower than wasmtime's.** By program, against wazero, it runs from 41.9× (turing) to 117.3× (fannkuch-redux). Only startup favours it over wazero: an empty `main` takes 0.159 s, against wazero's 0.549 s, which includes compiling the module.

That gap is v5's work. Scott's bar, given in session on 2026-12-22, is *"I would desire matching existing engines (single threaded) for now, if we do better, great"*, and his plan-mode answer names the engine: *"wazero's compiler, wasmtime as context."* ADR 0196 turned it into a threshold before B3 ran: a Set P geomean of the tier's time over wazero's of at most 1.10, with no program above 1.50. From B3's baseline, the tier must be about 68× faster than the interpreter on Set P. wasmtime is Cranelift, whose parity contract §1 rules out as a goal, so it is context, and no threshold reads it.

The tier's form is B4's decision doc. As read on 2026-12-24, ADR 0202 is on an open PR (#1882), not merged: machine code from an SSA pipeline ported from wazero's, on amd64 and arm64, with every other platform running the interpreter. §10.1's contract text stays held for Scott's sign-off.

## What it did not do

- **No release.** C1's and C2's figures are on main, in ADRs 0199 and 0201 and in `[Unreleased]`. B3's are on #1850.
  `v0.24.0` is the current release.
- **No gate flips,** and nothing of the compiler tier is built.
- **No threshold judged these figures.** C1 and C2 recorded the first thread-scaling figure. Whether closing condition 5 is met is read at the cut.

The site's new [tutorial 5](../../docs/tutorials/05-a-cancellable-long-job.md) shows a related property, with a guest from stock Go: a host that starts a long job with `WASIP1Config.Start` stays responsive while the job runs, and stops or ends it at a deadline.
