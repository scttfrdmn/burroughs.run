---
date: 2026-12-01
slug: go-services-on-wasi-0-3
description: "`v0.13.0` to `v0.17.0`: WASI 0.3 for a component, Go programs the fork builds for `GOOS=wasip3`, and `burroughs serve`"
categories: [Building Burroughs]
written: 2026-12-22
---

# 12. Go services on WASI 0.3

*Drafted 2026-12-22 from the `v0.13.0` to `v0.17.0` tags, their `CHANGELOG.md` blocks, the decision docs and the GitHub issues. Issue states are as read on that day and will move. Corrections welcome.*

Post 11 ended with a WASI preview-1 guest starting its own threads. The five releases after it, from 2026-11-11 to 2026-12-01, moved the Go guest onto WASI 0.3, inside a component, and ended with `burroughs serve` running a Go `net/http` service. Scott set the direction on #1140: *"I do want to get there eventually. We already have a fork of Go itself so we do not need to wait for the Go team."*

The core board did not move in any of the five: 63769 pass, 0 fail, 1368 gated. The `v0.15.0` block says why that proves little: *"The board's harness does not reach component code, so this release's subject is not on it."* From `v0.14.0` on, each release was judged instead by an outcome witness: a Go program built by the Phase 4 fork, whose output had to match stock Go's byte for byte.

<!-- more -->

## Five releases

