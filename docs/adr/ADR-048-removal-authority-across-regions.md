# ADR-048: Removal authority across regions (Q-41(f) working default, item 1)

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K2-22, REQ-K3-06 (amended here), REQ-K3-01, REQ-K3-05, REQ-K2-20, REQ-E5-23; INV-180 and INV-182 (combined here), INV-4, INV-10, INV-12, INV-183
- **Spec:** Part III (architecture: invariants, consistency and freshness model, contracts map); Part XII (cross-cutting: reliability; security and compliance)

## Context

HLD v1 puts the removal service in the single write region (`14_B3` D14, HD-10). The fail-closed rule then says a replica whose acknowledged deny epoch is more than `D_max` (10 min) behind stops serving (`14_B3` D11(4); `27_E4` D10). If the home region is lost, every read region therefore fails closed after 10 minutes. That contradicts D14's own failover text, "a read region that loses the home region keeps serving" (CF-191; Y11 §9.3 X-1).

Two W3 notes fixed this flaw in different ways, and neither read the other:

- **`53_K2` D9.** Suppression records and the deny-epoch head live in a 5-voter consensus group: 2 voters in the home region, 2 in the read region (us-east4 after ADR-074) and 1 witness. An accept commits through the quorum, so its RPO across regions is 0. The leader publishes a heartbeat every 10 s, and a replica fails closed only when it is cut off from the quorum (REQ-K2-22; INV-180).
- **`54_K3` D1.** One fenced home writer issues decisions and lifts. When home has been unreachable for more than 2 min, any region may insert region-originated adds into a grow-only set (`epoch = (region, local_seq)`), and these are merged by union on recovery. `D_max` is measured against "the newest of the home epoch and regional adds" (REQ-K3-06; INV-182). There is no witness.

The registers carry both readings. CF-191 names K2 D9, OQ-369 is open on the quorum, and INV-180 ("the quorum is the only automatic cross-region authority transfer") sits beside INV-182 ("adds may originate in any region"). The two invariants cannot both be ratified as written (Y11 X-2).

K3's reading also has a gap: during a quiet home outage with no regional adds, nothing renews the freshness proof, so replicas still age past `D_max` (Y11 X-1, synthesis observation). K2 asked K3 where the witness may sit, since suppression records may concern personal data under erasure (OQ-372). K3 never considered a witness (Y11 X-3).

Q-41(f) has X2 record the working default for G2 to ratify. 58_X1 walks a, b and d already used Y11's composed reading (X1d WA-3), and nothing on those walks contradicted it (58_X1 §4, INV-180/181/182 rows).

CT-071 (CT-B3-07) is frozen for W2 except for additive enum values (Q-38 C6).

## Decision

**1. One cross-region quorum holds removal state.** This adopts `53_K2` D9.
- Suppression records, lift records and the deny-epoch head live in one 5-voter consensus group: 2 voters in the home region (separate AZs), 2 in the second region, us-east4 (separate AZs; ADR-074), and 1 witness in a third US location (point 6).
- Only a voter in a serving region may lead. The witness votes and stores the log, but it never leads.
- An add is acknowledged, which fixes `t_rm_accept` (CT-362), only after a quorum commit (3 of 5). Every acknowledged removal is therefore durable in at least two locations, and its RPO across regions is 0.
- The PurgeLog head (CT-163) is replicated with the deny set. Restores apply the PurgeLog, then the deny set, before any read path or emitter opens (REQ-E5-23, REQ-K2-20).

**2. K3's add/lift asymmetry is the quorum's semantics.** This adopts `54_K3` D1 and §7.1 inside the quorum.
- An add is a commutative, idempotent insert keyed by `(scope, basis, request_id)`. An intake adapter in any region may propose one to the leader (CT-361 → CT-362).
- A lift is issued only by the elected leader under its term. It names exact suppression ids and never a scope.
- A lift therefore cannot remove an add it has not seen, and the quorum term is the fencing epoch (INV-12; `53_K2` §6.5 lists the deny-epoch publisher in its fencing table).
- Lift producers run in the home region: the review queue, the sealed legal-records store (`54_K3` D11) and the observation commit that lifts a noindex. During a home outage lifts pause while adds continue. That keeps K3's intent that lifts come only from the reviewed, fenced path, without a separate home writer.

