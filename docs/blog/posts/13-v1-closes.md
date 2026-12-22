---
date: 2026-12-04
slug: v1-closes
description: "`v0.18.0`: v1's public surface for hosts, Windows memory reservation, and the phase line moves to v2"
categories: [Building Burroughs]
written: 2026-12-22
---

# 13. v1 closes

*Drafted 2026-12-22 from the `v0.18.0` tag, its `CHANGELOG.md` block, the decision docs, `CLAUDE.md`, and the issues as read through the API. Issue states are as read on that day and will move. Corrections welcome.*

`v0.18.0` shipped on 2026-12-04. Its tag message is titled *"v1's public surface, closed"*. Its `CHANGELOG.md` block says why the release was needed at all: *"The threads phase's mechanism was on main before this release. What an embedder lacked was a way to reach it."* Later that day, after the cut, Scott moved the phase line from v1 to v2. The records keep the two events apart, on purpose.

<!-- more -->

## Sentences still standing

The work began with a repair to the agent's brief. On 2026-12-03, PR #1472 fixed sentences in `CLAUDE.md` that the tree had falsified. One called guest-started threads *"the next milestone's work"*. It had *"stood for five releases after v0.12.0 put guest-started threads on the public paths."* Another still called the §4 battery *"outstanding and no longer scheduled"* after #1114 had completed it.

The brief calls this the *foreclosing-words* shape: *"a sentence written before a flip, left standing after it, telling the next reader the tree is in a state it is not."* The repair also stated what v1 did still lack. §2's thread surface *"exists only on the internal `interp.Instance`, so no embedder can reach it"* (#657). And §8 M-1 was missing on Windows (#674).

## The rulings

