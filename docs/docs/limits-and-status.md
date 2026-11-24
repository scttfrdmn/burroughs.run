---
wip: true
---

# Known limits and status

*This list is as of `v0.15.0` (2026-11-24). It is drawn from that release's **Known limits** in
`CHANGELOG.md`, from the repository README, and from behaviour observed while writing these docs; observed items are
marked. The issue states were read from GitHub's issues API on 2026-11-24. For anything later, check the newest
release block in `CHANGELOG.md`.*

## Phase

Burroughs is in **v1, the threads phase** (decision 0099). v0's closure conditions were all discharged at `v0.4.0`.
v1 is not finished, and `1.0.0` is reserved: the project stays on `0.x`. Releases map minors to milestones, so a
version number says which conformance milestone was reached.

## What works

- **Core WebAssembly**, MVP and Wasm 2.0, plus SIMD, relaxed SIMD, and since `v0.12.0` extended constant
  expressions, tail calls, multi-memory and memory64, through `Instantiate` / `Instance.Call` and `burroughs run`. The
  spec suite's core board reported 0 failures at `v0.15.0`, unchanged from `v0.14.0`, `v0.13.0` and `v0.12.0` (see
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
- **WASI 0.3 for a component** (since `v0.14.0`): `wasi:cli`, `wasi:clocks`, `wasi:random`, `wait-for` and
  `wait-until`, `wasi:sockets` TCP and name lookup, with the network denied unless granted. A Go program built by the
  Phase 4 fork for `GOOS=wasip3` runs on it. `v0.14.0`'s witness is C2
  ([#1242](https://github.com/scttfrdmn/burroughs/issues/1242)), a fork-built `net/http` server under
  `burroughs run --inherit-network` whose every response is byte-identical to what the same source built by stock Go
  serves, and to what wasmtime 49.0.3 serves. The fork is not published. By default a component executes guest code
  on one agent at a time. Details are under [WASI coverage](#wasi-coverage).
- **WASI 0.3 across more than one thread, behind `gate:cm-shared-memory`, off by default** (since `v0.15.0`,
  `BURROUGHS_CM_SHARED_MEMORY=1`). A component's canonical memory may be shared (ADR 0129), its agents execute guest
  code at once, each a thread of its spawner's task (ADR 0130), and it starts them itself through the spawn door
  `burroughs:threads/spawn@0.1.0` (ADR 0131). The release's witness is C3
  ([#1345](https://github.com/scttfrdmn/burroughs/issues/1345)): a Go program at GOMAXPROCS 4, built by the Phase 4
  fork, runs inside a component under `burroughs run --inherit-network`, and its output and its `net/http` server's
  answers to a client outside the instance match stock Go's native reading byte for byte, 10 of 10. Its 4-way
  rendezvous of spinning goroutines closed 4 of 4 in every run, which only four agents executing at once can reach.
  Such a component is **Burroughs-only**: the Canonical ABI requires an unshared canonical memory, so no other engine
  or validator accepts it. Its limits are [listed separately](#behind-gatecm-shared-memory-off-by-default).

## Limits on default-on paths (from v0.15.0's release notes)

Nineteen limits, each with its issue, and ADR 0128's, which has none. Every issue below was read open.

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
- **Futures and streams:**
  - Future ends carry no type, and `future.write`'s `def:GuestBuffer` traps aren't modelled
    ([#1282](https://github.com/scttfrdmn/burroughs/issues/1282), item 1).
  - Five built-in checks diverge from the pin: `future.drop-readable` mid-copy, the sync `future.cancel-write` on a
    joined writer, the stream sync-cancel's check order, the element type, and a read of an already-read future end
    ([#1364](https://github.com/scttfrdmn/burroughs/issues/1364)).
  - A sync `future.read` or `future.write` is bound as the async form, so it returns BLOCKED where the pin and
    wasmtime 49.0.3 block ([#1352](https://github.com/scttfrdmn/burroughs/issues/1352)).
  - A second `future.write` after a CANCELLED one traps where the pin returns the end to IDLE
    ([#1353](https://github.com/scttfrdmn/burroughs/issues/1353)).
  - A host import given a stream argument of the wrong kind is refused with `ErrLinkRefused` where the pin's lift
    traps ([#1367](https://github.com/scttfrdmn/burroughs/issues/1367), split from #1325).
- **Canonopt validation:** three rules that need flattening at load are unenforced: the post-return type, the lift
  callee's type, and memory or realloc required by the signature
  ([#1321](https://github.com/scttfrdmn/burroughs/issues/1321)).
- **Error classes:** a `flags` type with no labels or more than 32, and a cross-component handle refusal, reach an
  embedder unclassified through some doors, so `burroughs run` exits 1 for the first
  ([#1331](https://github.com/scttfrdmn/burroughs/issues/1331)). `ErrUnsupportedForm`'s doc says it is unreachable
  from outside, and `burroughs run` reaches it ([#1346](https://github.com/scttfrdmn/burroughs/issues/1346)).
- **Stdin:** a stdin producer blocked in `Read` at `Close` consumes one more chunk of the reader. A cancellable
  reader is a public-API question ([#1274](https://github.com/scttfrdmn/burroughs/issues/1274)).
- **ADR 0128's limit:** after a guest wait ends, an embedder program that later deadlocks outside any guest wait
  may hang where it would have died with Go's fatal, because the wait's stopped timer stays in a P's heap for a
  while. It has no issue of its own; ADR 0128 records it.
- **Carried from earlier releases, still open:**
  - **A Phase 4 fork guest whose goroutine spins without allocating is never preempted**
    ([#1064](https://github.com/scttfrdmn/burroughs/issues/1064), unscheduled). Its stop-the-world never completes.
    Stock Go completes the same program. The work is fork-side preemption. Contract §3 SP-1 says the guest should not
    need to instrument itself.
  - **A Go runtime fatal on CI's arm64 runner** in `internal/spec`
    ([#1089](https://github.com/scttfrdmn/burroughs/issues/1089)), specific to that runner's CPU so far as anything
    has measured. `v0.13.0`'s notes give the measured picture: it shows only on GitHub's `ubuntu-24.04-arm` runners
    (Azure Cobalt 100), in about 1 in 1,315 whole-package runs, and was not seen on AWS Graviton3, 4 or 5, on two
    DGX Sparks, or on x86-64. What a CI run sees is an occasional arm64 red that passes on re-run.

### Behind `gate:cm-shared-memory`, off by default

These are not on a default-on path. `v0.15.0` lists them because the gate is its subject.

- **Windows:** a multi-threaded Go component runs out of memory at the 128-page cap. On a port without an
  address-space reservation, a shared memory cannot grow past 128 pages
  ([#1165](https://github.com/scttfrdmn/burroughs/issues/1165), open; its repair is
  [#674](https://github.com/scttfrdmn/burroughs/issues/674), open). Both of C3's tests are mapped to those issues on
  the Windows lane.
- **A loop with no call holds off a stop-the-world** in a multi-threaded `wasip3` guest until it ends, as in a
  `wasip1` one. Go's wasm `blockGeneric`, hashing one large write, is such a loop, and C3 hashes in 4 KiB writes for
  that reason ([#1064](https://github.com/scttfrdmn/burroughs/issues/1064)).
- **Refused by name, not built** (ADR 0130): a spawned agent's late result store that would need `cabi_realloc` off
  its own goroutine, and a spawned agent's `thread.new-indirect`, `thread.resume-later`, `thread.suspend` and
  switching calls.
- **The spawn door must be imported by the core module that exports `mstart`.** Another shape is refused at link
  (ADR 0131).
- **ADR 0132's named limit:** an agent's exit or trap tears down its own core instance's agents. A run lifted from
  another core instance and parked inside this one's code is not reached. No committed guest has that shape.

**Behind the GC gate, also off by default:** `array.new*`'s backing allocation is not polled, so a stop can take
more than 1 ms on a GC array of roughly 64 Ki elements or more (ADR 0104,
[#1138](https://github.com/scttfrdmn/burroughs/issues/1138), open). It matters only with GC, which is gated off by
default and cannot be turned on publicly.

### No longer limits

**As of `v0.15.0`:**

- **`v0.14.0`'s futures limit is fixed** ([#1325](https://github.com/scttfrdmn/burroughs/issues/1325), closed):
  - a future read that meets a parked write completes both ends, where both parked for ever
    ([#1354](https://github.com/scttfrdmn/burroughs/pull/1354)). Two repairs ride with it: a future write's event
    payload is the bare result, where it packed `progress << 4`, and `future.cancel-write` on a write a read has
    completed, whose event is not yet taken, returns COMPLETED where it trapped;
  - a reader's drop notifies its writer DROPPED, so the writer's next write returns at once. `future.drop-writable`
    and `future.cancel-read` are bound, so a component importing either links, where it was refused by name
    ([#1362](https://github.com/scttfrdmn/burroughs/issues/1362));
  - the third item of #1325, a host import's wrong-kind stream argument, is not fixed: it was split out, and is carried
    above as #1367.
- **Every other limit on `v0.14.0`'s list is carried above**, each issue still open.
- **Fixed in `v0.15.0`, and never on a release's list:** a waitable set delivered events in join order by scanning
  every member; it delivers them in the order they became ready, at O(1) per event
  ([#1338](https://github.com/scttfrdmn/burroughs/issues/1338)). With the gate off, a shared canonical memory's
  refusal said the pin set no rule; it names the pin's rule and the variable that admits the extension
  ([#1335](https://github.com/scttfrdmn/burroughs/issues/1335)).

**At `v0.14.0`:** nothing on `v0.13.0`'s list was resolved; #1064 and #1089 are both still carried.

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

## Limits of the public surface

- **Threads start only where a guest asks.** The `"burroughs" "spawn"` door is served on the WASI preview-1 paths
  (`WASIP1Config.Run`, `burroughs run`). The rest is unchanged since `v0.11.0`:
  - core `Instantiate` supplies no imports, so a core module's shared memory has one agent, and
    `memory.atomic.wait` on it can only time out (observed: [tutorial 4](tutorials/04-traps-and-refusals.md)), or,
    with no timeout, block for ever;
  - the public API has no host-side spawn, join, stop or host-function registration (host-started threads are not
    built);
  - a component's `thread.spawn-ref` is refused by name, and `thread.spawn-indirect` is refused at decode;
  - since `v0.15.0`, a component starts agents through `burroughs:threads/spawn@0.1.0`, but only behind the
    default-off `gate:cm-shared-memory`, and no `ComponentConfig` field or `Feature` turns that gate on: only
    `BURROUGHS_CM_SHARED_MEMORY=1` does.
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
- **Calls into one `Component` execute one at a time** (ADR 0101), as the component model specifies. With
  `gate:cm-shared-memory` on, the agents a call spawns run in parallel inside it, but calls still serialise
  (ADR 0130).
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
- **WASI 0.3 for components is served** (since `v0.14.0`). An import is keyed by its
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
  - **Across more than one thread**, since `v0.15.0`, behind `gate:cm-shared-memory`, off by default: the same
    host, served to agents running at once. A `waitable-set.wait` blocked on one agent returns when another agent
    makes its event ready, and at shutdown (contract §6 R-1 as amended,
    [#1338](https://github.com/scttfrdmn/burroughs/issues/1338)), and an event one agent takes carries the payload
    another agent wrote ([#1339](https://github.com/scttfrdmn/burroughs/issues/1339)).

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
  **A multi-threaded Go component does not run on Windows** ([#1165](https://github.com/scttfrdmn/burroughs/issues/1165),
  repair [#674](https://github.com/scttfrdmn/burroughs/issues/674); see
  [above](#behind-gatecm-shared-memory-off-by-default)).
- **32-bit targets:** no claim.
- **Threads default**: ADR 0106's claim covers linux and darwin. `DefaultFeatures` itself does not check the OS, so a Windows build admits the grammar too, untested.

## Not started

- **Stack switching** (contract §7, the v2 rung).
- **A compiler.** No rung of the ladder adds one.
- **Production hardening against hostile modules** is a stated non-goal of contract v0.1 (§1.4).
