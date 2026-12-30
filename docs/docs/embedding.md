---
wip: true
---

# Embedding guide: the Go API

*Written against `v0.26.0` from the package documentation (`go doc -all
github.com/scttfrdmn/burroughs`) and the code behind it. **Between `v0.25.0` and `v0.26.0`, no Go file in the root
package changed**, test or not, and the release adds no exported identifier. What an embedder sees change is inside
`internal/component`: a served response sent whole resolves its transmission future `ok` however late its delivery
runs, through `Component.Handler()` as through `burroughs serve` (grave
[#1920](https://github.com/scttfrdmn/burroughs/issues/1920); [below](#serving-http-componenthandler)). The compiler
tier is in the module behind the `burroughs_compiler` build tag, off by default, and a default build does not contain
it (ADR 0203). Since `v0.26.0`, in a tagged build, it compiles a single-agent Go program on arm64 Linux and macOS and
on amd64 Linux, and a call to an import runs the interpreter's call path, so a host call keeps its `Stop` and its
errors (ADRs 0204 and 0205). **Between `v0.24.0` and `v0.25.0`, no non-test file in the
root package changed**, and the release adds no exported identifier. What an embedder sees change is inside
`internal/component` and `internal/wasi`: a component instantiates a core module or a component it imports or
aliases, passes utf16 and latin1+utf16 strings to another component, and moves an own or borrow parameter across an
async cross-component call (ADR 0198); a canon over a 64-bit memory is declined by name where it was refused as
invalid ([below](#loading)); a `Component.Call` of a sync export whose result is an own traps where the reference's
`lift_own` would, before refusing the own ([below](#component)); and a preview-1 read checks every guest buffer
before it reads (ADR 0197; [below](#wasi-preview-1)). The compiler tier's first slice was in the
module behind the `burroughs_compiler` build tag, off by default, and a default build does not contain it (ADR
0203). **Between `v0.23.0` and `v0.24.0`, no non-test file in the
root package changed**, and the release adds no exported identifier. What an embedder sees change is inside
`internal/component`: a sync lower of another component's async lift runs (ADR 0192; [below](#loading)), and a
`Component.Call` of an export lifted with the sync ABI whose result is a stream or future runs before it declines
(ADR 0193; [below](#component)). **Between `v0.22.0` and `v0.23.0`, two non-test files in the
root package changed:** `burroughs.go`, whose `ErrInstanceLocked` now reads *"burroughs: the component instance is
locked by an earlier trap or decline"*, with its doc saying a decline locks it too (ADR 0186), and `component.go`,
which makes such a lock wrap its cause, and a lock whose cause is an unsupported form also `ErrUnsupported`, from both `Component.Call` and
`ComponentConfig.Run` ([below](#errors)). `ErrInstanceLocked`'s identity is unchanged, so `errors.Is` holds as before,
and the release adds no exported identifier. **Between `v0.21.0` and `v0.22.0`, one non-test file in the
root package changed:** `component.go`, whose three load doors (`ComponentConfig.Run`,
`ComponentConfig.LoadComponent` and `LoadComponent`) classify the new component validator's rejection as `ErrInvalid`
(ADR 0177; [below](#loading)). The release adds no exported identifier. **Between `v0.20.0` and `v0.21.0`, one non-test file in the
root package changed:** `component.go`, which adds `ComponentConfig.Env` (ADR 0170; [below](#loading)) and classifies
a component whose core module uses a gated proposal as `ErrGated`, where it matched no sentinel (grave
[#1596](https://github.com/scttfrdmn/burroughs/issues/1596)). `Env` is the only exported identifier the release adds,
and its zero value grants nothing. **Between `v0.19.0` and `v0.20.0`, two non-test files in the
root package changed:** `component.go`, which adds `FeatureStackSwitching` and refuses it on the component path, and
`wasi.go`, whose `Features` doc names it (ADR 0166; [below](#feature)). It is the only exported identifier the release
adds, and it is opt-in: the default feature set is unchanged. **Between `v0.18.0` and `v0.19.0`, no non-test file in
the root package changed.** The one change an embedder runs there is inside the interpreter: Wasm calls no longer
recurse on the Go stack, since every Wasm frame is a record on its stack (ADR 0162). What a guest observes is
unchanged. Measured on janus (x86-64; arm64 unmeasured), callbench's worst row is +0.27% per call and invokebench's
`Empty` is +2.37%, about 12 ns an `Invoke`. Between `v0.17.0` and
`v0.18.0`, four non-test files in the
root package changed: `burroughs.go` (`Instance`'s `Close`, `Fault`, `Stop` and `Resume`, and six sentinels),
`wasip1process.go`, which is new (`WASIP1Config.Start`, `WASIP1Process` and `ThreadID`), `wasi.go` (`Run`'s error
classes, and its end on a thread's trap), and `component.go` (`Close` ending a call parked in a host wait). The
`v0.18.0` behaviour on this page is from those doc comments and the release notes, and was not observed by running
programs. Behaviour marked **observed** was checked by running
programs: most of it is in the example programs this site's CI runs against every release (see the tutorials), and the rest
was checked with one-off programs during the site's fact pass at `v0.11.0`. Where a doc comment and the code
disagree, what is described here is what the code does. The Go declarations on this page are excerpts of the API, labelled as
fragments; the runnable programs are in the tutorials.*

``` { .go .fragment }
import "github.com/scttfrdmn/burroughs"
```

The package has five entry points, one per kind of artifact and use:

| You have | Call | You get |
| --- | --- | --- |
| a core module whose exports you want to call | `burroughs.Instantiate` / `Config.Instantiate` | `*Instance` |
| a WASI preview 1 command (`_start`) | `WASIP1Config.Run` | the guest's exit code |
| a WASI preview 1 command whose threads you want to reach | `WASIP1Config.Start` (since `v0.18.0`) | `*WASIP1Process` |
| a component whose typed exports you want to call | `burroughs.LoadComponent` / `ComponentConfig.LoadComponent` | `*Component` |
| a component exporting `wasi:cli/run` | `ComponentConfig.Run` | the guest's exit code |

A loaded `*Component` that exports `wasi:http/handler` can also be served over HTTP: `Component.Handler()` returns an
`http.Handler` (since `v0.16.0`; see [Serving HTTP](#serving-http-componenthandler)).

Three detection helpers read a module's header and sections **without instantiating it**:

- `IsComponent(wasm) (bool, error)` reads the preamble's layer field.
- `IsWASIP1Command(wasm) (bool, error)` checks that the module imports `wasi_snapshot_preview1` and exports `_start`.
  It decodes with the default feature set.
- `WASIP1Config.IsCommand(wasm) (bool, error)` asks the same question, but decodes under that config's `Features`.

For all three, `(false, err)` means the bytes could not be read. `(false, nil)` means they are not that kind of
artifact. **Check the error.** A `wasip1` command whose decode needs a gated feature comes back `(false, err)` with
`ErrGated` inside, which does not mean "not a command".

---

## Core modules

### `Instantiate`, `Config`, `Instance`

``` { .go .fragment }
func Instantiate(wasm []byte) (*Instance, error)          // Config{}.Instantiate
func (c Config) Instantiate(wasm []byte) (*Instance, error)

type Config struct {
	Strict bool // a decline becomes ErrDeclined instead of running
}
```

`Instantiate` decodes, validates and instantiates. When it fails, the error matches exactly one classification, in
this order:

1. **`ErrGated`**: the decoder hit a construct from a proposal whose gate is off, for example `gc: feature gate
   disabled`. This is checked before malformed, because a gated module is well-formed.
2. **`ErrMalformed`**: the bytes are not a module this decoder can read. The wrapped text is the spec's own, for
   example `magic header not detected`.
3. **`ErrInvalid`**: the module is well-formed but breaks a typing rule. The wrapped text names the rule, for example
   `type mismatch: ...`.
4. **`ErrDeclined`**, under `Strict` only: the validator has no rule yet for some construct. Without `Strict` the
   module runs, and `Instance.Decline` reports what went unchecked.
5. **`ErrUnlinkable`**: the module imports something. **The core path supplies no imports at all**, so any import
   (function, memory, table, global) is refused when the module loads (decision 0082). The error wraps the engine's
   link failure: `unknown import: "env" "log"`.
6. **`*Trap`**: the module's start function trapped while it was being instantiated.

**`Config` has no feature set and no import set.** A core module cannot be given host functions, and cannot turn on
a default-off proposal. `Config` exists to carry `Strict`, which its doc comment says will become a no-op once the
validator is complete.

``` { .go .fragment }
func (in *Instance) Exports() []string
func (in *Instance) Call(name string, args ...Value) ([]Value, error)
func (in *Instance) Global(name string) (Value, error)
func (in *Instance) Decline() error
func (in *Instance) Deferred() error
```

- **`Exports`** lists the exported **functions** in declaration order. These are exactly the names `Call`
  accepts. Globals, memories and tables are not listed, and there is no way to list exported globals.
- **`Call`** checks the arguments' count and types against the signature before running anything, then returns the
  results in declaration order (multi-value works). **Observed** errors:
  - `interp: "add" takes 2 arguments, got 1`
  - `interp: "add" parameter 0 is i32, got i64`
  - `interp: no exported function "nope"`

  These caller mistakes match **none** of the sentinels: they are plain errors. A trap returns a `*Trap`. An
  instruction the interpreter does not implement returns `ErrUnsupported`, when it is reached rather than when the
  module loads.

- **A call whose guest waits for ever blocks.** An infinite `memory.atomic.wait32` or `wait64` with no other agent
  to notify it never returns, as in wasmtime 49.0.3. Before `v0.14.0` it could end your whole process at once with
  Go's *"all goroutines are asleep - deadlock!"* ([#1303](https://github.com/scttfrdmn/burroughs/issues/1303), ADR
  0128). `Call` takes no `context`. Until `v0.18.0` nothing in the API could end such a call. Since then
  `Instance.Close`, called from another goroutine, ends it, and the call returns `ErrTerminated` (observed, at the
  site's fact pass for `v0.18.0`; [below](#the-instances-lifecycle-close-fault-stop-resume)).
- **A core instance stays callable after a trap** (observed), as the core spec requires. Components behave
  differently: see [`ErrInstanceLocked`](#errors).
- **`Global`** reads an exported global's current value. Asking for a name that is a function, or not exported, is
  an error (`interp: no exported global "add"`). There is no public way to write a global.
- **`Decline`** is `nil` when every construct was validated. When it is not, the message names what was not, for
  example `instruction not in this slice: ...`. The repository's tests note that **no module in the default feature
  set is known to produce a decline at the moment**, so in practice this is `nil`. Check it anyway, because the
  validator is still being filled in.
- **`Deferred`** reports an allocation shortfall during instantiation that could not be reported as a trap: a
  *defined* memory or table that failed to allocate. A nil error from `Instantiate` says the module did not die
  coming to life. A nil `Deferred` says it came to life completely.

**Whether two `Call`s may run at once on one `Instance` is not decided**, and the package promises nothing either
way (ADR 0150 leaves it open). Serialize calls yourself or use one instance per goroutine. `Close`, `Fault`, `Stop`
and `Resume`, below, are documented as safe from any goroutine, concurrently with a `Call`.

The `Call` signature takes **no `context.Context`**. That is deliberate (ADR 0085 amendment 1): it is released
surface and is not changing. A running core call cannot be cancelled from the API. Since `v0.18.0` it can be ended,
by closing its instance.

### The instance's lifecycle: `Close`, `Fault`, `Stop`, `Resume`

Since `v0.18.0` (ADR 0150, on Scott's ruling on [#657](https://github.com/scttfrdmn/burroughs/issues/657)):

``` { .go .fragment }
func (in *Instance) Close() error
func (in *Instance) Fault() error
func (in *Instance) Stop(deadline time.Duration) error
func (in *Instance) Resume()
```

- **`Close`** is terminal. A `Call` in flight is ended at its next safepoint and returns `ErrTerminated`. `Close`
  then waits for the instance to fall quiet, under a bound that is the engine's rather than a parameter, and returns
  `ErrCloseIncomplete`, naming what was still running, if it does not. A second `Close` returns `nil`. After `Close`,
  `Call`, `Global` and `Stop` return `ErrClosed`, and `Resume` does nothing. An `Instance` that is never closed loses
  nothing: `Close` is how a call in flight is ended, not a release a core instance needs.
- **`Stop`** brings every call in flight to a safepoint within `deadline` and holds it there (contract §3 SP-1). It
  returns `nil` once no call is executing guest code, and `ErrStopDeadline` if the deadline passed first. **On either
  outcome the instance is stopped and `Resume` is owed.** A `Call` made while stopped waits at its first safepoint. A
  second `Stop` before a `Resume` returns `ErrStopInProgress`.
- **`Resume`** releases what `Stop` holds. With no stop in effect, and after `Close`, it does nothing.
- **`Fault`** is always `nil` on a core `Instance`, which has no thread its guest started: `Instantiate` links no
  import, so a module importing the spawn door is `ErrUnlinkable`.

### `Value`, `Type`, `Kind`

`Value` is a tagged wasm value. You build one with a constructor and read it with an accessor:

| Construct | Read | Notes |
| --- | --- | --- |
| `I32(int32)` | `Int32()` | |
| `I64(int64)` | `Int64()` | |
| `F32(float32)` | `Float32()` | stored by bit pattern, so NaN payloads survive |
| `F64(float64)` | `Float64()` | same |
| `V128(lo, hi uint64)` | `V128() (lo, hi)` | |
| `ExternRef(id uint32)` | `ExternID() (uint32, bool)` | non-null externref. 0 is a valid identity, so use `IsNull` to test for null. |
| `NullRef(t Type) (Value, bool)` | `IsNull()` | false if `t` is not a nullable reference type |
| `HostRef(t Type, id uint32) (Value, bool)` | `ExternID()` | a bare host reference at a given reference type |
| (result only) | `I31() (uint32, bool)`, `RefPayload() (RefPayload, bool)` | GC values. Their contents do not cross the boundary. |

An accessor called on a value of the wrong kind returns the zero value. It never reinterprets the bits. Use
`v.Type().Kind()` to find out what a result is.

`Type` is comparable with `==`. It is built with `NumberType(KindI32)`, `AbstractRefType(KindFuncRef, true)` or
`TypedRefType(idx, null)`. `Kind` is a closed enum (`KindI32` … `KindTypedRef`). The ten GC reference kinds are
reachable only with the GC gate on, which the public API cannot do.

`Value.String()` and `ParseValue(string)` are inverses, and use the CLI's spelling: `i32:42`, `f32:nan:0x200000`,
`extern:3`, `null:func`. `ParseValue` accepts both the signed and unsigned spelling of an integer (observed:
`ParseValue("i32:4294967295")` prints as `i32:-1`). Of the `ref:...` spellings, only a host reference (`ref:host:N:<type>`) parses back. The others print, but cannot be parsed.

### `Trap`

``` { .go .fragment }
type Trap struct{ Reason string }
```

`Reason` is the spec's trap text, word for word: `integer divide by zero`, `unreachable`, `out of bounds memory
access`. `Error()` adds a prefix: `trap: integer divide by zero`. Match with `errors.As(err, &trap)`. Component traps
are `*Trap` too.

---

## WASI preview 1

``` { .go .fragment }
type WASIP1Config struct {
	Args     []string  // argv; nil means {"program"}
	Env      []string  // "KEY=VALUE"; nil means none
	Stdin    io.Reader // nil means os.Stdin
	Stdout   io.Writer // nil means os.Stdout
	Stderr   io.Writer // nil means os.Stderr
	Preopens []Preopen // nil means no filesystem at all
	Features []Feature // capabilities the guest needs; see below
}

type Preopen struct {
	Host     string // host directory
	Guest    string // the name the guest sees, e.g. "/data"
	Writable bool   // false (the zero value) is read-only
}

func (c WASIP1Config) Run(wasm []byte) (exitCode int, err error)
func (c WASIP1Config) Start(wasm []byte) (*WASIP1Process, error) // since v0.18.0; see below
func (c WASIP1Config) IsCommand(wasm []byte) (bool, error)
```

Since `v0.16.0` a component takes the same `Preopen` values, through `ComponentConfig.Preopens`
([below](#directories-preopens)).

`Run` decodes, validates, links the module against the preview-1 host, and runs `_start`.

- When the guest calls **`proc_exit(n)`**, `Run` returns `(n, nil)`. A non-zero exit is not an error.
- **A load, validate or link failure, or a trap,** returns `(0, err)`. So a trap never looks like exit 0, and an
  exit never looks like a failure. **Since `v0.18.0` the error is classified as `Config.Instantiate`'s is**, in the
  same order (`ErrGated`, `ErrUnsupported`, `ErrMalformed`, `ErrDeclined`, `ErrInvalid`, `ErrUnlinkable`, `*Trap`),
  where before it matched none of them (grave [#1475](https://github.com/scttfrdmn/burroughs/issues/1475)). A decline
  is fatal here, as under `Strict`, and a host function's failure that the guest sees as a trap, such as a spawn over
  an unshared memory, is a `*Trap` too.
- **Since `v0.18.0` the first trap of a thread the guest started ends the run** (ADR 0156, on Scott's ruling on
  [#1474](https://github.com/scttfrdmn/burroughs/issues/1474)): `_start` and every other thread are ended, and `Run`
  returns `(0, err)`, where `err` is `ErrThreadFault` wrapping the thread's `*Trap`. `errors.As` still reaches the
  `*Trap`. Before, `Run` reported success if `_start` returned, and hung if `_start` waited for the thread. A thread
  that returns ends only itself. `Start`'s handle does not do this (below).
- **A module with no `_start`** returns `(0, err)`. Observed: `wasi: _start: interp: no exported function
  "_start"`. That error matches no sentinel. Use `IsCommand` first if you are routing.

The capability model (decision 0083):

- **No default grant.** With no `Preopens` the guest has no filesystem. In the Go guest from tutorial 2, an open
  then fails with `Bad file number` (EBADF).
- **Paths are confined to the grant's resolved root.** A `..`, an absolute path or a symlink pointing outside it
  cannot escape, for reads or writes. Writes are confined with `os.Root`.
- **A read's buffers are checked before it reads** (since `v0.25.0`, ADR 0197): `fd_read`, `fd_pread` and
  `random_get` answer `EFAULT` for a buffer outside guest memory and read nothing, so the host's allocation is
  bounded by the guest's memory. Before, `fd_read` allocated a host buffer of the guest's iovec length first (grave
  [#1498](https://github.com/scttfrdmn/burroughs/issues/1498)).
- **Read-only by default.** A write under a read-only grant fails with `ENOTCAPABLE`, which a Go guest reports as
  `Capabilities insufficient` (observed).
- **`Writable: true`** makes a scratch grant. It enables `path_create_directory`, `path_unlink_file`,
  `path_remove_directory`, `fd_pwrite`, and `path_open`'s create and truncate modes. Twenty other
  preview-1 functions still answer `ENOSYS` (ADR 0091's amendment counts 21; the host refuses 20).
- **Env is empty unless you set it.** The host process's environment is not inherited.

**A guest can start its own threads** (since `v0.12.0`). If the module imports `"burroughs" "spawn"`, with type
`(i32) -> ()` or `(i32) -> (i32)`, and exports `mstart` of type `(i32) -> ()`, `Run` serves the import: each call
starts a new agent running `mstart(arg)` on its own OS thread, over the module's shared memory, and the
result-bearing form returns the new agent's thread id. A module that imports the door without a matching `mstart` is
refused at link, and since `v0.18.0` so is one whose `mstart` is a re-exported import, by name, where before it
linked and failed at its first spawn ([#1482](https://github.com/scttfrdmn/burroughs/issues/1482)). Since `v0.18.0`
a spawn while the guest is stopped, through `Start`'s handle below, waits for `Resume`, where it trapped (ADR 0151). Contract §2 T-1 names the door, and it is what the Phase 4 Go fork's runtime calls. At `v0.12.0`
a Go guest on that fork that called `runtime.LockOSThread` and then needed another M crashed the fork's runtime
([#1157](https://github.com/scttfrdmn/burroughs/issues/1157)). The fork's fix has since merged, and the torture
suite's `c4lock` is its witness. The fork is not published.

Note the stream defaults: **nil streams are the process's own** here, which is the opposite of `ComponentConfig`.

**`Close` ends a thread parked in a host call that waits outside the engine** (since `v0.18.0`, ADRs 0157 and
0158): a read of a `Stdin` that never delivers, a write to a `Stdout` or `Stderr` that never accepts, and an open or
read of a FIFO in a `Preopen`. Before, `Close` waited out its bound and returned `ErrCloseIncomplete`. The reader's
`Read`, the writer's `Write` or the FIFO's open is left running until it returns, and what it returns reaches no
one. A write or read that can block now runs on a goroutine of its own, so a write to a pipe costs more; a writer in
memory, `io.Discard` or a regular file is still used on the agent's goroutine. **One case is named rather than
ended:** a path that `Stat`s as a regular file or directory and is swapped for a FIFO before its open. `Close` then
waits out its bound and returns `ErrCloseIncomplete`.

### `Start` and `WASIP1Process`

Since `v0.18.0` (ADR 0152, on Scott's ruling on [#657](https://github.com/scttfrdmn/burroughs/issues/657)), `Start`
runs the guest as `Run` does and returns a handle to it, through which a host reaches `_start` and every thread the
guest starts through the spawn door:

``` { .go .fragment }
type ThreadID uint64

func (p *WASIP1Process) Wait() (exitCode int, err error)
func (p *WASIP1Process) Threads() []ThreadID
func (p *WASIP1Process) Join(ctx context.Context, tid ThreadID) error
func (p *WASIP1Process) Fault() error
func (p *WASIP1Process) Stop(deadline time.Duration) error
func (p *WASIP1Process) Resume()
func (p *WASIP1Process) Close() error
```

- **`Start`** decodes, validates and instantiates as `Run` does, and returns once `_start` is running on a goroutine
  of its own. A refusal, a trap at instantiation or a preopen that cannot be opened is `Start`'s error, classified as
  `Run`'s is, and nothing is left running. **The process must be closed**: it holds the directories its `Preopen`s
  granted.
- **`Wait`** blocks until `_start` returns and reports it as `Run` does. It does not close: the threads the guest
  started run on until they end or `Close` ends them.
- **`Threads`** names, in the order the guest started them, the threads a `Join` can still answer for: every one
  running, and every one that ended with a status no `Join` has taken. A `ThreadID` is the tid the spawn door's
  `(i32) -> (i32)` form returns to the guest, and is never reused within a run.
- **`Join`** waits for a thread to end, or for `ctx` to be done, and answers how it ended: `nil` if its entry
  returned, `ErrThreadFault` wrapping a `*Trap` if a trap ended it, `ErrTerminated` if `Close` ended it, and
  `ErrUnknownThread` if there is no status for that tid here. The status is taken by the `Join` that answers it.
- **`Fault`** reports the first trap that ended a thread the guest started, as `ErrThreadFault` wrapping a `*Trap`, or
  `nil`. It is never consumed.
- **A thread's trap does not end the run here.** It is recorded and read through `Fault` and `Join`, as ADR 0071
  decided. That is where the handle and `Run` differ.
- **`Stop`** and **`Resume`** are `Instance`'s, over `_start` and every thread the guest started. A thread blocked in a
  host call or a wait counts as stopped without being woken.
- **`Close`** ends `_start` and every thread, at its next safepoint or out of its wait, waits for them under the
  engine's bound, and closes the run's directories. It returns `ErrCloseIncomplete` if the bound passed first. It ends
  a thread parked in a host call as `Run`'s teardown does (above). After it, `Wait` answers `ErrTerminated` if `Close`
  ended `_start`, or `ErrClosed` if `Close` came first, `Threads` is empty, and a second `Close` returns `nil`.
- **Every method is safe from any goroutine**, concurrently with every other.
- **`Run` is `Start`, `Wait` and `Close` in that order**, except that a thread's trap ends `Run`.
- **Its witness** is C6 ([#1479](https://github.com/scttfrdmn/burroughs/issues/1479)): threads012, a fork-built Go
  program with real threads, is stopped and resumed through the handle while `_start` is inside its first write, the
  threads it started are named, and it completes with stock Go's output. The fork is not published.

[Tutorial 5](tutorials/05-a-cancellable-long-job.md) runs a long job built by stock Go through the handle: it prints
the job's progress, stops and resumes it, and closes it at a deadline or on Ctrl-C.

**There is no host-started spawn and no embedder host function** in the public API: Scott's ruling on #657 declined
both, so an embedder can join and end the threads a guest starts but cannot start one.

### `Feature`

``` { .go .fragment }
type Feature string
const FeatureThreads Feature = "threads"
const FeatureStackSwitching Feature = "stack-switching" // since v0.20.0; WASIP1Config only
```

`Feature` is how you tell the engine what your artifact needs. It is accepted by `WASIP1Config` and
`ComponentConfig`, and not by `Config`. Two values are defined: `FeatureThreads`, and since `v0.20.0`
`FeatureStackSwitching`. **An unrecognized name is refused as `ErrUnsupported`** (`unknown feature "gc"; this build
recognizes "threads", "stack-switching"`, observed). **So is a recognized name the path does not accept**, naming
the path that does. Supplying a feature does not flip any gate's default.

`FeatureThreads` is redundant while `gate:threads` is on by default, which it has been since ADR 0106 (released in `v0.10.0`; the claim covers linux and darwin).
It matters when `BURROUGHS_THREADS=0` rolls that back: it admits shared memories and atomics again for that guest
(observed). `FeatureThreads`' doc comment says the same since `v0.13.0`.

**`FeatureStackSwitching`** (since `v0.20.0`, ADR 0166) enables the stack-switching proposal for a `wasip1` guest,
through `WASIP1Config.Run`, `Start` and `IsCommand`, together with the two proposals a stack-switching module cannot
be written without: **GC**, for the reference types every continuation's type is spelled in, and **exception
handling**, for the tags that `suspend`, `switch` and every handler clause name. GC is one gate, so such a guest gets
all of GC's region, and #1138's stop latency for a large `array.new*` applies to it.

- **It is `wasip1` only.** `ComponentConfig.Run` and `LoadComponent` refuse it by name as `ErrUnsupported`, until
  ADR 0164 (f)'s question, whether an async lower's later realloc can run on a continuation's fiber, is answered
  ([#1592](https://github.com/scttfrdmn/burroughs/issues/1592)). Observed through `burroughs run`: *"feature
  "stack-switching" is accepted on the wasip1 path only; the component path refuses it until an async lower's later
  realloc is answered (ADR 0166, ADR 0164 (f))"*.
- **It is not a flip.** `gate:stack-switching`, `gate:gc` and `gate:exception-handling` stay off by default, and no
  environment variable reaches the first. Without the capability, a `wasip1` command that declares a `cont` type is
  `ErrGated`, and with it the same command runs (observed through `burroughs run`: exit 6, then 0).
- **Its witness** is C8 ([#1579](https://github.com/scttfrdmn/burroughs/issues/1579)): a Go program built by the
  Phase 4 fork under `burroughsswitch`, run through `Run` with the capability, parks its goroutines through `switch`
  across agents and prints stock Go's stdout byte for byte; without the capability it is `ErrGated`. The fork is not
  published.

**There is no `Feature` of their own for GC or exception handling.** Outside a `wasip1` guest that names
`FeatureStackSwitching`, a module using them is refused as `ErrGated`: on the core and `wasip1` paths, and since
`v0.21.0` inside a component too (observed at `v0.26.0`, as at `v0.25.0`, with a GC struct type: `burroughs run`
exits 6). Until `v0.21.0` the component path's error matched none of the sentinels and the CLI exited 1 (grave
[#1596](https://github.com/scttfrdmn/burroughs/issues/1596)). **The core path takes no
`Feature` at all**, so a core module using stack switching is `ErrGated` (observed at `v0.26.0` through `burroughs
run`, as at `v0.25.0`).
Extended constant expressions, tail calls, multi-memory and memory64 need no `Feature`: they are on by default since
`v0.12.0`, and only their environment rollbacks (`BURROUGHS_<GATE>=0`) turn them off.

---

## Components

### Loading

``` { .go .fragment }
func LoadComponent(wasm []byte) (*Component, error)                     // ComponentConfig{}.LoadComponent
func (c ComponentConfig) LoadComponent(wasm []byte) (*Component, error)
func (c ComponentConfig) Run(wasm []byte) (exitCode int, err error)

type ComponentConfig struct {
	Args     []string  // argv, via wasi:cli/environment.get-arguments
	Env      []string  // "KEY=VALUE", via get-environment, in order; nil means none (since v0.21.0)
	Stdin    io.Reader // nil means an EMPTY stream (not os.Stdin)
	Stdout   io.Writer // nil DISCARDS (not os.Stdout)
	Stderr   io.Writer // nil DISCARDS (not os.Stderr)
	Features []Feature

	InheritNetwork  bool // wasi:sockets TCP and UDP may reach any address; false, the default, denies the network
	AllowNameLookup bool // wasi:sockets/ip-name-lookup.resolve-addresses; false, the default, denies it
	AllowHTTP       bool // wasi:http/client.send; false, the default, answers HTTP-request-denied at the call

	Preopens []Preopen // the directories wasi:filesystem@0.3 grants; empty, the default, grants none

	MaxInstanceTasks int // the most tasks one instance Handler serves on holds at once; 0, the default, is one
}
```

**The nil defaults are the opposite of `WASIP1Config`'s on purpose.** A component is embedded in your program, so
it gets no terminal unless you hand it a writer. `Preopens` is new in `v0.16.0` (below); before, a component got no
filesystem either.

**`Env` is the component's environment** (since `v0.21.0`, ADR 0170;
[#1621](https://github.com/scttfrdmn/burroughs/issues/1621)), which `wasi:cli/environment`'s `get-environment`
returns at 0.2 and 0.3. Each entry is split at its first `=`: `B=x=y` is the name `B` with the value `x=y`, and `C=`
is `C` with an empty value. The pairs keep the slice's order, and duplicates are passed as given. The zero value
grants no environment. (Observed at `v0.21.0` on `env-pairs.wasm`, whose `env-check` export answers 0 for exactly
`A=1`, `B=x=y`, `C=` in that order: through `LoadComponent` and `Call` it answers 0 for them, 1 for none and 2 for
them reordered, as wasmtime 49.0.3 does.) **An entry with no `=` is refused** by `Run` and `LoadComponent`, naming
the entry (observed: `burroughs: ComponentConfig.Env[1] is "NOEQ": an entry is KEY=VALUE, …`), where
`WASIP1Config` hands its entries to preview 1's `environ` as bytes: a component's environment is (name, value) pairs,
and an entry with no `=` has no value to give. Before `v0.21.0` there was no `Env`, and a component got no
environment through this type. It is what `burroughs run --env` and `burroughs serve --env` set.

**The network is denied unless you grant it** (since `v0.14.0`). The two grants are independent, as they are in
wasmtime, and each zero value denies:

- **`InheritNetwork`** grants WASI 0.3's `wasi:sockets` TCP and, since `v0.16.0`, UDP to any address (ADR 0123,
  ADR 0140). TCP is granted as a client (`connect`) and as a server (`bind`, `listen`, and the stream of accepted
  sockets), and UDP's `udp-socket` is served whole: all fifteen functions. Without it, `tcp-socket.create` and
  `udp-socket.create` answer `access-denied`, which is what wasmtime 49.0.3 answers with no network flag. **An
  embedder who already granted TCP now grants UDP too**, as wasmtime's `-S inherit-network` does; no separate UDP
  field was added, on Scott's ruling on [#1376](https://github.com/scttfrdmn/burroughs/issues/1376).
- **`AllowNameLookup`** grants `wasi:sockets/ip-name-lookup`'s `resolve-addresses`. Without it, every name answers
  `permanent-resolver-failure`, as wasmtime 49.0.3 does without `-S allow-ip-name-lookup`. With it, an IP literal is
  answered as given, a syntactically invalid name is `invalid-argument`, and any other name is looked up by Go's
  resolver. A non-ASCII name is `invalid-argument` and a percent sign is refused, since the engine does no IDNA or
  percent-decoding ([#1287](https://github.com/scttfrdmn/burroughs/issues/1287); ADR 0126).

**Outgoing HTTP is denied at the call unless you grant it** (since `v0.16.0`, ADR 0135). `AllowHTTP` grants
`wasi:http/client@0.3`'s `send`, an outgoing request over Go's `net/http`, as wasmtime's `-S http` does, and is
independent of the two network grants. Its zero value denies the call and not the link: a component that imports
`wasi:http` instantiates, its `fields`, `request`, `request-options` and `response` resources work, and `send`
answers `HTTP-request-denied`. wasmtime 49.0.3 instead refuses to link such a component without the flag, which is a
named divergence, on Scott's ruling on [#1375](https://github.com/scttfrdmn/burroughs/issues/1375). Each request gets
a context that `Close` cancels. The client also diverges from wasmtime 49.0.3 in three named ways: a `DNS-error`'s
`rcode` is none where wasmtime's is a string, response headers come in sorted order (Go's `Header` is a map), and a
value carried through a transmission future has its strings made none
([#1395](https://github.com/scttfrdmn/burroughs/issues/1395)).

`Run` and `LoadComponent` pass all four grants through the same way. They are what `burroughs run --dir` and
`--scratch`, `--inherit-network`, `--allow-ip-name-lookup` and `--allow-http` set. `MaxInstanceTasks` is not a grant:
it is the ceiling of [Serving HTTP](#serving-http-componenthandler), and what `burroughs serve --max-instance-tasks`
sets.

**A component is decoded and validated once** (since `v0.17.0`, ADR 0141). `LoadComponent` and
`ComponentConfig.LoadComponent` load it from a copy of the bytes that the `Component` owns, and make its own instance
and every instance `Handler()` serves a request on from that one loaded form, which nothing writes after the load.
So a write to the slice you passed reaches no instance after the load, and the bare `LoadComponent`'s served
instances decode under the feature set its load read, where each read the environment again. `ComponentConfig.Run`
is unchanged.

At load:

- a component using a gated proposal (or any component, with `BURROUGHS_COMPONENTS=0`) returns `ErrGated`, and
  **since `v0.21.0`** so does a component whose core module uses one: before, that error matched no sentinel (grave
  [#1596](https://github.com/scttfrdmn/burroughs/issues/1596));
- a form the engine does not model returns `ErrUnsupported`. **Since `v0.21.0`** that includes the forms behind
  seven of the reader's errors that carried no sentinel, so that a valid component using one was refused as if
  malformed: a name with attributes, an inline value bound, a nested component type, an instance type's core type or
  non-type alias, and the fixed-length list, map and union valtypes
  ([#1636](https://github.com/scttfrdmn/burroughs/issues/1636)). A byte that is none of the format's forms is still
  refused as malformed. **Since `v0.23.0`** a nested component type is read and judged, and so are an instance type's
  core types and aliases ([#1667](https://github.com/scttfrdmn/burroughs/issues/1667)), so those three no longer
  return `ErrUnsupported`; a core type in either that is neither a module type nor a function type still does;
- **since `v0.22.0`**, a component the component model's own validation rules reject returns `ErrInvalid`, at all
  three load doors, where it loaded and ran (ADR 0177; [#1634](https://github.com/scttfrdmn/burroughs/issues/1634)
  and [#1635](https://github.com/scttfrdmn/burroughs/issues/1635)). The rules are the pinned spec's: names and their
  uniqueness in a scope, indices and kinds, core module types, instantiation arguments against the imports they
  satisfy, resources, the external visibility of types, and canon options, and Binary.md's grammar where the decoder
  skipped it. Each is judged where the reader resolves the data it needs, so what the reader cannot see is not judged
  (ADR 0177's rule 6; the canon option cases are [#1321](https://github.com/scttfrdmn/burroughs/issues/1321)). The
  wrapped text names the rule (observed through `burroughs run`: *"import name `aBc` is not a valid extern name:
  `aBc` is not in kebab case"*, exit 3, where `v0.21.0` loaded it and exited 1 for want of a run export);
- **since `v0.13.0`**, a core module the spec rejects returns `ErrInvalid`, with the validator's message and the
  core module's index. Before, it was decoded and run
  ([#1162](https://github.com/scttfrdmn/burroughs/issues/1162)).
- **since `v0.13.0`**, a canon lower whose `realloc` is not `(i32 i32 i32 i32) -> i32` returns `ErrInvalid`, at
  instantiation and before anything runs. **Since `v0.25.0`** a canon whose memory is 64-bit is declined before that
  check, by name, and returns `ErrUnsupported`: the component is valid, and its realloc is the 64-bit
  `(i64 i64 i64 i64) -> i64`, but the runtime carries only 32-bit pointers into a canonical memory. Before, one with a
  realloc returned `ErrInvalid` at the realloc check, and one without instantiated and would have run with 32-bit
  pointers (grave [#1887](https://github.com/scttfrdmn/burroughs/issues/1887)).
  Building 64-bit pointers is [#1888](https://github.com/scttfrdmn/burroughs/issues/1888).
- **since `v0.25.0`**, a component's instantiation of a core module or a component it imports or aliases is resolved,
  as one of a module it defines is, where it was declined by name
  ([#1668](https://github.com/scttfrdmn/burroughs/issues/1668)). A top-level core module import is still refused by
  name at its instantiation, since the outermost host supplies no core module.
- **since `v0.14.0`**, a canon option the component model's validation rules refuse returns `ErrInvalid`, where it
  used to load and run ([#1314](https://github.com/scttfrdmn/burroughs/issues/1314)): `async` on a function type
  that is not async; `callback` without `async`; `async` with `post-return`; `callback` or `post-return` on a lower;
  `realloc` without `memory`; any option given twice; and a lift's `callback` or `realloc` of the wrong core type.
  Since `v0.22.0` the rules that need the Canonical ABI's flattening are judged at load too, where the reader
  resolves the types: a list or string needs its `memory` and, where it is lifted, its `realloc`, and a sync lift's
  core function and `post-return` must have the flattened type. What the reader cannot resolve is still not judged
  ([#1321](https://github.com/scttfrdmn/burroughs/issues/1321)).
- **since `v0.14.0`**, a component declaring `flags` with no labels or more than 32 is refused at decode
  ([#1247](https://github.com/scttfrdmn/burroughs/issues/1247)). That refusal matches no sentinel (observed:
  `component: type 0: flags must have at least one entry`), a known limit
  ([#1331](https://github.com/scttfrdmn/burroughs/issues/1331)).
- a component whose canonical memory is **shared** returns `ErrUnsupported`, unless
  `BURROUGHS_CM_SHARED_MEMORY=1` is set (see [below](#wasi-03-across-more-than-one-thread-gated-off-by-default)).
  Since `v0.15.0` the message names the Canonical ABI's rule and that variable
  ([#1335](https://github.com/scttfrdmn/burroughs/issues/1335)); the sentinel is unchanged.
- **since `v0.16.0`**, a component that imports `wasi:http@0.3` links whatever `AllowHTTP` says, where it was refused
  at link ([#1383](https://github.com/scttfrdmn/burroughs/issues/1383)); and a `Preopen` whose `Host` is not an
  existing directory fails the load, naming it.
- **since `v0.17.0`**, a negative `MaxInstanceTasks` is refused by `LoadComponent` and by `Run` before either loads,
  by an error that names the field and wraps no sentinel, since it is the configuration's error and not the
  component's.
- **since `v0.21.0`**, an `Env` entry with no `=` is refused the same way, before the load, by an error that names
  the entry and its index and wraps no sentinel.

`ComponentConfig.Run` calls the `wasi:cli/run` export and returns `(code, nil)` for a guest exit, or `(0, err)` for a
load or link failure or a trap. That is the same one-channel rule `WASIP1Config.Run` follows. A `run` that returns
`err` is exit 1 (ADR 0120). **Since `v0.21.0`, a component exporting more than one version of `wasi:cli/run` has its
highest called, every time**, as wasmtime 49.0.3's run command does; before, the choice followed Go's map order,
which is random (grave [#1618](https://github.com/scttfrdmn/burroughs/issues/1618)).

**A guest wait that nothing can wake blocks** `Run`, and `Component.Call` likewise: a stackful `waitable-set.wait`
on an empty set never returns, as in the component model's pinned reference and in wasmtime 49.0.3. Before
`v0.14.0` it could end the host process with Go's deadlock fatal
([#1303](https://github.com/scttfrdmn/burroughs/issues/1303), ADR 0128). ADR 0128 records a limit that comes with
the repair: after a guest wait ends, an embedder program that later deadlocks outside any guest wait may hang for a
while where it would have died with Go's fatal. **`v0.22.0` keeps this for every public call, and so do
`v0.23.0`, `v0.24.0`, `v0.25.0` and `v0.26.0`**, as `wasmtime run`
does: its *"deadlock detected"* trap (ADR 0178) answers only a call marked exclusive, as wasmtime 49.0.3's
`call_async` holds its store, and `Component.Call`, `ComponentConfig.Run` and `burroughs run` mark nothing. The
upstream suite's lane makes such calls, through an internal package; the public API has no way to. (Read from the code at
`v0.26.0`: `internal/component/deadlock.go` is unchanged since `v0.23.0`, and the root package never marks a call
exclusive.)

**A call between two components nested in one component carries a handle only by moving or lending it**
([#1281](https://github.com/scttfrdmn/burroughs/issues/1281), since `v0.14.0`). A top-level `own` of a host resource,
as a parameter or a sync call's result, moves from the caller's table to the callee's. **Since `v0.23.0`** two more
kinds cross: a top-level stream or future end of a number element moves, on the sync arm and at the callee's entry on
the async arms (ADR 0187, [#1674](https://github.com/scttfrdmn/burroughs/issues/1674)), and a guest type's `own`
crosses a sync call carrying its rep, with its `borrow` lent for the call (ADR 0188,
[#1251](https://github.com/scttfrdmn/burroughs/issues/1251)). The rest is still refused by name at the call: a host
resource's `borrow`, a handle nested in an aggregate, the async arms' handles past a parameter end, and `error-context`
([#1317](https://github.com/scttfrdmn/burroughs/issues/1317)). Two more are declined to their own issues: a
non-number element's end ([#1747](https://github.com/scttfrdmn/burroughs/issues/1747)) and a cross-component lower's
stream or future result ([#1746](https://github.com/scttfrdmn/burroughs/issues/1746)). **Since `v0.25.0`** a guest
type's own or borrow parameter crosses an async call too, where it was declined to
[#1763](https://github.com/scttfrdmn/burroughs/issues/1763): it moves on the callee's entry, the callee's
`task.return` and `task.cancel` trap on a borrow it still holds, and the caller's lend ends where the call's
resolution is delivered to it, as the pin places it (ADR 0198). wasmtime 49.0.3 ends the lend at the resolution. A
guest handle in an async call's result, in a spilled parameter list, or as a parameter of an async-typed sync lift is
still refused by name ([#1869](https://github.com/scttfrdmn/burroughs/issues/1869)). Since `v0.25.0` a string
crosses in utf16 and latin1+utf16 as well as utf8, as the reference model's `load_string_from_range` and
`store_string` do ([#1663](https://github.com/scttfrdmn/burroughs/issues/1663)), and a sibling's canon lift of
`resource.new`, `resource.drop` or `resource.rep` is called as any lift is, where every lower of one bound a stub
that refused at the call. Through `Component.Call` such a refusal is
`ErrUnsupported`, whether or not it locked the instance (read from `Component.Call` at `v0.23.0`; `component.go` is
unchanged at `v0.24.0`, `v0.25.0` and `v0.26.0`). Before `v0.14.0`, the
handle crossed as a raw table index, and the callee read whatever its own table held at that index. Since `v0.16.0`, such a caller is resolved at its
callee's `task.return` and the callee runs on to its exit, as the pin resolves it, and a callee's trap locks the
store ([#1384](https://github.com/scttfrdmn/burroughs/issues/1384), ADR 0136). Before, a callee that returned and then
waited for its caller deadlocked, and a callee's trap resolved its caller with nothing. **Since `v0.24.0`** a sync
`canon lower` of another component's async lift, or of its async-typed sync lift that blocks, runs: the callee starts
off the caller's goroutine, as an async lower starts it, and the caller waits for its resolution, judged by its own
sync tail (ADR 0192). Before, the first was declined at the bind
([#1675](https://github.com/scttfrdmn/burroughs/issues/1675)) and the second at its block
([#1776](https://github.com/scttfrdmn/burroughs/issues/1776)). A trap in a component's start function now locks the
store, as a trap in a later call does; the load fails either way, as it did (ADR 0192's point 8).

### Directories: `Preopens`

Since `v0.16.0` (ADR 0133, 0134 and 0138), `Preopens` grants a component directories through WASI 0.3's
`wasi:filesystem`, with the same `Preopen` values a `WASIP1Config` takes:

- **`get-directories` gives each grant under its `Guest` name**, or under its `Host` path when `Guest` is empty, and
  mints a descriptor per grant at each call. The zero value grants nothing, and there is no other way in. There is no
  feature gate: like `InheritNetwork`, it is a grant that denies by default.
- **Read-only unless `Writable`.** A read-only grant is `descriptor-flags.read`, and refuses a write, a create or a
  truncate with `read-only`. `Writable: true` is `read|mutate-directory`: the component may create, truncate, write,
  remove and rename beneath it.
- **A grant cannot be left.** Every grant, read-only ones too, resolves paths through an `os.Root` opened for it, so a
  `..`, a symlink pointing out, or an absolute path fails `not-permitted`.
- **A `Host` that is not an existing directory fails the run or the load**, naming it. The slice is copied, so a
  later change to it does not reach a running component.
- **Every `descriptor` method that wasip3 0.8.0's WIT declares is served:** the reads, writes and stats (ADR 0133),
  `read-directory` (ADR 0134), and the mutations, links, sizes, times, `sync`, `advise`, metadata hashes,
  `is-same-object` and `append-via-stream` (ADR 0138).
- **Named departures from wasmtime 49.0.3:** a link or a rename across two grants is `cross-device`; a directory
  opened without `mutate-directory` refuses each mutation (`read-only`); a symlink's own times are `unsupported`,
  since `os.Root` has no `Lchtimes`.
- **An empty path is `no-entry`** for every method that takes a path, as on wasmtime 49.0.3. `open-at` and
  `stat-at` answered `other` for one until `v0.17.0` ([#1403](https://github.com/scttfrdmn/burroughs/issues/1403),
  fixed).
- **Limit:** an append is not atomic against another process's (ADR 0138).
- **WASI 0.3 only.** A `wasi:filesystem@0.2` component is granted nothing: its `get-directories` still answers an
  empty list.

### WASI 0.3 across more than one thread (gated, off by default)

Since `v0.15.0`, `gate:cm-shared-memory` admits a component that runs guest code on several agents at once. It is
**off by default**, and the only way to turn it on is the environment: `BURROUGHS_CM_SHARED_MEMORY=1`, read when a
component loads. No `ComponentConfig` field or `Feature` reaches it, and the gate added no API.

- **What it admits.** A component's canonical memory may be shared (ADR 0129). A core module of such a component that
  imports `burroughs:threads/spawn@0.1.0#spawn: func(arg: u32)` and exports `mstart` can start agents, each running
  `mstart(arg)` on its own OS thread (ADR 0131; contract §2 T-1's append). The agents are threads of their spawner's
  task and execute guest code outside the one-at-a-time run slot, which still serialises calls (ADR 0130). They share
  the instance's handle table (contract §6 R-4's append).
- **It is a Burroughs-only extension.** The Canonical ABI requires an unshared canonical memory, so no other engine
  or validator accepts such a component. With the gate off, Burroughs enforces that rule as it did before the gate
  existed, and refuses the component as `ErrUnsupported`.
- **An agent's exit or trap ends every agent of its core instance** (ADR 0132,
  [#1357](https://github.com/scttfrdmn/burroughs/issues/1357)), so a run parked in `memory.atomic.wait32` returns the
  exit code or the trap. `Close` ends agents blocked in `waitable-set.wait` or `memory.atomic.wait32`; with a run call
  still in flight in an unbounded wait, it returns `ErrCloseIncomplete` at its bound and tears down.
- **Its witness** is C3 ([#1345](https://github.com/scttfrdmn/burroughs/issues/1345)): a Go program at GOMAXPROCS 4,
  built by the Phase 4 fork (which is not published), runs on four agents at once and matches stock Go's reading byte
  for byte.
- **Its limits** are on [Known limits](limits-and-status.md#behind-gatecm-shared-memory-off-by-default). Its Windows
  limit is gone since `v0.18.0`: a linear memory reserves address space there, so the 128-page cap on a shared
  memory no longer binds on the default build (ADR 0153,
  [#1165](https://github.com/scttfrdmn/burroughs/issues/1165)).

### `Component`

``` { .go .fragment }
func (c *Component) Exports() []string
func (c *Component) Call(ctx context.Context, name string, args ...ComponentValue) ([]ComponentValue, error)
func (c *Component) Close() error
func (c *Component) Handler() http.Handler // since v0.16.0; see Serving HTTP, below
```

- **Names**: a top-level function is called by its bare name (`"addrec"`). A function inside an exported
  interface is called as `"interface#function"`, for example `"wasi:cli/run@0.3.0#run"`. A bare name is never
  resolved by searching interfaces. `Exports()` returns every callable name, sorted, in exactly the form `Call`
  accepts. Interface names themselves are not in the list, because they are not callable.
- **Concurrent calls**: a `Component` may be called from several goroutines at once, and those calls are all in
  flight together, **but they execute one at a time**. Another call can run only when the current one suspends
  (ADR 0101). For parallel guest execution, use separate `Component`s, or, behind the default-off
  `gate:cm-shared-memory`, a component that spawns its own agents
  ([above](#wasi-03-across-more-than-one-thread-gated-off-by-default)). Requests through `Handler()` run in
  parallel, because by default each runs on an instance of its own, and the tasks of one served instance never run
  in parallel, whatever its ceiling ([below](#serving-http-componenthandler)).
- **An async export whose result carries an `own` is refused by `Call`** (since `v0.16.0`,
  [#1384](https://github.com/scttfrdmn/burroughs/issues/1384)), by name and before the guest runs, since `Call` has no
  table to take the handle into. It used to run the guest and trap its `task.return`, locking the store. So,
  still, is an export with an async (callback) lift whose result is a stream or future (ADR 0193).
- **A sync export whose result is an `own` runs, and its handle is read before it is refused** (since `v0.25.0`,
  part of [#1763](https://github.com/scttfrdmn/burroughs/issues/1763)). `Call` reads the handle with the reference's
  four `lift_own` traps first: an index the table does not hold, another resource type, a lend in progress, and a
  borrow, so a handle the reference traps on traps the call. A handle that passes is still refused by name and left in the guest's
  table, so `Call` hands you nothing new. Before, the own was refused before its handle was read, so a guest
  returning a handle of the wrong resource type was declined where the reference traps. Handing a guest own to an
  embedder is [#1869](https://github.com/scttfrdmn/burroughs/issues/1869).
- **An export lifted with the sync ABI whose result is a stream or future runs, then is declined** (since `v0.24.0`,
  ADR 0193, [#1673](https://github.com/scttfrdmn/burroughs/issues/1673)), where the end's element is a number or
  there is none. `Call` runs the guest and lifts the result's end through the reference's four traps, so a trap
  there is the call's `*Trap` and locks the store. An end that lifts cleanly has no table to go to, so it is dropped
  as a guest drop drops it, and `Call` returns `ErrUnsupported` naming it. The decline does not lock the store, so
  the instance stays callable, but the export's side effects have happened. Before, such an export was refused
  before it ran, as one whose end has a non-number element still is
  ([#1747](https://github.com/scttfrdmn/burroughs/issues/1747)).
- **Cancellation**: cancelling `ctx` delivers the component model's cancel event. The guest runs its own
  cancellation path, and `Call` returns `ErrCancelled` once the task has actually ended. A call that finishes before
  the cancellation takes effect returns its result normally. *(Not demonstrated in these docs: no fixture used here
  suspends long enough to be cancelled.)*
- **Traps lock the instance**, as they do in the component-model reference and in wasmtime. The trapping call
  returns its `*Trap`. Every later call returns `ErrInstanceLocked`, which wraps the same `*Trap` (observed). A call
  already in flight on another goroutine ends with `ErrInstanceLocked` at its next suspension point. **Since
  `v0.23.0` a decline locks it too** (ADR 0186): where a call from one component to another inside the instance
  fails with something other than a trap or a lawful end, such as a construct the engine declines by name, the
  instance is locked with that failure, where the caller used to be handed a return with no value. The error is
  `ErrInstanceLocked` wrapping the failure, from `Component.Call` and `ComponentConfig.Run` alike. A lock whose cause
  is an unsupported form, whatever set it, also wraps `ErrUnsupported`.
- **An exit is reported as an exit** (since `v0.14.0`, [#1265](https://github.com/scttfrdmn/burroughs/issues/1265)).
  A call whose guest calls `wasi:cli/exit` returns an error that names the exit and its code, `component: the guest
  exited with code 7 (wasi:cli/exit)` (observed). Before, it read *"host function trapped: …"*. It is not a `*Trap`,
  and no exported type carries the code. The exit locks the store, so the next call returns
  `ErrInstanceLocked`.
- **`Close`** cancels in-flight calls, waits a bounded time, then releases the component's engine threads and host
  state. It returns `ErrCloseIncomplete` if the bound was reached. It is idempotent: a second `Close` returns `nil`
  (observed). After `Close`, `Call` returns `ErrComponentClosed` (observed: `the component is closed: "ok" was not
  called`). Since `v0.16.0` it also closes the component's `Handler`, within the same bound. **Since `v0.18.0` it
  ends a call parked in a host wait** (contract §5 H-3; ADR 0159, grave
  [#1502](https://github.com/scttfrdmn/burroughs/issues/1502)): a stdio write that never accepts, a WASI 0.2 stdin
  read that never delivers, an `open-at` of a FIFO, and a sync `subtask.cancel` whose callee never resolves. The host
  object's own `Write`, `Read` or open is left running until it returns. A call ended at such a wait reports
  `ErrTerminated` or a host trap, by a race ([#1508](https://github.com/scttfrdmn/burroughs/issues/1508)). The swap
  of a path for a FIFO between its `Stat` and its `open-at` is named rather than ended, as on preview 1. Close every
  component you load.

### Serving HTTP: `Component.Handler()`

Since `v0.16.0` (ADR 0137, on Scott's ruling on [#1375](https://github.com/scttfrdmn/burroughs/issues/1375)),
`Handler()` serves the component's `wasi:http/handler@0.3` export as an `http.Handler`. It is what
[`burroughs serve`](cli.md#burroughs-serve) serves. You own the listener, TLS and timeouts, through whatever
`http.Server` you serve it with.

- **Each request is a call of `handle`**, given the request and answered when the guest's `task.return` hands back
  its response (ADR 0136). The request crosses as an own `request`: its method, its target's path and query, its
  headers (lowercased, sorted, immutable, and without the names `wasi:http` forbids), and its body as a stream the
  guest reads as the client sends it, with its trailers at the end.
- **The response's status and headers are written, and flushed, when `handle` returns.** Its body is copied to the
  client as the guest writes it, after `handle` has returned, and its trailers are sent when the request's `TE`
  header names `trailers`.
- **Failures:** an `error-code`, a trap before the answer, or an instance that cannot be made is answered with a
  fixed 500 page, `wasmtime serve`'s with `burroughs` in it. A trap after the answer ends the body with what was
  written and no trailers, as on wasmtime. Trailers the guest resolves as an error cut the connection. A client that
  goes away cancels nothing: a handler still running runs on, and one writing its body is told its reader has gone.
- **Since `v0.17.0`, a departure cuts the body, and a whole read does not.** A response whose client goes before its
  body's end is cut however late the departure's abort lands, at every ceiling
  ([grave #1457](https://github.com/scttfrdmn/burroughs/issues/1457)). A fixed-length response its client reads whole
  resolves its transmission future `ok` and its instance is reused, as on wasmtime 49.0.3, where it resolved
  `err(connection-terminated)` and closed its instance ([#1434](https://github.com/scttfrdmn/burroughs/issues/1434)).
  Since `v0.26.0` that holds however late the future's delivery runs: a delivery queued past the serving call's return
  read the call's own result, so when the body's setup had failed, a response sent whole could still resolve
  `connection-terminated` (grave
  [#1920](https://github.com/scttfrdmn/burroughs/issues/1920)).
  A request body with a declared length that the guest leaves unread, on a connection that closes after the reply,
  is drained to `net/http`'s own bound, 256 KiB + 1, so the close is not a reset
  ([#1445](https://github.com/scttfrdmn/burroughs/issues/1445), ADR 0149).
- **At the default, each request runs on an instance of its own**, walked from the component's one loaded form with
  its `ComponentConfig` (ADR 0141), never on the instance `Call` reaches. An instance is reused only once its earlier
  request's task has exited cleanly, so requests run in parallel, and a request may see state an earlier one on the
  same instance left. Up to 16 idle instances are kept, with no knob. Every instance writes to the configured
  `Stdout` and `Stderr`, one write at a time, reads an empty stdin, and since `v0.21.0` is given the configured `Env`.
- **With `MaxInstanceTasks` above one** (since `v0.17.0`, ADR 0148, on Scott's ruling on
  [#1429](https://github.com/scttfrdmn/burroughs/issues/1429)), an instance takes up to that many requests at once,
  each counted from its admission until its task exits. A request joins an instance already serving only when every
  task in it is parked, waiting on an event rather than running or about to run, and otherwise takes an idle
  instance or a new one. Tasks of one instance never run in parallel, so requests that compute are still spread
  across instances, while requests that wait, such as long polls, share one. A task that fails, by a trap, a
  cancellation or a client gone mid-body, retires its instance: it takes no new request, and is closed once the
  requests already in it have ended. A trap fails every task sharing the instance. A parked task in an instance that
  can take another request does not reach its park's bound before `Close`. **Setting it above one asserts that the
  guest supports concurrent tasks in one instance**, which the engine cannot check: a Rust guest on wit-bindgen
  0.61.1's no-std `wasm32-wasip3` runtime panics on a second task on any engine, the Phase 4 fork's Go reactor before
  F15 traps one by name, and an unknown guest's failure may be silent, answering one request with another's body.
- **`wasi:cli/run` is never called.** A component that exports no handler is not refused by `Handler`, which has no
  error to return: every request is answered with the 500 page. Ask `Exports()` first, as `burroughs serve` does.
- **`Close` closes the handler**: requests still being served have their tasks cancelled and their instances closed,
  and a request after `Close` is answered with the page. Reaching `Close`'s bound there is `ErrCloseIncomplete` too.
  `Handler()` returns the same handler each time.
- **Not built:** a response whose body is a stream the host produces, such as a `send` response's body handed straight
  back, needs a host-to-host copy, and is answered with the page
  ([#1386](https://github.com/scttfrdmn/burroughs/issues/1386)). Serving's other limits, among them a body shorter
  than its declared `Content-Length` ([#1438](https://github.com/scttfrdmn/burroughs/issues/1438)) and ADR 0149's
  drain, are on [Known limits](limits-and-status.md).
- **Witnesses and named divergences.** `p3serve`, a Rust `wasm32-wasip3` guest, matches wasmtime 49.0.3 `serve`'s
  reading on all 28 of its rows, four of them new in `v0.17.0`, which read the transmission future from the guest.
  C4 ([#1380](https://github.com/scttfrdmn/burroughs/issues/1380)) serves a fork-built Go `net/http` service through
  it, and C5 ([#1430](https://github.com/scttfrdmn/burroughs/issues/1430)) another, which at a ceiling of 8 holds
  eight requests in one instance, streams, sends and reads trailers, and sees a departed client end its request
  context. The named divergences from wasmtime are reuse counted to the task's exit, not its return; the page's name;
  no log line for an `error-code`; header names in Go's canonical spelling and sorted order; an environment that
  holds only what `Env` gives, empty by default (wasmtime sets `INSTANCE_ID`), and an empty stdin; and, read on
  wasmtime in `v0.17.0`, a transmission future that
  resolves `connection-terminated` for a body its client cuts, and the trailers' own code for trailers resolved as an
  error, where wasmtime 49.0.3 resolves `ok` for both (ADR 0137's postscript).

### `ComponentValue` and `ComponentType`

Four WIT kinds cross the boundary, in both directions, as they have since `v0.7.0`:

| WIT | Type | Construct | Read |
| --- | --- | --- | --- |
| `u32` | `ComponentTypeU32()` | `ComponentU32(uint32)` (cannot fail) | `U32() (uint32, bool)` |
| `string` | `ComponentTypeString()` | `ComponentString(string) (ComponentValue, error)`: refuses invalid UTF-8 | `Str() (string, bool)` |
| `list<T>` | `ComponentTypeList(elem) (ComponentType, error)` | `ComponentList(elem, vals...) (ComponentValue, error)` | `List() ([]ComponentValue, bool)` |
| `record` | `ComponentTypeRecord(fields...) (ComponentType, error)` | `ComponentRecord(t, map[string]ComponentValue) (ComponentValue, error)` | `Field(name) (ComponentValue, bool)` |

A WIT `tuple` comes back as a record, because that is what the Canonical ABI turns it into.

The rules behind this table:

- **Mistakes are refused at construction.** `ComponentList` checks every element's type structurally (observed:
  `list element 0 is string, but the list's element type is u32`). `ComponentRecord` needs exactly the declared
  keys, so a missing field (`record field "b" is missing`) or an extra one is refused. `ComponentTypeRecord`
  refuses an empty field set, a duplicate label, or a label that is not valid WIT.
- **Field order comes from the type**, not from the map. Pass fields to `ComponentTypeRecord` in the order the
  component's WIT declares them, because that order is the byte layout.
- **A second check runs at the call.** A well-formed value passed to a parameter of a different type is refused as
  **the caller's error**, matching no sentinel, as a mistyped `Instance.Call` argument is. The message names the
  parameter, the declared type and the given type (observed, in [tutorial 3](tutorials/03-components.md)'s output).
  Until `v0.12.0` it was classed `ErrUnsupported`, which wrongly blamed the engine
  ([#1129](https://github.com/scttfrdmn/burroughs/issues/1129), fixed).
- **`Str()` versus `String()`**: `Str()` returns a string value's *content*. `String()` is a debug rendering
  (`string("burroughs")`, `u32(42)`) and is truncated for long values.
- **The zero `ComponentValue` and the zero `ComponentType` name no type.** They are refused wherever they are used.
- **Every other kind is refused by name, as `ErrUnsupported`**: `bool`, the other integer widths, floats, `char`,
  `variant`, `enum`, `option`, `result`, `flags`, and `own`/`borrow` resource handles. The `ComponentKind` enum lists
  them so that a refusal can name what it refused.
- There is no accessor for a returned value's type beyond `Kind()`. You are expected to know the signature you
  called (ADR 0097).

---

## Errors

Every sentinel is matched with `errors.Is`. The wrapped message carries the detail.

| Sentinel | Means | Where |
| --- | --- | --- |
| `ErrMalformed` | not a module this decoder can read | load |
| `ErrInvalid` | well-formed, breaks a typing rule | load |
| `ErrDeclined` | validator has no rule yet for a construct | load, `Strict` only (`Instance.Decline` otherwise) |
| `ErrGated` | well-formed, uses a proposal whose gate is off | load |
| `ErrUnlinkable` | an import nothing supplies | load (core path) |
| `ErrUnsupported` | the engine does not implement this, or an unknown `Feature`, or a `Feature` the path does not accept (since `v0.20.0`, `FeatureStackSwitching` on a component), or a component kind or form not modelled; since `v0.24.0` also a stream or future result `Component.Call` cannot hold, after the guest ran (ADR 0193), and since `v0.25.0` a canon over a 64-bit memory (grave #1887) | load or point of use |
| `ErrCancelled` | a `Component.Call` whose context was cancelled, after the task ended | component call |
| `ErrComponentClosed` | a `Component.Call` after `Close` | component call |
| `ErrInstanceLocked` | a `Component.Call` after an earlier trap, which it wraps as that `*Trap`; since `v0.23.0` it wraps the cause of any other lock too, such as a host function's failure, or a cross-component callee's unsupported form or engine error. A lock whose cause is an unsupported form, whatever set it, also wraps `ErrUnsupported` (ADR 0186) | component call |
| `ErrCloseIncomplete` | `Close` hit its bound with calls, or requests its `Handler` serves, still cancelling; since `v0.18.0` also an `Instance.Close` or `WASIP1Process.Close` that reached its bound | `Close` |
| `ErrThreadFault` | since `v0.18.0`: a trap ended a thread the guest started. Wraps that `*Trap`. | `WASIP1Config.Run`, `WASIP1Process.Fault` and `Join` |
| `ErrTerminated` | since `v0.18.0`: a call, `_start` or a thread that `Close` ended while it ran | `Instance.Call`, `WASIP1Process.Wait` and `Join` |
| `ErrClosed` | since `v0.18.0`: a request after `Instance.Close` or `WASIP1Process.Close`, which never started | `Instance` and `WASIP1Process` methods |
| `ErrStopDeadline` | since `v0.18.0`: `Stop`'s deadline passed first; the instance is stopped all the same | `Stop` |
| `ErrStopInProgress` | since `v0.18.0`: a `Stop` while an earlier one has not been resumed | `Stop` |
| `ErrUnknownThread` | since `v0.18.0`: no status for that thread here | `WASIP1Process.Join` |
| `*Trap` (type) | the module ran correctly and the program trapped | call or run |

A sketch of a complete switch is in [tutorial 4](tutorials/04-traps-and-refusals.md).
