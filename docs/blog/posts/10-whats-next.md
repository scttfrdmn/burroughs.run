---
date: 2026-10-26
slug: whats-next
description: "The ladder at `v0.24.0`, the contract clauses no one had built in October and their state since, and the distance to v1.0.0"
categories: [Building Burroughs]
written: 2026-12-22
---

# 10. What's next

*Drafted 2026-10-26 from the repository's records, and revised 2026-10-29 after `v0.12.0` shipped: its section is cut down to a pointer to post 11, and the sentences `v0.12.0` overtook are changed. Revised again 2026-12-22, after `v0.24.0`: the ladder is redrawn at that tag, each clause in the table gains its state there, and the sentences the twelve releases since `v0.12.0` overtook are changed. Issue states are as read on the day each says and will move. Corrections welcome.*

## v0.12.0, shipped

When this post was drafted, the next milestone was `v0.12.0 guest-started threads`, built around #1122 and Scott's goal that *"Go->Wasm->Burroughs runs a Go program in all its glory on an engine that can."* It shipped on 2026-10-28, and post 11 covers what it delivered and what it did not.

<!-- more -->

Of the six open issues the milestone held as read on 2026-10-27 (UTC), #1122, #1128 and #1129 closed with the release. The other three, #1132, #1133 and #406, moved to the `v0.13.0 (proposed)` milestone and have since closed: #1132 on 2026-10-29, and #1133 and #406 on 2026-11-01.

## The rest of the ladder

```mermaid
flowchart LR
  v0["v0 interpreter<br/>✔ closed at v0.4.0"]:::done --> v1["v1 threads + safepoints<br/>✔ closed at v0.18.0"]:::done
  v1 --> v2["v2 stack switching<br/>✔ closed at v0.20.0"]:::done
  v2 --> v3["v3 component model + WASI 0.3<br/>✔ closed at v0.23.0"]:::done
  v3 --> v4["v4 the Go port's host contract<br/>current phase, conditions read as met"]:::now
  v4 --> v5["v5 compiler tier<br/>drawn, not started"]
  classDef done fill:#dfd,stroke:#393
  classDef now fill:#ffd,stroke:#996
  classDef ahead fill:#def,stroke:#369
```

