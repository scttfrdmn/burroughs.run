---
wip: true
---

# Tutorial 4: traps, refusals, gates and the environment switches

*The program is this site's `examples/refusals/` (`main.go`, the `.wat` sources and their assembled `.wasm`,
`output.txt`, `output-threads0.txt`), and the CLI transcripts are `examples/cli/`. CI runs all of them against the
latest Burroughs release, with the CLI built at that tag, and fails if any output differs from what is shown here.
`[exit N]` in a transcript is the exit status when it is not 0.*

Burroughs avoids returning one undifferentiated error. "Fix your module", "rebuild with that gate on" and "this
engine is incomplete" ask different people to do different things, so each has its own classification. This tutorial
builds one module per outcome and shows how each one is reported. [Concepts](../concepts.md#the-vocabulary-trap-refused-declined-unsupported-gated)
covers the vocabulary itself.

## The modules

| File | Contents | Expected outcome |
| --- | --- | --- |
| `malformed.wasm` | the bytes `not a wasm module` | malformed |
| `invalid.wat` | `(module (func (export "f") (result i32) i64.const 42))` | invalid: type mismatch |
| `gc.wat` | `(module (type $s (struct (field i32))))` | gated: GC is off |
| `eh.wat` | a function using `try_table` | gated: exception handling is off |
| `imports.wat` | imports `env.log` | unlinkable: the core path supplies no imports |
| `shared.wat` | a shared memory, `i32.atomic.rmw.add`, `memory.atomic.wait32` | runs: the threads grammar is on |

`shared.wat`:

```wat title="examples/refusals/shared.wat"
--8<-- "examples/refusals/shared.wat"
```

Assemble the `.wat` files with `wasm-tools parse X.wat -o X.wasm` (the site commits the assembled `.wasm` beside
each source).

## The program

```go title="examples/refusals/main.go"
--8<-- "examples/refusals/main.go"
```

## Output, default build

Run with `go run .` in `examples/refusals/`:

```text title="examples/refusals/output.txt"
--8<-- "examples/refusals/output.txt"
```

Notes on each line:

- **Malformed and invalid** carry the spec's own text, so you can match on `type mismatch` without Burroughs
  restating the spec's rules.
- **Gated** names the proposal. The module is well-formed, and a build with that gate on would run it. **The core
  path cannot turn GC or exception handling on.** Both are off by default, `Config` has no `Features`, and neither
  proposal has a `Feature` of its own, so through `Instantiate` this result is still final in `v0.23.0`. Since
  `v0.20.0` a `wasip1` guest gets both, only with stack switching, by naming `FeatureStackSwitching` (ADR 0166).
  Since `v0.21.0` a component whose core module uses either is refused as `ErrGated` too, where it matched no
  sentinel (grave [#1596](https://github.com/scttfrdmn/burroughs/issues/1596)).
  (Until `v0.12.0` this tutorial used a memory64 module and a
  tail-call module here. Both proposals are on by default now, so those modules are admitted, and the two that
  stay off took their place.)
- **Unlinkable**: the core `Instantiate` path has no way to supply imports, so the module is refused when it loads,
  before anything can trap on a missing function. If your module needs host functions, the only supported host
  imports are WASI preview 1 (`WASIP1Config.Run`) and the WASI 0.2 and 0.3 subsets for components.
- **`Strict: true` changed nothing here.** None of these modules declines. No module in the default feature set is
  currently known to produce a decline. `Strict` only matters once the validator meets a construct it has no rule
  for yet.
- **Shared memory runs**, because `gate:threads` is on by default. On this core path there is only ever one agent,
  though: `Instantiate` supplies no imports, so nothing here starts a second thread, and `memory.atomic.wait32` can
  only return 2 ("timed-out"), or 1 ("not-equal") if the value already differs. With no timeout it blocks for ever,
  which since `v0.14.0` no longer ends the process with Go's deadlock fatal
  ([#1303](https://github.com/scttfrdmn/burroughs/issues/1303)), and since `v0.18.0` ends when another goroutine
  calls `Instance.Close`: the call returns `ErrTerminated`. (A `wasip1` command can start its own threads,
  through the `"burroughs" "spawn"` import, since `v0.12.0`.)

## Traps

A trap is not a refusal: the module was accepted and ran, and the program then went wrong. It comes back from
`Call` (or `Run`) as a `*burroughs.Trap`, whose `Reason` is the spec's text:

```console title="examples/cli/transcripts/t4-trap.txt"
--8<-- "examples/cli/transcripts/t4-trap.txt"
```

A core instance is still callable after a trap. A component instance is **locked** by one: every later
`Component.Call` returns `ErrInstanceLocked` wrapping the trap ([tutorial 3](03-components.md)).

## The same modules through the CLI

```console title="examples/cli/transcripts/t4-cli.txt"
--8<-- "examples/cli/transcripts/t4-cli.txt"
```

## The environment switches

Each default-on gate has a rollback: set its variable to `0`. Any other value, or leaving it unset, keeps the
default. The variables are read when they are used, so they work for the CLI and for your own program alike.

| Variable | Gate | Default since |
| --- | --- | --- |
| `BURROUGHS_THREADS` | `gate:threads`: shared memories, the 0xFE atomics, wait/notify | v0.10.0 (ADR 0106) |
| `BURROUGHS_COMPONENTS` | `gate:components`: the component model | 2026-09-11 |
| `BURROUGHS_ASYNC` | `gate:async`: the async component ABI | 2026-09-18 |
| `BURROUGHS_CM_THREADS` | `gate:cm-threads`: component-model threads, phase 1 | 2026-10-17 (v0.8.0) |
| `BURROUGHS_EXTENDED_CONST` | `gate:extended-const`: arithmetic in constant expressions | v0.12.0 (ADR 0107) |
| `BURROUGHS_TAIL_CALL` | `gate:tail-call`: `return_call`, `return_call_indirect` | v0.12.0 (ADR 0108) |
| `BURROUGHS_MULTI_MEMORY` | `gate:multi-memory`: more than one memory, an explicit memory index | v0.12.0 (ADR 0109) |
| `BURROUGHS_MEMORY64` | `gate:memory64`: an `i64` index type on a memory or table | v0.12.0 (ADR 0110) |

SIMD and relaxed SIMD are also on by default, but have **no** environment rollback.

One variable works the other way: `BURROUGHS_CM_SHARED_MEMORY=1` turns on `gate:cm-shared-memory`, which is **off**
by default (since `v0.15.0`, ADR 0129). It admits a component whose canonical memory is shared, so that the component
can run on several agents at once, which the Canonical ABI does not allow; no other engine accepts such a component.
Without it, that component is refused as `ErrUnsupported` (exit 5), not `ErrGated`, with a message naming the
variable. No example on this site uses it.

### `BURROUGHS_THREADS=0`

The same program with the gate rolled back (`BURROUGHS_THREADS=0 go run .`) prints the same lines, except for the
last module:

```text title="examples/refusals/output-threads0.txt"
--8<-- "examples/refusals/output-threads0.txt"
```

With the gate rolled back, a `wasip1` guest that needs atomics can still ask for them with `FeatureThreads` (CLI:
`--features=threads`). `sharedcmd.wasm` (source in `examples/refusals/sharedcmd.wat`) is a tiny command with a shared memory that calls `proc_exit`:

```console title="examples/cli/transcripts/t4-threads.txt"
--8<-- "examples/cli/transcripts/t4-threads.txt"
```

(`sharedcmd.wasm` exits with the value the atomic add returns, the old contents of address 0, which is 0.)

`Config`, the core-module path, has no `Features`. With `BURROUGHS_THREADS=0`, a core module that uses threads
cannot be admitted through `Instantiate` at all. The last command above shows the CLI's core path refusing
`--features` by name (exit 2), because a core module takes the default proposal set. (Since `v0.12.0`,
[#1128](https://github.com/scttfrdmn/burroughs/issues/1128): before it the flag was silently ignored, and the module
was refused as gated, exit 6.)

### `BURROUGHS_COMPONENTS=0` and `BURROUGHS_ASYNC=0`

```console title="examples/cli/transcripts/t4-gates.txt"
--8<-- "examples/cli/transcripts/t4-gates.txt"
```

Both exit 6, and `errors.Is(err, burroughs.ErrGated)` holds for them in Go. (`p3hello.wasm` and
`p3async-hello.wasm` are in the engine repository's `internal/component/testdata/`, fetched at the tag. Both print
`Hello, world!` with the gates at their defaults: the last command above, and `p3hello` in the
[CLI reference](../cli.md#transcripts).)

## An unknown feature name

```console title="examples/cli/transcripts/t4-features.txt"
--8<-- "examples/cli/transcripts/t4-features.txt"
```

That is `ErrUnsupported`, exit 5. An unrecognized name is refused rather than ignored.

## A branching template

`describe` is this site's `examples/describe/`, which CI runs; the function as it appears there:

```go title="examples/describe/main.go"
--8<-- "examples/describe/main.go:describe"
```

Its `main` runs `describe` over one error of each kind it can produce without fixtures:

```text title="examples/describe/output.txt"
--8<-- "examples/describe/output.txt"
```

**Order matters in the template in one place: test `ErrInstanceLocked` before the `*Trap` case.** A locked-instance error wraps the
trap that caused the lock, so it also satisfies `errors.As(err, &trap)`. If the trap case came first, the locked case
could never be reached. Since `v0.23.0` a lock can also come from a cross-component callee that reaches an unsupported
form (ADR 0186). The engine's message calls that a *decline*, though it is not the `ErrDeclined` outcome above. Such an
error wraps its cause and `ErrUnsupported` rather than a `*Trap`, and the locked case still catches it first. The CLI
tests `ErrUnsupported` before the lock, so it exits 5 for such a lock.

**Since `v0.18.0`, `ErrThreadFault` wraps a `*Trap` too**: a thread the guest started ended in a trap, which
`WASIP1Config.Run` returns and `WASIP1Process.Fault` and `Join` report. A switch that must tell a thread's trap from
the call's own tests it before the `*Trap` case, as above. The template does not, so it describes a thread's trap as
a trap, which is the same answer a caller asking only whether something trapped gets. Its other `v0.18.0` sentinels,
`ErrTerminated`, `ErrClosed`, `ErrStopDeadline`, `ErrStopInProgress` and `ErrUnknownThread`, come from the
lifecycle methods, which the template does not call (see the [embedding guide](../embedding.md#errors)).