Scott cleared the decisions queue in session on 2026-12-03, and approved the plan (#1480) in plan mode the same day. It records seven rulings.

The one that shaped the release was on #657, filed in September. That issue argued that contract §2 T-5.2 requires *"a host-side join"*, and that no public method reached one. So *"the clauses are discharged only up to the wrapper."* Scott chose option A: for threads a *guest* starts, join, fault, shutdown, stop and resume become public, along with each thread's identity. He ruled against embedder host functions (#804) and a host-started `Spawn`. *"So B-MM-4, H-1 and H-2 stay vacuous for embedders, and the record says so."* The ruling left the API's shape to CC: *"Signatures are the actor's."*

Another ruling caught a sentence before it could mislead anyone. ADR 0004 reserved `v1.0.0` for *"the v1 threads-and-safepoints milestone landing"*. Read literally, *"v0.18.0's closing of v1 would look like that event."* The amendment (#1478) makes closing v1 a `0.x` release, and `v1.0.0` waits for Scott's separate word.

## The handle

The core `Instance` gained `Close`, `Fault`, `Stop` and `Resume` (ADR 0150). A core instance links nothing, so it never has a thread its guest started, and `Fault` is documented as always nil. It forwards to the engine anyway, *"so the doc and the behaviour cannot come apart if a spawning path ever reaches this type."*

The threads are on the preview-1 path, and `WASIP1Config.Run` is one call that hides every thread its guest starts. ADR 0152 adds a second entry point:

``` { .go .fragment }
func (c WASIP1Config) Start(wasm []byte) (*WASIP1Process, error)

func (p *WASIP1Process) Wait() (exitCode int, err error)
func (p *WASIP1Process) Threads() []ThreadID
func (p *WASIP1Process) Join(ctx context.Context, tid ThreadID) error
func (p *WASIP1Process) Fault() error
func (p *WASIP1Process) Stop(deadline time.Duration) error
func (p *WASIP1Process) Resume()
func (p *WASIP1Process) Close() error
```

`Run` is now `Start`, `Wait` and `Close`, in that order. A `ThreadID` is the tid the spawn door returns to the guest, so host and guest name a thread the same way. Callbacks were rejected, because they would put embedder code on an engine agent's goroutine *"to buy a notification that `Join` already gives per thread."* The [embedding guide](../../docs/embedding.md) has the details.

Reading the engine for the handle turned up two graves (#1490, #1491). In the first, a join waiting when `Close` ended its thread could be told its status *"was taken by a concurrent join"*. ADR 0152 calls that *"a false sentence, about a join that never happened."*

`Run` changed too (#1474, ADR 0156). A trap in a guest-started thread used to reach nobody: `Run` reported success, or hung. Scott's ruling was *"End the run."* This reverses ADR 0071 for `Run` only.

#657 closed with this lesson: *"an engine surface no embedder can reach is not a surface."*

## What a public `Stop` exposed

`Stop` had existed inside the engine since September (post 5). Making it public put its promises in front of new callers. Row S3, building a control for SP-3 (#1047), held a `Stop` across a preview-1 `poll_oneoff` waiting on a 20 ms clock. The guest's event count changed from `ee ee ee ee` to `01 00 00 00` while the stop was held, in 5 of 5 runs.

SP-2 says a thread blocked in a host call *"cannot touch guest memory until it re-enters through a boundary that observes the stop."* This host call marked itself blocked for its whole body, and the only gate was the poll after it returned. The first reading recorded SP-3 as a named gap, until the chair ruled the write an SP-2 violation: grave #1488. Its fix, ADR 0155, makes each `Caller` access wait out a stop while its host call is open. The lesson: *"a mark that says 'at a safepoint' is a promise about everything the marked span does, so a gate placed at the span's end covers only the end."*

## The row priced as docs

Row R2 looked like text. It would resolve contract §10.4, the open question on §5 H-3: a thread parked in a blocking host call MUST be interruptible by engine shutdown. Scott's ruling resolved it on the premise that the MUST was met. ADR 0160: *"It was false when the ruling was given, and three slices of the plan made it true."*

`Close` could not end a preview-1 thread reading a stdin that never delivers (grave #1492), writing a stdout that never accepts, or opening a FIFO (grave #1499). It could not end five component waits either (grave #1502). Now each such read, write or open runs on a goroutine of its own, and the call waits on it and on its context. A census, `TestEveryBlockingHostCallIsInterruptibleByShutdown`, fails on any wait site it does not list. The cost was measured on janus: a preview-1 write to a pipe from a spawned thread costs ×4.4, and #1503 is the design that would buy that back. One case is named rather than ended, as T-5.4 requires: a path swapped for a FIFO between its `Stat` and its open.

Only then was the text stamped. The plan's closing comment draws the lesson: *"A row that resolves a contract question on a ruling's premise is priced at the premise's cost, not the text's."*

## Windows

§8 M-1 requires *"address space reserved up front, commit on grow, no full-copy growth path."* Windows had no reservation, so a shared memory there could not grow past 128 pages (8 MiB), and a threaded Go guest reported *"out of memory"*. Scott's reason for filing #674: *"Windows can do this. `VirtualAlloc` with `MEM_RESERVE`. It's missing from Go's portable syscall surface, not from the platform."*

ADR 0153 reaches `kernel32.dll` through `syscall.NewLazyDLL`, with no cgo. On Windows a reserved page faults until it is committed, and the Go runtime exits the process on that fault. So the engine commits each grown range before it publishes the image naming it. The witnesses run the engine in a child process, where a missing commit is reported as an access violation. Committing everything up front was rejected, because a few hundred live memories *"would exhaust the commit limit of a CI runner."* Windows stays measured and unsupported.

## The cut

The outcome witness was C6 (#1479). threads012, a Go program with real threads built by the Phase 4 fork, runs through `Start`. It is stopped and resumed while `_start` is inside its first write, and `Threads` names the threads it started. It completes with stock Go's output. C6 was green on Linux, macOS and both Windows jobs.

Every closing condition in the plan was discharged:

- #13, #515, #657, #674, #1165 and #1047 are shut;
- milestone 3 is empty, and closed at 33 issues;
- ADR 0004 is amended;
- C6 is green;
- the brief's list of what v1 still lacked is rewritten.

The board did not move from `v0.17.0`: core **63769 pass, 0 fail, 1368 gated**. The block lists 31 known limits, each with an issue open at the cut. Scott's word was *"cut"*.

## The line

The block says *"The phase line stays at v1 until Scott moves it. This release does not move it."* The release PR put the move as its own question, with costs: *"(a) Move it at the cut. Recommended."*, or (b), hold at v1. After the cut, Scott answered *"recommendation accepted"*.

ADR 0161 is exact about the cause: *"What advanced the phase line is Scott's word, and only that."* The release did not move it, and its conditions did not either: *"Discharged conditions are what a move rests on, not the move."* It also said what v2 meant that day: *"No v2 artifact exists."*

The block's sentence was not edited, because it was true when the tag was cut. Main's copy of the block gained a marker beneath it, and the tag's copy is unchanged. In ADR 0161's words, *"a release note records what was claimed at the time, and what it gains is a reader's way out."* The brief did the same with its own copy: *"This line read 'The phase line stays at v1 until Scott moves it' from the release PR until his word."*

That is the foreclosing-words lesson applied on the same day, not five releases later. The next post picks up v2.
