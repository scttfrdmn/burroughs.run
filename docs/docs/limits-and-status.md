---
wip: true
---

# Known limits and status

*This list is as of `v0.14.0` (2026-11-22). It is drawn from that release's **Known limits** in
`CHANGELOG.md`, from the repository README, and from behaviour observed while writing these docs; observed items are
marked. The issue states were read from GitHub's issues API on 2026-11-22. For anything later, check the newest release block in
`CHANGELOG.md`.*

## Phase

Burroughs is in **v1, the threads phase** (decision 0099). v0's closure conditions were all discharged at `v0.4.0`.
v1 is not finished, and `1.0.0` is reserved: the project stays on `0.x`. Releases map minors to milestones, so a
version number says which conformance milestone was reached.

## What works

- **Core WebAssembly**, MVP and Wasm 2.0, plus SIMD, relaxed SIMD, and since `v0.12.0` extended constant
  expressions, tail calls, multi-memory and memory64, through `Instantiate` / `Instance.Call` and `burroughs run`. The
  spec suite's core board reported 0 failures at `v0.14.0`, unchanged from `v0.13.0` and `v0.12.0` (see
  [Conformance](concepts.md#conformance-the-spec-suite-board)).
- **WASI preview 1 commands**, such as Go programs built with `GOOS=wasip1`, through `WASIP1Config.Run` and
  `burroughs run`, with args, env, the standard streams, read-only preopens and writable scratch preopens.
- **Guest-started threads on that path** (since `v0.12.0`, [#1122](https://github.com/scttfrdmn/burroughs/issues/1122)).
  A module that imports `"burroughs" "spawn"`, with type `(i32) -> ()` or `(i32) -> (i32)`, and exports `mstart`
  of type `(i32) -> ()`, starts a new agent on an OS thread over its shared memory each time it calls the import.
  Contract §2 T-1 names the door. `v0.12.0`'s end-to-end witness is a fork-built Go program whose output matches
  stock Go's, with several agents executing at once.
- **Components**: loading, typed calls with `u32` / `string` / `list` / `record` values, the async component ABI,
  cancellation through `context`, `Close`, and `wasi:cli/run` worlds.
- **Component-model threads** (`gate:cm-threads`, phase 1) start through the component paths. They are cooperative
  and run one at a time per instance.
- **WASI 0.3 for a single-threaded component** (since `v0.14.0`): `wasi:cli`, `wasi:clocks`, `wasi:random`,
  `wait-for` and `wait-until`, `wasi:sockets` TCP and name lookup, with the network denied unless granted. A Go
  program built by the Phase 4 fork for `GOOS=wasip3` runs on it. The release's witness is C2
  ([#1242](https://github.com/scttfrdmn/burroughs/issues/1242)), a fork-built `net/http` server under
  `burroughs run --inherit-network` whose every response is byte-identical to what the same source built by stock Go
  serves, and to what wasmtime 49.0.3 serves. The fork is not published. Details are under
  [WASI coverage](#wasi-coverage).

## Limits on default-on paths (from v0.14.0's release notes)

Every issue below is open.

- **WASI 0.3 gaps:**
  - **Guest-defined resources:** `resource.new` and `resource.rep` refuse at call
    ([#1251](https://github.com/scttfrdmn/burroughs/issues/1251)).
  - **Sync `stream.read`:** refused at instantiate ([#1272](https://github.com/scttfrdmn/burroughs/issues/1272)).
  - **Host-to-host copy:** a host-produced stream handed to `write-via-stream` is refused at call
    ([#1273](https://github.com/scttfrdmn/burroughs/issues/1273)).
  - **Async host import results:** the result type isn't checked against the host's declaration
    ([#1279](https://github.com/scttfrdmn/burroughs/issues/1279)).
  - **Zero-length reads:** a zero-length read of a host-produced stream diverges from wasmtime
    ([#1302](https://github.com/scttfrdmn/burroughs/issues/1302)).
- **Sockets:** IPv6 and wildcard listeners, the listen backlog, and the remaining accept errors are unmeasured
  ([#1285](https://github.com/scttfrdmn/burroughs/issues/1285)). Name lookup does no IDNA or percent-decoding
  ([#1287](https://github.com/scttfrdmn/burroughs/issues/1287)).
- **Cross-component handles:** borrow, stream, future, nested and async-arm handles are refused by name rather than
  moved ([#1317](https://github.com/scttfrdmn/burroughs/issues/1317)).
- **Futures:**
  - Future ends carry no type, and `future.write`'s `def:GuestBuffer` traps aren't modelled
    ([#1282](https://github.com/scttfrdmn/burroughs/issues/1282), item 1).
  - A future read that meets a parked write parks, and `futureDrop` doesn't notify the other end
    ([#1325](https://github.com/scttfrdmn/burroughs/issues/1325)).
- **Canonopt validation:** three rules that need flattening at load are unenforced: the post-return type, the lift
  callee's type, and memory or realloc required by the signature
  ([#1321](https://github.com/scttfrdmn/burroughs/issues/1321)).
- **Stdin:** a stdin producer blocked in `Read` at `Close` consumes one more chunk of the reader. A cancellable
  reader is a public-API question ([#1274](https://github.com/scttfrdmn/burroughs/issues/1274)).
- **ADR 0128's limit:** after a guest wait ends, an embedder program that later deadlocks outside any guest wait
  may hang where it would have died with Go's fatal, because the wait's stopped timer stays in a P's heap for a
  while. It has no issue of its own; ADR 0128 records it.
- **Carried from earlier releases:**
  - **A Phase 4 fork guest whose goroutine spins without allocating is never preempted**
    ([#1064](https://github.com/scttfrdmn/burroughs/issues/1064), unscheduled). Its stop-the-world never completes.
    Stock Go completes the same program. The work is fork-side preemption. Contract §3 SP-1 says the guest should not
    need to instrument itself.
  - **A Go runtime fatal on CI's arm64 runner** in `internal/spec`
    ([#1089](https://github.com/scttfrdmn/burroughs/issues/1089)), specific to that runner's CPU so far as anything
    has measured. `v0.13.0`'s notes give the measured picture: it shows only on GitHub's `ubuntu-24.04-arm` runners
    (Azure Cobalt 100), in about 1 in 1,315 whole-package runs, and was not seen on AWS Graviton3, 4 or 5, on two
    DGX Sparks, or on x86-64. What a CI run sees is an occasional arm64 red that passes on re-run.

**No longer limits as of `v0.14.0`:**
- **Nothing on `v0.13.0`'s list was resolved.** Both of its limits, #1064 and #1089, are carried above.
- **Fixed in `v0.14.0`, and never on a release's list:**
  - a guest wait that nothing can wake ended the host process with Go's deadlock fatal; it now blocks, as in
    wasmtime 49.0.3 ([#1303](https://github.com/scttfrdmn/burroughs/issues/1303), ADR 0128);
  - a handle in a cross-component call crossed as a raw table index, so the callee used whatever its own table held
    there; a host resource's `own` now moves, and the rest are refused by name
    ([#1281](https://github.com/scttfrdmn/burroughs/issues/1281));
  - canon options the component model's validation refuses, such as `async` on a sync function type, loaded and
    ran; they are `ErrInvalid` at load ([#1314](https://github.com/scttfrdmn/burroughs/issues/1314));
  - an exit through `Component.Call` read as *"host function trapped"*; it names the exit
    ([#1265](https://github.com/scttfrdmn/burroughs/issues/1265)).
- **Dropped at `v0.13.0`, and still off the list:** a shared-everything-threads encoding is refused by name as
  `ErrUnsupported` ([#1120](https://github.com/scttfrdmn/burroughs/issues/1120), closed); a guest that calls
  `runtime.LockOSThread` and then needs another M runs on the Phase 4 fork, whose fix is merged, with the torture
  suite's `c4lock` as its witness ([#1157](https://github.com/scttfrdmn/burroughs/issues/1157)); and `Close` with a
  zero bound on Windows ([#945](https://github.com/scttfrdmn/burroughs/issues/945), open under the Windows ruling).

**Off by default, so not on these paths:** `array.new*`'s backing allocation is not polled, so a stop can take more
than 1 ms on a GC array of roughly 64 Ki elements or more (ADR 0104,
[#1138](https://github.com/scttfrdmn/burroughs/issues/1138)). It matters only with GC, which is gated off by default
and cannot be turned on publicly.

## Limits of the public surface

- **Threads start only where a guest asks.** The `"burroughs" "spawn"` door is served on the WASI preview-1 paths
  (`WASIP1Config.Run`, `burroughs run`). The rest is unchanged since `v0.11.0`:
  - core `Instantiate` supplies no imports, so a core module's shared memory has one agent, and
    `memory.atomic.wait` on it can only time out (observed: [tutorial 4](tutorials/04-traps-and-refusals.md)), or,
    with no timeout, block for ever;
  - the public API has no host-side spawn, join, stop or host-function registration (host-started threads are not
    built);
  - a component's `thread.spawn-ref` is refused by name, and `thread.spawn-indirect` is refused at decode.
- **No host imports on the core path.** `Config` has no import set and no feature set. Any import is
  `ErrUnlinkable` at load. The only host APIs a guest can reach are WASI preview 1 (via `WASIP1Config`) and the WASI
  0.2 and WASI 0.3 subsets for components.
- **Two proposals cannot be enabled at all through the public API**: GC and exception handling. The only `Feature`
  is `threads`. (The four Wasm 3.0 proposals that flipped in `v0.12.0` are on by default, and can only be turned
  *off*, by their environment rollbacks.)
- **Core calls cannot be cancelled.** `Instance.Call` takes no `context`.
- **No exported-global enumeration** and no global writes. Memories and tables are not exposed.
- **Component values**: only `u32`, `string`, `list` and `record` cross the boundary (a `tuple` arrives as a record).
  `bool`, the other integer and float widths, `char`, `variant`, `enum`, `option`, `result`, `flags` and resource
  handles are refused by name as `ErrUnsupported`.
- **Calls into one `Component` execute one at a time** (ADR 0101), as the component model specifies.
- **`Instance` concurrency is not documented.**

## WASI coverage

- **Preview 1**: reads under granted directories, the standard streams, args, env and `proc_exit`. Under a
  `Writable` grant, `path_create_directory`, `path_unlink_file`, `path_remove_directory`, `fd_pwrite` and
  `path_open`'s create and truncate modes also work. Twenty functions still answer `ENOSYS` (ADR 0091's amendment counts 21; the host refuses 20).
- **WASI 0.2 for components is partial.**
  - `wasi:cli`: run, exit, stdout, stderr and stdin. `environment.get-arguments` returns `ComponentConfig.Args`.
    **`get-environment` always returns an empty list.**
  - `wasi:io`: output-stream `write`, `check-write`, `blocking-write-and-flush` and `blocking-flush`; input-stream
    `blocking-read`; `error.to-debug-string`.
  - `wasi:filesystem`: only `preopens.get-directories`, which returns **an empty list**, and descriptor drop.
  - **Absent**: clocks, random, sockets and http, and filesystem operations beyond the above.
- **WASI 0.3 for components is served to a single-threaded component** (since `v0.14.0`). An import is keyed by its
  name and its semver class, so a 0.2 import and a 0.3 import of the same interface never bind each other's
  implementation (ADR 0115).
  - `wasi:cli`: run, `exit` and `exit-with-code`, stdin (`read-via-stream`), stdout and stderr (`write-via-stream`),
    and `environment.get-arguments`. **`get-environment` returns an empty list**, and `get-initial-cwd` and the
    `terminal-*` getters return none.
  - `wasi:clocks`: the monotonic clock (`now`, `get-resolution`, `wait-for`, `wait-until`) and the system clock.
  - `wasi:random`: `random`, `insecure` and `insecure-seed`.
  - `wasi:sockets`: TCP (`create`, `connect`, `bind`, `listen`, `set-listen-backlog-size`, `send`, `receive` and
    the address getters), granted by `ComponentConfig.InheritNetwork`; and `ip-name-lookup`'s `resolve-addresses`,
    granted by `AllowNameLookup`. With neither, the network is denied.
  - `wasi:filesystem`: only `preopens.get-directories`, which returns **an empty list**.
  - **Absent**: http, UDP, and filesystem operations beyond the above.
  - **Across more than one thread** it is not served: that is the `v0.15.0` (proposed) milestone.

## CLI quirks (observed)

- **`inspect` does not understand components** (it reports them as malformed).
- **A component takes no `--dir`, `--scratch` or `--env`, and no function name**: each is refused by name as a usage
  error (exit 2), and its arguments go after `--`. A core module refuses `--features` by name (exit 2). These were
  [#1128](https://github.com/scttfrdmn/burroughs/issues/1128), fixed in `v0.12.0`, which also routes a component
  correctly whatever flags are given. Details are in the [CLI reference](cli.md#components-through-the-cli).
- **Caller mistakes on `Instance.Call`** (arity, type, unknown export) match no sentinel, and the CLI maps them to
  exit 1. Since `v0.12.0` a mistyped `Component.Call` argument is classed the same way, as the caller's error
  ([#1129](https://github.com/scttfrdmn/burroughs/issues/1129), fixed).

## Platforms

- **Built and tested:** 64-bit Linux (`ubuntu-24.04`, x86-64 and arm64 runners) and macOS (development, plus a darwin
  CI job).
- **Windows** runs the test suite in a separate CI workflow that is measured, not a gate, and does not block a merge. Treat it as unsupported.
- **32-bit targets:** no claim.
- **Threads default**: ADR 0106's claim covers linux and darwin. `DefaultFeatures` itself does not check the OS, so a Windows build admits the grammar too, untested.

## Not started

- **Stack switching** (contract §7, the v2 rung).
- **A compiler.** No rung of the ladder adds one.
- **Production hardening against hostile modules** is a stated non-goal of contract v0.1 (§1.4).
