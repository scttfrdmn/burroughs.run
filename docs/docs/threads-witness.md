---
wip: true
---

# The v0.12.0 threads witness

*Written against `v0.26.0`, about the witness that shipped in `v0.12.0`. Its claim is unchanged, and so are its test
and its guest, which none of `v0.18.0`, `v0.19.0`, `v0.20.0`, `v0.21.0`, `v0.22.0`, `v0.23.0`, `v0.24.0`, `v0.25.0`
and `v0.26.0` touched. `v0.17.0` repaired how it is shown
([#1448](https://github.com/scttfrdmn/burroughs/issues/1448)): its guest, rebuilt by the fork at `1b80399`, now meets
at a rendezvous first, and the test asserts the guest's parallelism there and at the engine's exact high-water mark
of agents executing guest code, where it had sampled a gauge every 200 µs. **`v0.18.0`'s own witness, C6
([#1479](https://github.com/scttfrdmn/burroughs/issues/1479)), runs this witness's guest**, threads012, through
`WASIP1Config.Start`'s handle
([`c6_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.18.0/c6_test.go)): it is stopped and resumed while
`_start` is inside its first write, the threads it started are named, and it completes with stock Go's output. C6 is
not described further on this page. `v0.20.0`'s witness, C8 ([#1579](https://github.com/scttfrdmn/burroughs/issues/1579)),
does not run this guest either: it runs another fork-built Go program, committed under
`internal/wasi/testdata/goswitch020/`, whose goroutines park through stack switching across agents.
`v0.24.0`'s witnesses for contract §2's threaded requirements (ADR 0191), in `internal/component/s2threads_test.go`,
run components the fork built for `GOOS=wasip3`, not this guest. `v0.25.0`'s thread-scaling witnesses (ADRs 0199
and 0201), in `internal/wasi/c1threads_test.go` and `internal/wasi/c2ensemble_test.go`, run two other fork-built
`wasip1` modules, `c1threads` and go-notebook's ensemble notebook, not this guest. `v0.26.0`'s, Set P on the compiler
tier, run single-agent programs built by stock Go, and the tier declines a module that imports `spawn`, such as this
guest, to the interpreter.
`v0.19.0`'s witness, C7 ([#1532](https://github.com/scttfrdmn/burroughs/issues/1532)), does not run this guest: it is
one WAT guest whose continuations are driven through the engine's internal API.
`v0.17.0`'s witness was C5
([#1430](https://github.com/scttfrdmn/burroughs/issues/1430)): a fork-built Go `net/http` service under `burroughs
serve --max-instance-tasks 8` that holds eight requests in one instance. `v0.16.0`'s was C4 ([#1380](https://github.com/scttfrdmn/burroughs/issues/1380)), a fork-built Go
`net/http` service served through `wasi:http` under `burroughs serve --dir`, `v0.15.0`'s was C3
([#1345](https://github.com/scttfrdmn/burroughs/issues/1345)), a fork-built Go program at GOMAXPROCS 4 running
inside a component on four agents at once, behind the default-off `gate:cm-shared-memory`, and `v0.14.0`'s was C2
([#1242](https://github.com/scttfrdmn/burroughs/issues/1242)), a fork-built single-threaded `net/http` server.
Every figure here comes from the witness test at `v0.26.0`,
[`internal/wasi/threads012_test.go`](https://github.com/scttfrdmn/burroughs/blob/v0.26.0/internal/wasi/threads012_test.go),
from its guest's source,
[`guest.go.txt`](https://github.com/scttfrdmn/burroughs/blob/v0.26.0/internal/wasi/testdata/threads012/guest.go.txt),
each the same as at `v0.17.0`, or from the `v0.17.0` block of the [changelog](https://github.com/scttfrdmn/burroughs/blob/v0.17.0/CHANGELOG.md).
A figure from `v0.12.0`'s test, [the same file at that
tag](https://github.com/scttfrdmn/burroughs/blob/v0.12.0/internal/wasi/threads012_test.go), says so.*

**The claim:** in `v0.12.0`, a fork-built Go program runs through `burroughs run` with `GOMAXPROCS > 1`, several
agents executing guest code at once on OS threads, and garbage collection across them.

The test is `TestAForkBuiltGoProgramRunsWithRealThreadsThroughThePublicPath`. It runs a committed Go program through
`Run`, the function behind both `WASIP1Config.Run` and `burroughs run` on a command, with nothing supplied beyond the
module.

## What the program computes

- It sets `GOMAXPROCS(4)` and starts **4 workers**. **Since `v0.17.0`, each first meets at a rendezvous:** it counts
  itself inside a spin that allocates nothing and yields nothing, and spins until **3** workers (the quorum) are
  inside at the same moment. A spinner gives up after 2^26 = 67,108,864 iterations, a hang guard rather than a
  measurement, and the program then prints `rendezvous NOT MET` and exits 1.
- Then each worker runs a **200,000-round** hash chain from its own seed, and main folds the four results into one
  64-bit digest.
- Alongside them it builds a ring of **50 nodes**, each with a finalizer and a checksum over its own fields and its
  successor's id. A goroutine rewrites nodes **600** times while main forces **8 collections**. Then main walks the
  ring and checks every checksum. Since `v0.17.0` this half starts only once every worker has left the rendezvous,
  since a stop-the-world requested mid-rendezvous could not stop the spinners.

Its stdout must be exactly:

``` { .text .fragment }
rendezvous met: 3 of 4 workers spinning at once
digest 194b925792819171
workers 4
gc VERIFIED nodes 50 finalized 0 collections 8
```

- **The first line is new in `v0.17.0`.** `v0.12.0`'s guest had no rendezvous, and its stdout was the three lines
  after it. Stock Go, natively, prints the same four lines from the same source.
- **The digest is recomputed with stock Go inside the test**, from the same chain function, so a wrong answer cannot
  agree with itself.
- **The GC line is fixed by construction:** every checksum verified, every node visited, and no finalizer run on a
  node that is still reachable.

## How "at once" is shown

Since `v0.17.0`, at two places, neither of them a timed sample:

- **The guest's rendezvous.** A spinner leaves its spin met only after reading 3 workers inside, itself among them,
  and on the fork nothing deschedules a goroutine in such a spin. So the first line says that 3 Ms were executing
  guest code at one instant. The quorum is 3 rather than 4 so that the Go runtime keeps one P to spare.
- **The engine's exact mark.** The engine keeps a high-water mark of agents executing guest code at once, raised at
  the four transitions of a caller mark under the lock each already holds, and the test reads it once. It must be at
  least 3, the rendezvous's quorum, and at most the peak of agents alive at once. The mark is internal, not API.

**What it replaced.** `v0.12.0`'s test sampled the engine's count of agents executing guest code **every 200 µs**,
kept the largest value, and required at least **3**. Its floor was set from a measurement on darwin/arm64
(2026-10-27), recorded in `v0.12.0`'s test:

| Build | Most agents executing at once | Runs |
|---|---|---|
| the witness, `GOMAXPROCS(4)` | 4 | 4 of 4 |
| the same source with `GOMAXPROCS(1)` | 2 | 4 of 4 |

macOS CI read 2 three times on 2026-11-30, once the engine had got faster, and the windows a sample can land in had
shrunk. That is why the sample was replaced by places. The peak count of **live** agents is logged too, but it
cannot discriminate: a Go runtime keeps OS threads for its own work, and `v0.12.0`'s `GOMAXPROCS(1)` build reached 3
live agents.

## The neuters, each watched failing

The first three were run for `v0.17.0`, on darwin/arm64. The door's was run on #1122, and the collection half's is
clause 3's own:

- **`GOMAXPROCS(1)`** (the same source, rebuilt and never committed): fails at the rendezvous, 3 of 3 runs, with
  *rendezvous NOT MET: at most 1 of 4 workers spinning at once*. The digest and the GC line still match, so the
  rendezvous measures parallelism, not the answer. The engine's mark read 2.
- **The engine serialising its agents** (a one-slot semaphore, never committed): fails at the rendezvous, 3 of 3
  runs. The engine's mark read 1 while 4 agents were alive at once, which the peak of live agents could not have
  told.
- **The mark's raise removed:** the rendezvous is met, and the witness fails at the mark.
- **The spawn door not served:** the module fails at link, with *unknown import: "burroughs" "spawn"*.
- **The garbage-collection half** has its own neuter in `TestClause3GCAcrossTwoAgents`: the fork built with
  stop-the-world disabled.

## What it does not show

- **The rendezvous is the workers' spins, not their hash chains.** It shows 3 of the 4 workers inside their spins at
  once, each on its own M. Each chain starts after its worker leaves the rendezvous, so it does **not** show that the
  four hash chains themselves overlapped. The engine's mark counts agents running any guest code, and a Go guest's
  runtime (its scheduler and collector) is guest code: a later suite found the sampled executing-agents gauge reading
  4 for a program whose workers return at once (#1172).
- **It needs the Phase 4 Go fork.** The guest is built with a modified Go toolchain that starts its threads through
  Burroughs' spawn import (`GOEXPERIMENT=burroughsspawn`). Stock Go's `wasip1` port is single-threaded. The fork is
  part of the experimental apparatus, with Burroughs and the [Go-runtime torture suite](https://github.com/scttfrdmn/burroughs/issues/406),
  and it is not published.
- **The witness doesn't pin its workers.** At `v0.12.0`, a guest that called `runtime.LockOSThread` and then needed
  another thread crashed on the fork, with *on a locked thread with no template thread*
  ([#1157](https://github.com/scttfrdmn/burroughs/issues/1157)). The fork's fix has since merged, and in `v0.13.0`
  the torture suite's `c4lock` is its witness. The guest was rebuilt for `v0.17.0` and still does not pin: it relies
  on `GOMAXPROCS` and spinning goroutines.
- **`burroughs run` itself is not under test here.** The test calls the function `burroughs run` calls. Running the
  committed guest through a `v0.26.0` CLI by hand, built from the tag with `go install`, prints the four lines above
  and exits 0 (observed on darwin/arm64 for this page, as with `v0.25.0`, `v0.24.0`, `v0.23.0`, `v0.22.0`, `v0.21.0`,
  `v0.20.0`, `v0.19.0`, `v0.18.0` and `v0.17.0` CLIs before it). That is an observation,
  not a test.
- **One platform measured the spin.** On darwin/arm64 the repaired witness passed 800 of 800 runs, plain and under
  `-race`, alone and beside a concurrent test run, and at `-cpu 1` and `-cpu 2`. The longest spin was 45,543
  iterations, at `-cpu 1`, against the bound's 67,108,864. CI's runners were not sampled. CI runs the witness on linux
  amd64, linux arm64 and macOS, and on the non-gating Windows lane. The `v0.12.0` claim names linux and darwin only.