When this post was drafted, the ladder didn't read strictly left to right. The component model and WASI 0.3 async, nominally v3, had landed in September and early October, behind gates that were then flipped, while v1 was still open. The component work numbers its own phases (Phase 2 components, Phase 3 async, Phase 4 the Go fork), and the `v0.6.0` notes state how they relate to the ladder: *"phases 2–3 are the product, the fork is the thesis."* v2 hadn't started. The roadmap reading of 2026-10-18 (#1046) recorded that `binary.Features` *"has no stack-switching field"* and that the v2 milestone held one issue, the §10.5 continuation-walk interface (#14).

Since then the phase line has caught up, one rung at a time, each move on Scott's word:

- **v1 closed with `v0.18.0`** on 2026-12-04, which let a host join, stop and close the threads a `wasip1` guest starts. The line moved to v2 that day (ADR 0161).
- **v2's engine half came in `v0.19.0`,** behind `gate:stack-switching`, which is off by default, and a `wasip1` guest reached it in `v0.20.0`. The line moved to v3 on 2026-12-11 (ADR 0168).
- **v3's work, built ahead of the line by decision doc, became the current rung's.** Its closing conditions were read as met at `v0.22.0`, and again at `v0.23.0`, after Scott held the line for one more release.
- **v3 was the last rung drawn,** so Scott's ruling on #1777 drew v4, the Go port's host contract, and moved the line to it on 2026-12-19 (ADR 0190). Its consumer is the fork, *"the thesis"* in `v0.6.0`'s words. v4's six closing conditions are read as met against main on #1804.
- **v5, a compiler tier behind a gate with the interpreter as its oracle,** is drawn and not started (ADR 0194). Moving the phase line to it is Scott's.

The [roadmap](../../docs/roadmap.md) keeps the ladder current. Post 11 covers `v0.12.0`. Posts 12 to 16 cover what came after: Go services on WASI 0.3, ahead of v3's line (12), v1's close (13), v2's goroutines on continuations (14), v3's two suites read and mapped (15), and v4's census (16).

## Contract clauses that were not built

The same roadmap reading listed contract promises nobody had built, and recorded #1047, #1048 and #1049 as parked. The last column gives each one's state at `v0.24.0`, and what v4's census (post 16) found a `GOOS=wasip3` port needs:

| Clause | Promise | State on 2026-10-27 (UTC) | At `v0.24.0` |
|---|---|---|---|
| §3 SP-3 | A deadline/timer wake facility, its channel disjoint from guest sync state (the clause the bell wrote) | no implementation (#1047, milestone `unscheduled`) | discharged in `v0.18.0` by the existing timer waits (ADR 0154). Census: a requirement |
| §6 R-1 | A batch readiness API, `poll_ready`, the netpoller analog | no occurrence in the tree (#1048) | amended in `v0.15.0`, so that `waitable-set.wait` and `.poll` discharge it. Census: a requirement |
| §8 M-2 | A decommit hook, so a guest's RSS isn't a ratchet | no implementation (#1049, milestone `unscheduled`) | still none (#1049 open). Since 2026-12-21 its MUST reads as SHOULD (#1809). Census: an extension |
| §7 S-1–S-4 | Growable continuations, a native switch, a walkable stack set | not started (v2; #14) | built in `v0.19.0`, behind `gate:stack-switching`. Census: an extension, since the component path refuses it (#1592) |
| §2 T-5.2 | A *host-side* join an embedder can call | exists only on the internal `interp.Instance` (#657) | public since `v0.18.0` for the threads a `wasip1` guest starts (ADRs 0150 and 0152). Census: an extension |
| §5 H-3 | A guest-visible cancel for blocked host calls | open (#13); Scott's recorded lean is *"v1 minimal — shutdown-interruptibility is the MUST"* | resolved in `v0.18.0` (ADR 0160): the MUST is engine shutdown, and the MAY is the Component Model's `subtask.cancel`. Census: an extension |

So five of the six were built or resolved, and the census found that a Go port needs two of them from its host on both of its profiles: SP-3 and R-1. The other four are Burroughs extensions for a `wasip3` port, each recorded with its reason.

Exception handling and GC are still **default-off** at `v0.24.0`. They were two of the six core proposals off when this post was drafted, and the other four were flipped on in `v0.12.0` (post 11). Stack switching, added in `v0.19.0`, is a third default-off core gate. The core board at `v0.24.0` reads what it read at `v0.12.0`: 63769 pass, 1368 gated. The contract's M-4 says GC is implemented *"for conformance … and deliberately unoptimized. Go brings its own collector."*

## The distance to v1.0.0

When this post was drafted, `v1.0.0` was reserved for the v1 milestone landing, and ADR 0004's amendment (approved by Scott on #795) set four conditions on that landing. The milestone has landed, and `v1.0.0` was not cut. A second amendment, of 2026-12-03 (#1139), made closing v1 a `0.x` release, `v0.18.0`, and reserved `v1.0.0` for Scott's separate word, following his standing rule to *"stay on the sub-1.0 track."* The four conditions are still necessary, but no longer sufficient: *"meeting them makes `v1.0.0` eligible, and Scott's word makes it happen."* ADRs 0190 and 0194 each repeat that `v1.0.0` is untouched.

The v1 milestone's four open issues as read on 2026-10-27 (UTC), #13, #514, #515 and #542, are all shut. The conditions:

1. **Every registered §4 litmus case landed or deferred with a live expiry.** Met at `v0.11.0` with 19 of 19. The battery read 21 of 21 when H-3 was resolved (#13).
2. **The battery run on both a TSO and a weakly-ordered platform.** CI gates on linux x86-64, linux arm64 and darwin arm64.
3. **The memory-model reach stated at its measured strength** wherever the version's coverage is claimed. The `v0.10.0`/`v0.11.0` claim texts are written that way, and `v0.12.0` opened the first public threads path (post 11).
4. **The contract stable** (§1 non-goal 4). It is still v0.1 at `v0.24.0`, with amendments that each name what forced them. Its newest change, on Scott's stamp of 2026-12-21, resolved §10.6 and amended M-2.

A recon filed on 2026-10-26, #1126, examined *"a hardware weak-memory reading for the §4 battery,"* and was explicit that it would not restore what #795 gave up: *"Nothing here reopens #795."* The reading landed in `v0.12.0` as `scripts/hwlitmus.sh`, and of the three machines it ran on, only Apple arm64 discriminates (post 11).

## Open questions

Three things were unresolved when this post was drafted. As read on 2026-12-22:

- **Whether to report wasmtime's bug upstream** (#1045) was Scott's call. It closed on 2026-12-03 as overtaken: an upstream report of the same failure exists, and a maintainer answered there that it was fixed.
- **Windows** is still measured and unsupported at `v0.24.0`, with each recurring failure mapped to an open issue. Since `v0.18.0`, §8 M-1 holds there too (ADR 0153).
- **A Go runtime fatal on CI's arm64 runner** (#1089) is still open, carried as a known limit. It has since been seen a second time in CI, and reproduced under stress on that runner at about 1 in 1,300 runs.

Newer ones are recorded the same way. §10.1, value representation and dispatch, is the last open item in the contract's §10, and ADR 0194 leaves it to v5's first decision doc. The threaded port the census reads needs `gate:cm-shared-memory` opted in, and ADR 0129 says that gate *"may never be flipped"*. Anything proposed to Go upstream is Scott's.

## A closing note on method

This series could be written only because the project's records are good enough to write history from. Nearly every sentence here traces to a commit message, an ADR's `Status:` line, a release block's "known limits," or an issue's closing comment. The same records explain the project's habit of correcting itself in public: the `v0.4.0` note that said *"it is not v1"* and was superseded, ADR 0002's falsified "free," the `v0.10.0` threads claim that `v0.11.0` corrected the next day, and the four statements in `v0.24.0`'s block that are corrected on main while the tag's copy stays as written (post 16).

The B5000 favored ALGOL by building the machine around it. Burroughs is trying to favour Go by building the *promises* around it first, and then checking, more carefully than most projects do, whether each promise is actually kept.
