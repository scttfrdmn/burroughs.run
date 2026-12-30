---
title: Blog
description: "Building Burroughs: how a pure-Go WebAssembly runtime and its process were built."
wip: true
hide:
  - feedback
---

# Building Burroughs: a development story

*This series was drafted on 2026-10-26, extended to `v0.12.0` on 2026-10-29 and to `v0.24.0` on 2026-12-22, given post 17, from main after `v0.24.0`, on 2026-12-24, extended to `v0.25.0` on 2026-12-28, and extended to `v0.26.0` on 2026-12-30, from the repository's own records: the git history, `CHANGELOG.md`, the decision docs, the law corpus, and the GitHub issues. Figures are quoted from those sources. Where a source was not checked, the text says so or leaves the claim out.*

> The B5000 favored ALGOL. Burroughs favors Go.

**Burroughs** ([burroughs.run](https://burroughs.run)) is a WebAssembly runtime written in pure Go, with no cgo and no dependencies outside the standard library. Its design is built around one guest language, Go. It runs any spec-conforming module correctly, and where a design tradeoff exists, Go wins. The name comes from the Burroughs Large Systems (the B5000, 1961), which were stack machines designed so that one high-level language would run best on them. Wasm is a stack machine too.

These posts cover how it was built, from an empty repository on 2026-07-30 to `v0.26.0` on 2026-12-30: the engine, and also the unusual process wrapped around it. Three actors appear throughout:

- **Scott** (Scott Friedman), the owner, who makes the decisions.
- **chat-Claude**, who wrote the host contract and reviews the architecture, reached through Scott. When it issues rulings it is often called "the chair".
- **CC** (Claude Code), the implementation agent, which writes the code and the reports.

## The posts

Every post in the series, in order. The table is generated from the posts at build time, so it lists each one. It is also its own page, [All posts](all-posts.md), in the sidebar beside every post. The *Date* is the date of the events a post describes. Each post's own banner gives the day it was written.

<!-- posts-index -->

## The timeline at a glance

Dates are the dated blocks in `CHANGELOG.md`. Six git tags carry a date one day earlier than their block, in Pacific time: `v0.7.0` (tagged 2026-10-08), `v0.8.0` (tagged 2026-10-17), `v0.12.0` (tagged 2026-10-27), `v0.15.0` (tagged 2026-11-23), `v0.24.0` (tagged 2026-12-21) and `v0.25.0` (tagged 2026-12-27).

| Release | Date | Headline |
|---|---|---|
| `v0.0.1` | 2026-07-30 | Genesis: the contract, a section-level decoder, the dispatch measurements |
| `v0.3.0` | 2026-08-11 | `gate:simd` flips on, the first change to default behaviour |
| `v0.4.0` | 2026-08-28 | The MVP core suite is green and v0's twelve closure conditions are discharged |
| `v0.5.0` | 2026-09-07 | The v1 thread mechanisms land behind an off gate |
| `v0.6.0` | 2026-09-18 | The component model and the async ABI are on by default; WASI 0.3 guests run |
| `v0.7.0` | 2026-10-09 | Component values cross the public API in both directions |
| `v0.8.0` | 2026-10-18 | `gate:cm-threads` (component-model threads, phase 1) is on |
| `v0.9.0` | 2026-10-21 | A trap locks a component instance; `Stop` reaches threads inside long instructions |
| `v0.10.0` | 2026-10-25 | `gate:threads` flips on: core Wasm threads are admitted by default |
| `v0.11.0` | 2026-10-26 | The litmus battery reaches 19 of 19, and the v0.10.0 threads claim is corrected |
| `v0.12.0` | 2026-10-28 | A WASI preview-1 guest starts its own threads through the public paths; four Wasm 3.0 proposals are on by default |
| `v0.13.0` | 2026-11-11 | Input the spec rejects is refused where it used to run, and refusals are named correctly |
| `v0.14.0` | 2026-11-22 | WASI 0.3 for a single-threaded component, and Go programs built for `GOOS=wasip3` |
| `v0.15.0` | 2026-11-24 | WASI 0.3 across more than one thread, behind `gate:cm-shared-memory`, which is off by default |
| `v0.16.0` | 2026-11-28 | WASI 0.3 complete enough for ordinary Go services |
| `v0.17.0` | 2026-12-01 | Go services on Burroughs, usable: `burroughs serve` makes every instance from one loaded form |
| `v0.18.0` | 2026-12-04 | v1's public surface, closed; the phase line moves to v2 |
| `v0.19.0` | 2026-12-09 | Stack switching runs behind an internal gate, and Wasm calls stop recursing on the Go stack |
| `v0.20.0` | 2026-12-11 | A Go program the fork builds parks its goroutines through `switch`; the phase line moves to v3 |
| `v0.21.0` | 2026-12-14 | Both upstream suites for the component model are read on lanes, and every non-pass is mapped |
| `v0.22.0` | 2026-12-16 | The component-model lane's wrong answers are repaired, and a component is validated at load |
| `v0.23.0` | 2026-12-19 | Six async divergences repaired and the five largest declines built; the phase line moves to v4 |
| `v0.24.0` | 2026-12-22 | v4's census: each clause of contract §§2–8 classed for two `GOOS=wasip3` ports, and §10.6 resolved |
| `v0.25.0` | 2026-12-28 | v5 opens: the method, the baselines, the compiler tier's form and its first slice behind an off build tag, and §10.1 resolved |
| `v0.26.0` | 2026-12-30 | The compiler tier runs Go programs on arm64 Linux and macOS and on amd64 Linux, still behind an off build tag, and Y is read for the first time |

There is no `v0.1.0` or `v0.2.0`. Post 2 explains why.

## Some numbers, as of 2026-12-30

These are counted from the `v0.26.0` tag and from the tracker on the day of writing, not taken from a status file (the project keeps none). The figures as of 2026-10-29, at `v0.12.0`, are in parentheses.

- 905 commits (595) reachable from the `v0.26.0` tag (`git rev-list --count v0.26.0`), most of them squash-merged PRs.
- 206 decision records in `docs/decisions/` at `v0.26.0` (110).
- 11 law families in `docs/laws/` at `v0.26.0`, about 5,800 lines (11, about 5,600).
- 218 issues labelled `type:grave`, plus 4 PRs carrying the same label (168, plus 4).
- A `CHANGELOG.md` of about 29,100 lines at `v0.26.0` (about 19,700).
- The core spec board at `v0.26.0`: **63769 pass, 0 fail, 0 unsupported, 1368 gated, 0 unimplemented** over 256 files, the same as at `v0.12.0`. What has moved since is read on the lanes beside it and in the programs that run, posts 12 to 19.

`v0.25.0` carries the first throughput figures for threads, measured on janus on 2026-12-24 (post 17). Three of the Benchmarks Game's benchmarks run 6.77× faster at GOMAXPROCS 8 than at 1 by geomean, and go-notebook's ensemble notebook 6.87× faster (ADRs 0199 and 0201). On one thread, the first cross-engine baseline has the interpreter 74.9× slower than wazero's compiler on ADR 0196's Set P, by geomean (#1850). Under the `burroughs_compiler` build tag, which is off, `v0.26.0`'s compiler tier compiles 865 of the core board's modules on arm64 and on amd64, with no answer differing from the interpreter's. Y's first reading puts the tier at 1.340× wazero's compiler's time on Set P by geomean, against a pre-registered 1.10, and 56× faster than the interpreter. That reading is reported, not judged (post 19).