| Release | Date | Tag headline | Witness |
|---|---|---|---|
| `v0.13.0` | 2026-11-11 | invalid input refused where it ran, and the darwin `-race` fatal fixed | — |
| `v0.14.0` | 2026-11-22 | WASI 0.3 for a single-threaded component, and Go programs built for it | C2 (#1242) |
| `v0.15.0` | 2026-11-24 | WASI 0.3 across more than one thread, behind `gate:cm-shared-memory`, default off | C3 (#1345) |
| `v0.16.0` | 2026-11-28 | WASI 0.3 complete enough for ordinary Go services | C4 (#1380) |
| `v0.17.0` | 2026-12-01 | Go services on Burroughs, usable | C5 (#1430) |

Dates are the `CHANGELOG.md` blocks'. The `v0.15.0` tag is dated 2026-11-23 in Pacific time.

## Refusing first

First, `v0.13.0` changed what a component may be. Issue #1162, found during a census the chair had ordered, opens: *"A component's core modules are never validated"*. Its specimen declares an `i32` result and pushes an `i64`:

``` { .text .fragment }
(component
  (core module $m
    (func (export "f") (result i32) i64.const 1))
  (core instance $i (instantiate $m))
  (func (export "f") (result u32) (canon lift (core func $i "f"))))
```

`wasm-tools validate` refuses it, and so does `burroughs.Instantiate` for the module alone. Through `LoadComponent` it loaded, and `Component.Call` returned `u32(1)` with no error. `gate:components` had been on by default since 2026-09-11, so the block calls this *"a correctness defect on a default-on path."* Every core module is now validated at load. `v0.13.0` also fixed a darwin `-race` fatal, in which the engine's reservations sat inside Go's race-mode heap band (ADR 0113). *"Shipped builds were never affected."*

`v0.14.0` did the same for the component's own options (#1314). Ten canonopt rules that wasm-tools and wasmtime refuse, among them `async` on a function type that is not async, `realloc` without `memory` and an option given twice, had loaded. Each is now refused.

## A Go server, and a promise about bytes

ADR 0114 records Scott's answers on the fork's target: *"GOOS=wasip3"*, *"v0.14.0 is WASI 0.3"*, *"single-threaded first"*. It is the fork's own port, and the ADR says it is **not** a claim about stock Go.

`v0.14.0` serves a component `wasi:cli`, the clocks, random, `wait-for` and `wait-until`, TCP sockets and name lookup, with the network denied unless granted. C2 is `p3http.go.txt`, an ordinary `net/http` server. Stock Go's reading was committed before any wasip3 build. The fork's build matched it on wasmtime 49.0.3 (10 of 10, offline) and under `burroughs run` (20 of 20, and 5 of 5 under `-race`).

Its last row found grave #1308. It echoes 96 KiB and reads it only after `/quit` and the server's exit. In about 20% of runs Burroughs delivered 69651 bytes of 98405. A socket write was reported complete once its bytes were in a 64 KiB send buffer, and `Close` discarded what the buffer held. wasmtime delivered it. Scott ruled on 2026-11-16 to flush the send buffer at `Close` (ADR 0127), and the repair bounds the flush with a 2 s write deadline. C2 was held until it landed. The row *"was kept as the reading has it, never relaxed."* The closing comment's lesson:

> *A completion a guest has received is a promise about the bytes, and a stop may break a promise only to a party that has gone.*

The block's Fixed section names eleven graves, two of them found by fork guests that trapped on one engine and not the other (#1296, #1301).

## A shared memory the pin forbids

In `v0.15.0` the Go guest went multi-threaded. A Go program at GOMAXPROCS above 1 has a shared heap, and the Canonical ABI lifts from and lowers into it. The plan's ruling 4 (#1332) read *"admit a shared canonical memory where the pin permits it."* Its row E1 found that the pin permits none: `CanonicalABI.md` requires a subtype of `(memory 0)`, which is unshared. An earlier issue, #1141, had concluded the pin set no rule, and ADR 0129 says why: it *"had read the first 100k characters of the Explainer and not `CanonicalABI.md`."*

Scott's revised ruling: *"admit it anyway, as a deliberate, named, Burroughs-only extension behind `gate:cm-shared-memory`, off by default, the way the spawn interface is Burroughs-only."* With the gate on, spawned agents run outside the run slot as threads of their spawner's task (ADR 0130), started through `burroughs:threads/spawn@0.1.0` (ADR 0131). Scott stamped three contract texts on #1334. No other engine or validator accepts such a component.

C3 is `p3multim.go.txt` at GOMAXPROCS 4. Its output and its server's answers matched stock Go's reading 10 of 10, and a rendezvous of four spinning goroutines closed 4 of 4 every run, *"a place only four agents executing at once can reach."* It hashes in 4 KiB writes for a recorded reason: a loop with no call holds off a stop-the-world (#1064, still open).

Grave #1360 came from the same work. The spawn door's witness sampled executing agents every 200 µs over a 50 ms hold, and macOS CI read 2 *"while the output proved 3."* It was #1062's shape again: *"a timing witness needs a place, not a bound."* On 2026-11-30 the same shape failed in post 11's `v0.12.0` threads witness, and #1448 says why then: *"A faster engine shrinks the window a sample can catch."* That witness now asserts at a rendezvous ([the threads witness](../../docs/threads-witness.md)).

## Filesystem, HTTP and `serve`

`v0.16.0` added the rest of what an ordinary service touches: `wasi:filesystem@0.3` beneath granted directories (ADRs 0133, 0134, 0138), `wasi:http@0.3` in both directions (ADRs 0135–0137), and UDP (ADR 0140). On Scott's rulings (#1374, #1375, #1376) came `--dir` and `--scratch` for components, `--allow-http`, `Component.Handler()` and [`burroughs serve`](../../docs/cli.md#burroughs-serve). Every grant denies by default.

C4's `p3svc` serves through `wasi:http` under `burroughs serve --dir`, reads its config from the preopened directory, and dials out. Its client's output matched stock Go's 9 of 9 in the tree. The block names a weakness: the wasm *"was built before the reading was taken, so C4 does not claim C2's and C3's reading-first order."*

Grave #1400 was a repeat. In `v0.14.0`, grave #1260 had given a `cabi_realloc` its own context, so a `wasm32-wasip3` guest's shadow stack pointer survived it. That entry ended *"Not covered"*: a caller whose context lives in a Thread record *"still lends that storage to the realloc."* Under an async lift that happened, and with a Rust guest *"every request p3serve's handler served trapped."* The lesson: *"A repair of a shared mechanism is witnessed in every arm that reaches it."*

## Usable

The `v0.17.0` plan (#1422) records Scott's choice of *"Go services, usable"* over closing v1's public surface, opening v2, or a compiler. Cost came first. Serve's pool decoded and validated every core module again for each instance, and R1 measured a `p3svc` pool instance at 754.2 ms on janus, about 88% of it decode and validation. ADR 0141: *"The thesis workload is the one this defeats."* ADR 0002 had chosen its internal form because *"a Go program compiled to wasm is megabytes that load once and run for hours."* A `Component` now loads once, and in its A/B a pool instance fell from 746.36 ms to 16.47 ms.

Each later cost cut had its forecast registered before its numbers, and *"the two builds that broke one went back and were repaired, not amended."* Against `v0.16.0`, with eight keep-alive clients, `serve` answers p3svc's `/` at 622 → 1034 requests a second (+66.3%) and p3hold's `/hello` at 549 → 916 (+66.8%), on janus. *"p99 is still about nine times p50, and its cause is unread."* The arm64 arm is owed (#1467, open).

Concurrency came on Scott's ruling on #1429, *"Embedder ceiling, default 1"*: `--max-instance-tasks N` lets one instance hold up to N requests. C5's `p3hold`, at 8, holds eight requests in one instance by its own count, streams, sends and reads trailers, and sees a departed client end its context. Its client output is stock Go's 10 of 10, except five named lines that are wasmtime's, each with a reason.

That work dug grave #1457. A body whose client has gone must be cut, but the cut was left to an `AfterFunc` goroutine, and a guest that ended quickly could finish first. The body read as whole, and the instance was reused. A ring recorder caught it in 1 local run of 115 under `-race`. The lesson: *"a rule enforced by a goroutine you do not wait for runs at that goroutine's pace, not at the pace of the work it governs."*

## What it did not do

- **The fork is not published.** Each committed guest carries a `PROVENANCE` file naming its fork commit (ADR 0114).
- **`gate:cm-shared-memory` stays off.** Whether it ever flips was left open on #1370, with the recommendation to keep it off. As read on 2026-12-22 it is still off (ADR 0191).
- **Windows is unsupported**, and the `v0.17.0` block lists 27 known limits, each with an issue open at the cut.
- **None of it moved the phase line.** It stood at v1, and in `CLAUDE.md`'s words it is *"Scott's to move."*
