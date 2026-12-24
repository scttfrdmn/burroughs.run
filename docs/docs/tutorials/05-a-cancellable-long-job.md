---
wip: true
---

# Tutorial 5: a cancellable long job

*The code is this site's `examples/longjob/` (`guest/`, `host/`, `output.txt`). CI builds the guest with the stock Go
toolchain (the site pins go1.27.3), runs the host with `go run .` against the latest Burroughs release, and fails if
what it prints on standard output differs from what is shown here.*

Some programs cannot be made responsive on one thread. A long computation runs, and while it runs, the program around
it still has to print progress, notice a deadline, answer Ctrl-C, and stop the computation cleanly when asked. On one
thread, those things happen only when the computation lets them. Here the computation is a WebAssembly guest, and the
Go program that embeds it stays responsive the whole time: the guest runs on a goroutine of its own, and the engine
can stop it from outside.

## 1. The guest

`guest/main.go` counts the primes below 100,000,000 by trial division, in 1000 blocks, and prints a line after each
block:

```go title="examples/longjob/guest/main.go"
--8<-- "examples/longjob/guest/main.go"
```

Build it with the stock toolchain, as [tutorial 2](02-wasip1-go-program.md)'s guest is built:

``` { .console .fragment }
$ cd guest
$ GOOS=wasip1 GOARCH=wasm go build -o ../guest.wasm .
```

(CI runs exactly this build, and the site does not commit the binary.)

### Why not a timer inside the guest?

The guest cannot cancel itself. A stock Go `wasip1` program runs on one thread, and on wasm, Go's runtime has nothing
that interrupts a running goroutine. It has no system monitor (`haveSysmon = GOARCH != "wasm"`, in `runtime/proc.go`)
and no asynchronous preemption (`preemptMSupported = false`, in `runtime/os_wasm.go`, where `preemptM`'s body is the
comment *"No threads, so nothing to do."*). So a goroutine in the guest that waits on a timer runs only when the
computation yields. Observed at `v0.24.0`: a variant of this guest, with a goroutine that sleeps 100 ms and then calls
`os.Exit(3)`, computed six blocks, wrote a line after five of them, and exited 0. That goroutine never ran.

So the deadline has to be enforced from outside the guest, by the host.

## 2. The host

`host/main.go`:

```go title="examples/longjob/host/main.go"
--8<-- "examples/longjob/host/main.go"
```

What each part does:

- **`Start`, not `Run`.** `WASIP1Config.Run` returns when `_start` does, so the goroutine that calls it belongs to the
  guest for as long as the job runs. `Start` decodes, validates and instantiates the guest as `Run` does, and returns
  once `_start` is running on a goroutine of its own, with a `*WASIP1Process` to reach it through. The process must be
  closed. ([`Start` and `WASIP1Process`](../embedding.md#start-and-wasip1process) has every method.)
- **Progress** arrives through `Stdout`, which can be any `io.Writer`. Here it is a channel, so each line the guest
  writes is handed to the main goroutine, which prints it. The engine calls a writer that can block, like this one,
  on a goroutine of its own, so `Close` can still end a guest that is waiting in a write (ADR 0158).
- **`Stop(time.Second)`** brings `_start` to a safepoint within that deadline and holds it there (contract §3 SP-1).
  It returns `nil` once no call is executing guest code, and `ErrStopDeadline` if the deadline passed first. **On
  either outcome the job is stopped and `Resume` is owed.** The host stops the job just after block 1's line, while
  block 2 is being computed, and no line arrives during the 300 ms it then waits. **`Resume`** releases the job, and
  block 2's line follows.
- **The deadline and Ctrl-C share one context.** `signal.NotifyContext` cancels it on an interrupt, and
  `context.WithTimeoutCause` cancels it when the deadline passes: the `-deadline` flag, 1 s by default, counted from
  block 2's line. `context.Cause` says which of the two happened.
- **`Close` is the cancellation.** It ends `_start` at its next safepoint, waits for it under the engine's bound, and
  closes the run's directories (this run has none). If the bound passes first, it returns `ErrCloseIncomplete`, naming
  what was still running. After it, `Wait` answers `ErrTerminated`, because `Close` ended a `_start` that was running,
  and `Stop` answers `ErrClosed`.

## 3. Run it

From `examples/longjob/host/`, `go run .` prints:

```text title="examples/longjob/output.txt"
--8<-- "examples/longjob/output.txt"
```

Every line CI checks is one the host waits for. The blocks that finish during the deadline's second go to standard
error, because how many finish depends on the machine. Each error is printed in full: the sentinel's text comes first
(`burroughs: the call was ended by Close`, `burroughs: the instance is closed`), and the engine's own account follows
it.

To press Ctrl-C yourself, give the job a longer deadline. Observed at `v0.24.0`, with the interrupt sent after
block 3 (that block's line is on standard error):

``` { .console .fragment }
$ go run . -deadline=1h
Start returned: the job runs on a goroutine of its own
job: counting the primes below 100000000, in 1000 blocks
job: block 1 of 1000: 9592 primes below 100000
Stop: the job is held at a safepoint
while stopped: no progress for 300ms
Resume: the job goes on
job: block 2 of 1000: 17984 primes below 200000
the job has 1h0m0s more; Ctrl-C cancels it sooner
job: block 3 of 1000: 25997 primes below 300000
stopped watching: interrupt signal received
Close: <nil>
```

The rest is the same as above.

## Why the host stays responsive

The host relies on one property of Go and one of the engine:

- **The guest runs beside the host, not in its place.** `Start` returns while `_start` runs on its own goroutine, so
  the host's main goroutine carries on: it prints, and it waits on a channel, a timer and a signal. The Go scheduler
  runs the two goroutines as it runs any others. The output above is the same with the host at `GOMAXPROCS=1`
  (observed at `v0.24.0`).
- **The engine stops the guest from outside.** Contract §3 SP-1 makes preemption **engine-native**: safepoint checks at
  loop back-edges and call sites, so that a host's stop request brings every guest thread to a safepoint within a
  bounded interval. *"The guest runtime MUST NOT need to self-instrument its own code generation to be stoppable."*
  That is why a guest that checks nothing can be stopped. Shutdown is §2 T-5.4: it ends a thread that is
  executing guest code at its next safepoint, and waits, *"so that no guest instruction of the instance executes after
  shutdown returns."* A thread parked in a blocking host call, such as a write to a `Stdout` that does not accept, is
  ended by §5 H-3's cancellation instead, which `WASIP1Process.Close` meets.

## What to take from it

- **`Run` is `Start`, `Wait` and `Close`, in that order,** except that a trap in a thread the guest started ends
  `Run`. Use `Start` when the host has anything else to do while the guest runs.
- **Cancellation is `Close`, and it is terminal.** Neither `Start` nor `Run` takes a `context.Context`. The context
  belongs to the host, and its `Done` is where the host calls `Close`, as here.
- **`Stop` is a pause, not a cancellation.** A stopped job keeps its memory and its place, and `Resume` continues it.
  A second `Stop` before a `Resume` is `ErrStopInProgress`.
- **`ErrTerminated` and `ErrClosed` are one state apart.** `Wait` answers `ErrTerminated` for a `_start` that `Close`
  ended while it ran, and `ErrClosed` for one that `Close` came before.
- **The guest needs nothing from the engine's side of the line.** It is built by stock Go and checks nothing. A guest
  built by the project's Go fork, whose threads are real, is stopped and closed through the same handle, every thread
  at once ([`Start` and `WASIP1Process`](../embedding.md#start-and-wasip1process)).
