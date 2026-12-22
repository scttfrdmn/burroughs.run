---
date: 2026-12-22
slug: the-census
description: "`v0.24.0`: v4's census classes each clause of contract §§2–8 for two `GOOS=wasip3` ports, §10.6 is resolved, and v5 is drawn"
categories: [Building Burroughs]
written: 2026-12-22
---

# 16. The census

*Drafted 2026-12-22 from the `v0.24.0` tag: its `CHANGELOG.md` block (and main's corrected copy of it), the contract, ADRs 0190–0194 and the census registry at that tag, and the tracker. Issue states are as read on that day and will move. Corrections welcome.*

One question had been open in the contract since its first day. §10.6 asks *"which of §§2–8 become the reference host requirements in an eventual Go port proposal, and which stay Burroughs extensions."* It was recorded open on 2026-07-30, and its issue, #15, was filed the same day, minutes after the contract was committed. `v0.24.0`, tagged on 2026-12-22 (UTC), which was 2026-12-21 in Pacific time, answers it by asking, of each clause, whether a Go port needs it from its host.

<!-- more -->

## Three conditions

After `v0.23.0`, v3 was the last rung on the ladder, so moving the phase line meant drawing a new rung first. #1777 offered four options: a compiler tier, the Go port's host contract, hardening, or no new rung. Scott answered *"recommendation accepted"* on 2026-12-19, and ADR 0190 records that the project is in v4, the Go port's host contract.

v4's end point is *"running programs, not a classification."* A clause is a requirement when a Go program built by the Phase 4 fork exercises it on a public path, with stock Go's output as the oracle. Otherwise it is a Burroughs extension, recorded with its reason. Before the ADR merged, two more conditions were added on Scott's word (*"add your two recommended amendments"*, 2026-12-20):

- **The witness must show the clause was reached.** Stock Go's `wasip1` port is single-threaded, so matching its output shows the answers are right, not that a thread ran. *"A program that serialised every agent would match."*
- **Every other mechanism a Go port could use instead must be ruled out.** The fork connects Go's runtime to mechanisms it chose itself. Without this condition, *"the classification would flatter Burroughs, because every clause it offers would read as required."*

## The plan and the registry

Scott approved the v0.24.0 plan, #1804, in plan mode on 2026-12-20, with two answers: *"wasip3, two profiles"* and *"A table under §10.6"*. Each clause is classed for the **single** port, the stock-shaped `GOOS=wasip3` port an upstream proposal (golang/go #77141) would start from, and for the **threaded** port, the fork's `burroughsspawnp3` build, run with `gate:cm-shared-memory` opted in.

§§2–8 hold 34 clauses. T-5's five sub-clauses are read separately, which gives 39 rows per profile. ADR 0191 (K0) puts the rows in a registry, `internal/testenv/testdata/host-clause-census.tsv`, with a control, `TestEveryHostClauseIsCensused`, that reads the clause IDs from the contract itself. A requirement row must name a witness test that exists, whose doc comment cites the clause and carries a `NEUTER` line. The ADR also says what the control cannot check: *"whether a place-read really shows its clause was reached, and whether an enumeration of alternatives is complete. Both are judgments."*

All 78 rows started `open`. K1 read each section against main and the committed fork guests, one comment per section on #1807, and closed with 49 rows `extension` and 29 `open`, each waiting on a witness.

## Witnesses in a day

The witness rows were W2 to W6 and W8, and all six PRs merged on 2026-12-21 (UTC). There was no W7. §7 is stack switching, the whole of v2's rung, and it has no requirement row for either port: the component path refuses stack switching by name (#1592), and Go's goroutine stacks grow in linear memory through Go's own `morestack`, *"GOOS=js's and stock `wasip1`'s shape, and it runs on every engine."*

The witnesses extended and corrected K1's reading:

- **W2's new guest, p3trap, showed that a spawned M can end by trapping,** where K1 had said none ends before shutdown. T-5.3 became a requirement.
- **W3 found a third alternative for SP-3's timer wake,** a futex timeout, and ruled it out.
- **W5 found 0 blocking sync lowers in every run.** K1 had expected threaded runs to end with Ms parked *"in a sync-lowered wait-for"*. That *"was not borne out: no run made one,"* so the threaded H-3 became an extension, the fork's choice.

At the tag, the registry reads:

| Port | Requirements | Extensions | Open |
|---|---|---|---|
| single | 9 | 30 | 0 |
| threaded | 19 | 20 | 0 |

Both ports require M-1, SP-3, B-MM-1, B-MM-3, H-2, R-1, R-2, R-3 and R-5. The threaded port also requires T-1, T-2, T-3, T-4, T-5.3, T-5.4, T-6, H-1, H-4 and R-4. For T-1, the requirement is the mechanism, an agent per M on its own OS thread. Its door, `burroughs:threads/spawn`, is recorded as an extension.

## A witness that counted the actor

M-1 says `memory.grow` must stay cheap: address space reserved up front, and no full-copy growth path. Its threaded witness ran p3multim and asserted that a spawned agent had grown the memory in place. On #1834's head, CI's Ubuntu runner read `InPlace:12 InPlaceOnASpawnedAgent:0`, and the test went red (grave #1835). The guest had run correctly, and its rendezvous held 4 of 4.

But the threaded row isn't about which agent grows the memory. The event it reads is a grow made while a sibling agent could still hold the old image, which is when ADR 0073 refuses to relocate. On a loaded 4-CPU runner, the host agent had made all 12 grows. M-1 held, and the witness still went red. The repair (#1836) counts the event instead: an in-place grow made while ADR 0073's predicate holds, whichever agent makes it. Over 10 local runs it counted 8 to 11 such grows out of 12 to 15, and under its neuter the threaded arm fails. The closing comment's lesson:

> A reached-assertion has to name the event the clause is about, not the actor that usually makes it.

That is ADR 0190's second condition, applied to the witness built to meet it.

## §10.6, resolved

K1 read §8 first, so that M-2 could be settled. It was a MUST the engine did not meet: a decommit hook, so that a guest's RSS is not a ratchet. The reading found that no Go program on wasm would call one. Stock Go's `sysUnusedOS` is empty on wasm, and so is the fork's, and the only standards-track door, memory control's `memory.discard`, is at Phase 1. Four options went to Scott, with a recommendation to amend (#1809).

On 2026-12-21 Scott gave one answer, *"proceed as recommended"*, to a question covering three things: *"Do you approve the §10.6 table as worded, M-2 changed from MUST to SHOULD in the same PR, and a compiler tier behind a gate as the rung after v4?"* The actor it was given to recorded it, so it has no independent provenance.

D1 (#1830) put the table under §10, and the control now holds it equal to the registry and refuses `open`. Item 6 reads resolved, and #15 is shut. M-2 gains an appended marker: its MUST reads as SHOULD until memory control reaches Phase 3 or a Go port's runtime calls a decommit.

D1's squash commit on main still reads *"held for Scott's sign-off"*, the PR's title from before the stamp, not re-read at merge. A comment on #1830 corrects it: *"Main isn't rewritten, so this comment is the record."*

Beside the census, the plan built the component-model lane's three largest declines (ADRs 0192 and 0193), and the lane's declined rows fall from 71 to 37.

## The fact pass

The site's fact pass for `v0.24.0` (#1841) used an independent reader. It found four statements in the release block that their own sources contradict (#1839):

1. **#1783 was "found on main after the v0.23.0 tag."** It was filed at 09:06:58Z on 2026-12-19, before the tag at 11:23:34Z, and v0.23.0's Known limits named it.
2. **"(W2 to W8)"** names a W7 that does not exist.
3. **B1's "21 more rows pass"** doesn't match the triage maps: 19 of the 24 rows pass stably, 2 are flaky, and 3 moved to another decline.
4. **#1791 was listed as a live defect.** It is a property with no witness yet.

#1840 corrected main's copy under a marker that quotes the tag's wording, and left the tag's copy unchanged: *"The sentences were wrong when written, not overtaken, so they are corrected rather than left as written."* It says the #1783 sentence, the actor's own summary, was *"written from a recollection rather than from #1783's creation time."*

## v5, drawn

ADR 0194, the third part of Scott's answer, makes v5 a compiler tier behind a gate, with the interpreter kept as its oracle. The tier is done when every suite and lane is green on it with no answer differing between the tiers, every census requirement witness passes on it, and the reference set's programs run faster on it, by a threshold pre-registered in the tier's first decision doc. *"No figure is named here."* None of it is built, and §10.1, the tier's form, stays open until that doc.

The phase line stays at v4. Its six closing conditions are read as met against main on #1804, and moving the line is Scott's call. `v1.0.0` is untouched.

## What it did not do

- **No gate flips.** The core board reads what it read at `v0.23.0`: 63769 pass, 1368 gated.
- **The threaded port's requirements are read only with `gate:cm-shared-memory` on,** which ADR 0129 says may never flip. They say what a threaded port needs of a host, *"not that Burroughs offers it by default."*
- **No `wasip3` Go program reaches SP-1.** A goroutine spinning with no call hangs a collection on every wasm Go port (#1814).
- **The census is Burroughs's reading.** Anything proposed to Go upstream is Scott's.

The release's rows are on the [roadmap](../../docs/roadmap.md#done-in-v0240-v4s-census), and its other known limits on [limits and status](../../docs/limits-and-status.md).