**3. The freshness proof is the quorum heartbeat.**
- The leader seals a deny epoch every 10 s when there is work, and at once for the expedited lane (`54_K3` N7). It also publishes a heartbeat `(term, epoch, issued_at)` every 10 s. Both ride the CT-155 broadcast table (E4's broadcast class, `27_E4` D10).
- An enforcement point's freshness is the newest heartbeat it has applied. A heartbeat certifies that every epoch up to and including its `epoch` is applied.
- **Amendment to `14_B3` D11(4).** "A replica whose acknowledged epoch is older than `D_max` behind the newest published epoch stops serving" becomes: "A replica whose newest applied heartbeat is older than `D_max` stops serving and drains." A home outage alone no longer trips fail-closed. Only a partition from the quorum does.
- **K3's measure is retired.** Under this rule, measuring `D_max` against "the newest of the home epoch and regional adds" is no longer used, which closes the quiet-period gap.

**4. Region-originated adds survive only as a buffer for when the quorum is unavailable.**
- When an intake cannot reach a quorum (K2-11: witness plus one region lost; or a region partitioned from the quorum), it writes region-originated adds to CT-155's region-originated stream (`origin = (region, local_seq)`, `54_K3` D1). Local enforcement points apply them at once, because an add can only make serving stricter.
- These adds never count as a freshness proof. The minority side still fails closed at `D_max`, because INV-4 outranks availability (`53_K2` D9 failure mode).
- On reconnection the leader merges them by union into ordinary CT-071 records. An add lost with its region is re-derived from the intake log (`54_K3` D1 failure mode). K2 runs the merge-diff drill after every outage.
- **CT-071's fields are unchanged.** A region-originated add is a CT-155 stream entry until the quorum commits it, so CT-071 gains no field and its epoch keeps its type.

**5. CT-071 changes only by additive enum values (Q-38 C6). This ratifies `54_K3` D2 and `17_C3` D11.**
- `basis` gains `court_order` and `usage_pref`.
- The sub-bases `erasure:objection` and `policy:<category>` are added, with categories from CT-369.
- A derived suppression (CT-164) carries its parent's basis.
- The CT-155 region-originated stream (54_K3 OQ 12) is ratified as point 4 states it.

**6. Witness placement and jurisdiction** (Y11 X-3; closes OQ-372).
- **What the witness holds.** The same log as every voter: hashed scope keys (H128, `14_B3` D11), bases, ids, epochs and timestamps. It never holds clear-text scopes, requester identity or anything from the legal-records store. Those stay sealed and region-local in the home region (`54_K3` D11).
- **Placement.** The witness sits outside both serving regions' failure domains.
- **Jurisdiction.** All three sites are in the US (ADR-074), so the quorum adds no cross-border transfer. The deny set already replicates home ↔ second region (`14_B3` D14).
- **Default.** The DR storage region (`53_K2` D9 PROPOSED): a US region outside both serving regions' failure domains. ADR-075 names it: **us-west1 (Oregon)**, outside both serving regions' failure domains, with transfer at $0.02/GiB within North America (Q-43(a)).
- **Encryption.** The log is envelope-encrypted under regional KMS roots (CT-367).
- **Egress.** Quorum peering between the three sites is registered in CT-365 as allow-list endpoints (INV-183).

**7. Combined invariant.** This replaces INV-180 and INV-182. Register action: INV-180 keeps the id, INV-182 becomes "merged into INV-180 (ADR-048)", and INV-181 is unchanged.

> **INV-180 (combined). One home, fenced; removal is the one cross-region quorum.**
> - Write authority moves between regions only by an operator-initiated, fenced promotion (`53_K2` D10).
> - The removal quorum's leader election is the only automatic cross-region authority transfer.
> - Within the quorum, suppression adds are commutative, idempotent inserts that any region's intake may propose. Lifts are issued only by the leader under its term and name exact ids.
> - The freshness proof for `D_max` is the newest applied quorum heartbeat.
> - While the quorum is unreachable, region-originated adds are the only permitted removal write. They are enforced locally at once, never serve as a freshness proof, and merge by union.

**8. Amendments to frozen text.** Each is recorded here for Y13 (HLD v2).
- **`14_B3` D14, first bullet.** The removal service's *state* is no longer owned by the write region. The quorum spans home, the second region and the witness, while intake review, the review queue and the legal-records store stay in the home region.
- **`14_B3` D14, failover bullet.** "the deny-epoch freshness rule still applies, so it may fail closed" becomes "the deny-epoch freshness rule is met by the quorum heartbeat; it fails closed only if partitioned from the quorum".
- **`14_B3` D11(4).** As in point 3.
- **REQ-K3-06** reads: "Suppression adds may be proposed from any region and are committed by the cross-region removal quorum; region-originated adds are written only while the quorum is unreachable; lifts are issued only by the quorum leader and name the record ids they lift."
- **HD-10** gains a single stated exception: removal state is replicated by quorum, not by single-region ownership.

## Consequences

**Good:**
- A home-region loss no longer becomes a global outage after 10 minutes. The second region keeps serving with a valid freshness proof (K2-1 drill: no second-region replica crosses `D_max`).
- Every acknowledged removal is durable in two locations.
- Lifts keep a single writer.
- INV-4 is not weakened in any partition: the minority side fails closed.
- CT-071 stays frozen apart from enum values.

**Bad:**
- **Latency.** Each accept costs one inter-region round trip (tens to about a hundred milliseconds, E5) against RM1's 15-minute budget. At ≈ 0.39 URL/s (`54_K3` N1, hypothetical), this is negligible.
- **Witness cost.** The witness is a new voter site to operate.
- **Double failure.** If the witness and one region are lost together, no new removals commit and the survivor fails closed after `D_max` (K2-11). This is a deliberate choice of INV-4 over availability, and it needs two independent site failures.
- **Lift delay.** Lifts wait for the home region, so a counter-notice granted during a home outage takes effect only after recovery or promotion.

**Follow-on work:**
- K2's drill catalogue keeps K2-1 and K2-11. K3-FD-1/2 apply to the quorum-unavailable path.
- E4 adds the heartbeat and the region-originated stream to CT-155.
- ADR-049, ADR-050 and ADR-052 cite the enum set in point 5 (X2 plan §4 item 5).

## Alternatives considered

- **(a) Home-only removal, as B3 D14 is written.** Rejected: a home outage becomes a global outage after `D_max` (CF-191).
- **(b) K2's quorum with home-writer semantics left unspecified.** Rejected: lift ordering is then undefined, and K3's add/lift asymmetry is the cheapest way to make concurrent proposals safe.
- **(c) K3's regional adds with no quorum.** Rejected for three reasons:
  - the freshness proof lapses in a quiet outage;
  - an accepted add has RPO > 0 across regions (it is re-derivable, but not durable);
  - there is no answer to a home loss lasting longer than `D_max` with no adds.
- **(d) Multi-writer lifts with an OR-set CRDT.** Rejected (`54_K3` D1 (c)): a lift racing a fresh erasure could resurrect content.
- **(e) Relax `D_max` while home is down.** Rejected (`53_K2` D9 (d)): it silently weakens INV-4 when nobody is watching.
- **(f) A witness outside the US.** Rejected: it adds a cross-border transfer of erasure-linked records for no extra failure independence that a US DR region cannot give.

## Revisit trigger

Reopen this decision if any of the following happens:
- G2 overrules the Q-41(f) working default for removal across regions.
- A third serving region is added, which changes the voter layout.
- A K2-1 or K2-11 drill fails its hypothesis.
- The measured accept latency or removal volume exceeds 10× `54_K3` N1 (≈ 4 URL/s sustained).
- Counsel rules that hashed erasure scope keys may not be stored at the chosen witness location.
- Q-38 C6's freeze on CT-071 is lifted, so that the region-originated stream could move into CT-071 itself.
