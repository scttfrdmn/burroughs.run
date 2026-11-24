---
wip: true
---

# Roadmap

***Subject to change**. This page states only what is decided or scheduled, without dates.
The authority is the GitHub tracker: milestones are the phase ladder, and an issue joins a milestone when it is
scheduled, not when it is filed. Read on 2026-11-24, after `v0.15.0`.*

## The phase ladder

The project moves through a sequence of artifacts. Each rung corresponds to sections of the contract:

| Rung | Contract | Artifact | State |
| --- | --- | --- | --- |
| **v0**: interpreter | — | decoder, internal form, validator, interpreter; the MVP core suite green; every Wasm 3.0 gate present with its default a recorded decision | **done**, at `v0.4.0` |
| **v1**: threads + safepoints | §§2–5 | OS-thread spawn, futex wait/notify, engine-native stop-the-world, the §4 boundary memory model and its litmus battery | **current phase.** Engine mechanism and battery built. Guest-started threads reach the public `wasip1` paths since `v0.12.0`, and a component's own spawn door since `v0.15.0`, behind the default-off `gate:cm-shared-memory`; host-started threads are not built. |
| **v2**: stack switching | §7 | growable continuation stacks (a `morestack` analog), walkable at a safepoint for a guest GC | not started |
| **v3**: component model + WASI 0.3 | §6 | batch readiness (`poll_ready`), guest-pulled readiness, a host-owned event loop shared across component instances | the component model and async ABI are on by default. Since `v0.14.0`, WASI 0.3 is served to a component. Since `v0.15.0`, R-1 is amended so that `waitable-set.wait` and `.poll` discharge `poll_ready`, its cross-agent wake is built, and WASI 0.3 across more than one thread is built behind `gate:cm-shared-memory`, off by default. |

Engine releases are `0.x` minors, each mapped to a milestone. `1.0.0` is reserved and is not on this page.

## Done in v0.15.0: WASI 0.3 across more than one thread, behind a gate

