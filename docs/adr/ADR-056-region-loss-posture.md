# ADR-056: Region-loss posture and availability target (Q-41(f) working default, item 2): second-region spillover at 99.9% for C0, with K4's replica lever tied to it

- **Status:** Accepted (G2 passed with amendments, Q-43(e), 2026-11-30)
- **Amended by:** ADR-074 (Q-43(c), EU de-scope)
- **Amended by:** ADR-075 (Q-43(a), GCP re-base: price book v2)
- **Date:** 2026-11-30
- **Ticket:** X2
- **Requirement ids:** REQ-K2-05, REQ-K2-15, REQ-K2-23, REQ-K2-24, REQ-K2-25, REQ-K4-20; INV-10, INV-12
- **Spec:** Part XII (reliability: regional failover and SLOs); Part III (regions and replicas, HD-10); Part XII (cost lever table)

## Context

**Reconciles:** Q-41(f) item 2, CF-193, OQ-368, Y11-X7. Cluster `frame-capacity-cost`. This ADR records a working default, and G2 ratifies it (Q-41(f), Q-26).

The home region (us-central1, Q-43(a)) is both the write region and ≈ 85% of serving (`region_share_primary`). A home-region event therefore costs most serving capacity, not just writes (CF-193, `53_K2` CF-K2-3).

- **K2's posture (`53_K2` D10).** On home loss the system enters FROZEN mode. The second region (us-east4; ADR-074) serves home traffic as degraded spillover under J1's shedding ladder, with a floor for its own affinity traffic. K2 wrote this for an EU second region whose pinned tenants were refused rather than failed over; no team is pinned now. Promotion of a new home is operator-initiated, automated and fenced (`T_promote` 4 h; write-plane RTO ≤ 24 h).
- **Spillover capacity.** The second region's spare read capacity is ≈ 48% of home mean load, but only ≈ 9% of home peak (`53_K2` N14, a GPU-bound estimate in which index-replica CPU is not verified). N14 compares peak with peak and mean with mean, with no time-zone offset, so it carries over unchanged to a US second region of the same size.
- **The availability target.** K2 PROPOSES 99.9% (30 days) for interactive surfaces and 99.5% for deep tiers and Answer. 99.99% needs a full standby (N15). N15 priced a new US standby read region at ≈ $1.0M/month (on price book v2, ADR-075: sizing us-east4 to the home read side is ≈ +$2.36M list / +$1.28M committed per month, `scenario_secondary_home_peak_*`; one more read region at second-region sizing is ≈ $1.59M / $0.85M; v1 figures follow) (+12% on B2's AWS list basis, ≈ 9% of K4's total list COGS, ≈ $0.48M for the index part at the committed multiplier; `Y11` §6.6). With the second region already in the US, the upgrade path is to size us-east4 to carry home peak instead (ADR-074); X6 re-prices it on GCP. OQ-368 asks the operator to choose, and the working default is spillover at 99.9%.
- **The lever that undercuts it (Y11-X7).** `55_K4` DD7 lists lever #7: `min_replicas_secondary` 2 → 1 saves −$0.57M/month, traded against "EU availability", now second-region availability (owners G5, K2). Second-region read capacity *is* the spillover, and Y8 X-6 notes that h_min = 2 there makes every second-region replica load-bearing. K4 records the trade-off but not this dependency.

## Decision

1. **C0 posture.** Adopt `53_K2` D10 as the region-loss posture:
   - FROZEN mode with an `INDEX_FROZEN` notice;
   - second-region spillover for all home traffic under J1's ladder, with a floor for the second region's own affinity traffic (no team is pinned; ADR-074);
   - on second-region loss, its affinity traffic fails over to the home region at request level (headroom: OQ-374);
   - operator-initiated, fenced promotion (INV-12), `T_promote` 4 h, write-plane RTO ≤ 24 h.
2. **Availability targets (PROPOSED, CT-352).** These are internal SLOs, and the spec publishes no SLA: 99.9% over 30 days for Search `lite`/`auto`, cached Contents, Find Similar, job APIs and webhook delivery; 99.5% for deep tiers and Answer. CF-193 is accepted as a bounded risk. A US region event degrades service, and the posture bounds the loss rather than removing it.
3. **No full standby at C0.** Sizing the second region (us-east4) to carry home peak stays the documented upgrade path for 99.99% (ADR-074). ADR-054 carries it as a scenario column, and the price book prices it at list and committed rates (re-priced on GCP by ADR-075 as `scenario_secondary_home_peak_list` ≈ $2.36M and `_committed` ≈ $1.28M per month; the AWS-basis column described a new US standby region).
4. **Lever #7 is tied to this ADR.** While this posture stands, `min_replicas_secondary` stays at 2 and lever #7 is listed as **blocked by ADR-056** in the K4 lever table (REQ-K4-20). Taking the lever is a change to the region-loss posture, so it needs a new ADR. Any change to second-region replica or GPU counts must state its effect on spillover capacity (N14).
5. **Open items stay with their owners.** Home headroom for the second region's traffic at peak under N+1 stays with K2/G5 (OQ-374). Second-region h_min behaviour under N−1 stays with ADR-034 (Y8 X-6).

## Consequences

- C0 avoids a full standby (≈ +$2.36M/month list, ≈ +$1.28M committed on price book v2, ADR-075; ≈ $1.0M on the superseded AWS basis) and accepts that one home-region event of more than a few minutes spends a large share of a quarter's 99.9% budget.
- K4 loses a −$0.57M/month lever unless the posture changes. The lever table shows it as blocked, not as free money.
- The posture depends on drills: the quarterly home-region-loss game day and the 15-minute production FROZEN rehearsal (`53_K2` D12, K2-1, K2-2).
- If the GPU-bound spillover estimate is optimistic, because index-replica CPU is not verified, degraded service is worse than N14 says. K2 measures this.

## Alternatives considered

- **A full standby for 99.99%** (`53_K2` D10 option d, then a separate US standby region; now us-east4 sized to home peak). Rejected at C0 on cost (≈ +16% of list COGS on price book v2; ≈ +9–12% on the AWS basis). It is the upgrade path.
- **No failover; a home outage is a full outage** (option a). Rejected: it wastes the ≈ 48% of home mean load the second region could carry off-peak.
- **Automatic promotion on health checks** (option c). Rejected: false alarms cost a fenced epoch and replication-lag data loss (`53_K2` F11).
- **Take lever #7 and keep the posture.** Rejected: one second-region replica leaves no hedge target and stalls binding under N−1 (Y8 X-6), so spillover would fail exactly when it is needed.

## Revisit trigger

- The operator asks for 99.99% or an enterprise contract needs a published SLA.
- Region-event downtime measured in a quarter exceeds 50% of the 99.9% budget.
- The second region's affinity weight rises enough that `region_share_primary` falls below 0.7.
- K2 measures spillover capacity below 30% of home mean.
- G2 overrules the working default.