`v0.15.0` (2026-11-24) adds `gate:cm-shared-memory`, **off by default**: with `BURROUGHS_CM_SHARED_MEMORY=1`, a
component's canonical memory may be shared (ADR 0129), its agents execute guest code at once, each a thread of its
spawner's task (ADR 0130), and it starts them itself through the spawn door `burroughs:threads/spawn@0.1.0`
(ADR 0131). The gate was added, not flipped, and a component using it is Burroughs-only, because the Canonical ABI
requires an unshared canonical memory. The milestone's outcome witness is C3
([#1345](https://github.com/scttfrdmn/burroughs/issues/1345)): a Go program at GOMAXPROCS 4, built by the Phase 4
fork (which is not published), runs inside a component under `burroughs run --inherit-network`, on four agents at once, and its output and its
`net/http` server's answers match stock Go's byte for byte. The milestone's other named items were discharged: §6
R-1's wake clause ([#1048](https://github.com/scttfrdmn/burroughs/issues/1048), discharged by E4,
[#1338](https://github.com/scttfrdmn/burroughs/issues/1338)), R-3's cross-agent payload witness
([#1227](https://github.com/scttfrdmn/burroughs/issues/1227), discharged by E5,
[#1339](https://github.com/scttfrdmn/burroughs/issues/1339)), and the contract's R-1 amendment and R-4 and T-1
appends, on Scott's stamp on [#1334](https://github.com/scttfrdmn/burroughs/issues/1334). By default it also fixed
`v0.14.0`'s futures limit ([#1325](https://github.com/scttfrdmn/burroughs/issues/1325)). The plan and its rulings are
on [#1332](https://github.com/scttfrdmn/burroughs/issues/1332). A multi-threaded Go component does not run on Windows
([#1165](https://github.com/scttfrdmn/burroughs/issues/1165)); that and the rest of its known limits are on
[Known limits and status](limits-and-status.md).

## Next: not yet planned

No milestone after `v0.15.0` exists on the tracker. The
[`v0.15.0` (proposed) milestone](https://github.com/scttfrdmn/burroughs/milestone/14) is still open, holding only
its plan ([#1332](https://github.com/scttfrdmn/burroughs/issues/1332)) and its release block
([#1368](https://github.com/scttfrdmn/burroughs/issues/1368)). This page will name the next milestone when one is
scheduled. Filesystem and http for WASI 0.3, which that milestone's description carried over from `v0.14.0`, were not
reached in `v0.15.0` either.

## Done in v0.14.0: WASI 0.3 for a single-threaded component

`v0.14.0` (2026-11-22) serves WASI 0.3 to a component that imports it: `wasi:cli`, `wasi:clocks`, `wasi:random`,
`wait-for` and `wait-until`, `wasi:sockets` TCP and name lookup, with the network denied unless granted
(`ComponentConfig.InheritNetwork` and `AllowNameLookup`, `burroughs run --inherit-network` and
`--allow-ip-name-lookup`). The Phase 4 Go fork, which is not published, builds programs for `GOOS=wasip3` against it
(ADR 0114). The milestone's outcome witness is C2 ([#1242](https://github.com/scttfrdmn/burroughs/issues/1242)): a
fork-built `net/http` server serves a client outside the instance under `burroughs run --inherit-network`, and every
response is byte-identical to what the same source built by stock Go serves, and to what wasmtime 49.0.3 serves. The
plan and its rulings are on [#1140](https://github.com/scttfrdmn/burroughs/issues/1140). Its known limits are on
[Known limits and status](limits-and-status.md).

## Done in v0.12.0: guest-started threads, and four flips

`v0.12.0` (2026-10-28) delivered its milestone's headline, issue
[#1122](https://github.com/scttfrdmn/burroughs/issues/1122): *a fork-built Go program runs with real threads through
the public paths, with nothing supplied beyond the module*. It also fixed
[#1128](https://github.com/scttfrdmn/burroughs/issues/1128) and
[#1129](https://github.com/scttfrdmn/burroughs/issues/1129), and turned four Wasm 3.0 proposals on by default:
extended constant expressions, tail calls, multi-memory and memory64. Its open known limit on the threads side was the
Phase 4 fork's `LockOSThread` crash ([#1157](https://github.com/scttfrdmn/burroughs/issues/1157)), which the fork's
fix cleared for `v0.13.0`.

The open v1 issues around it include engine-native safepoints and `stop(deadline)` as public surface (#515), and the
contract's open question on cancelling blocked host calls (§10.4, H-3, #13). The per-thread execution context
(#514) was closed on 2026-11-07. Host-started threads (a spawn in the Go API) are not built.

## Default-off gate flips

**Two proposals stay gated off by default: GC and exception handling**, each with open work (#95; #172, #262). The
conformance harness runs a per-gate lane for each default-off gate, measuring what turning that gate on alone would
change, and the forecasts for the six original flips are on [#1131](https://github.com/scttfrdmn/burroughs/issues/1131).
Four of the six flipped in `v0.12.0`, each its own stamped event with a stated rollback (`BURROUGHS_<GATE>=0`), and
each listed in `CHANGELOG.md` under **Added** with its `gate:` name. **Of the 182 vectors that need two or more gates
at once, none was answered by those four alone**: each also needs EH or GC.

Turning a gate on by default and adding a public `Feature` to request it are separate things. No `Feature` is decided
for GC or exception handling.

## Later

- **The rest of WASI 0.3** (v3): what contract §6 asks beyond what `v0.15.0` serves, including WASI 0.3's
  filesystem and http. The contract's open component-model questions include §10.2 (implement the
  canonical ABI in-house, or interoperate with wasm-tools/jco) and §10.6 (`GOOS=wasip3` ABI negotiation: which
  clauses become reference host requirements in an eventual Go port proposal).
- **Stack switching** (v2): contract §7, with §10.5 (the continuation-walk interface for GC scanning) open.
- **More component value kinds**: the component value surface grows when a guest needs a kind (ADR 0085's
  guest-driven rule). No specific next kind is scheduled.
- **Preview 1 retirement**: `WASIP1Config` is described as an on-ramp, to be retired once a Go toolchain that emits
  WASI 0.3 is usable (#688, now closed, was the recon of that condition).

## Not on the roadmap

- A compiler or JIT.
- Browser embedding (contract §1).
- Production hardening against hostile modules, for contract v0.1 (§1.4).
