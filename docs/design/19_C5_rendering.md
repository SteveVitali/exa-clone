# 19_C5 — Rendering: priced escalation, a fail-closed browser fleet, capture as an observation, and a no-evasion anti-bot posture

**Stream:** C (Acquisition)
**Ledger rows covered:** C5
**Researched:** 2026-11-29 to 2026-11-30 (`date -u` fetches 2026-11-29T23:48:34Z–23:59:09Z; local measurement 2026-11-29T23:57:39Z–2026-11-30T00:04:15Z)
**Author:** W2 row worker (fresh context) / Claude Opus 5.5 (`claude-opus-5-5`), common brief v3, ROW brief
**Depends on notes:** 18_C4 (`dep:`; gateway fetch API CT-C4-02, permits CT-C4-01, `FetchOutcome` CT-C4-03, attempt log CT-C4-06, assignment table CT-C4-07, the destination guard D5, identity at egress D4, `subresource` fetch class D12, REQ-C4-12), 21_D1 (the `ContentInsufficiency` signal CT-D1-03, `rendered_dom` source format, materialisation states, §7.7 and D9 evaluation), 16_C2 (D3 dispatch rule with Λ_render, crawl classes CT-C2-06), 20_C6 (live-fetch escalation rule, the interactive render class; read but not a `dep:`), 23_D3 (challenge pages are never evicted; the rendered-profile sample re-fetch), 15_C1 (`link_rendered` source class), 13_B2 + `docs/design/capacity/` (render rows), 14_B3 (D1 representation identity, D2 clock registry incl. `t_render`, D7 P-OBS, INV-1…18), 24_E1 (OQ-E1-3 rendered payload size), Y2 (HLD v1, the frozen frame), 11_B1 (Contents "JS-rendered pages automatically", `extended` `contentOrigin`), 08_A6 (A6-023, A6-027, A6-033, A6-107), 04_A4, 01_A7. 17_C3 and K1 are **absent at writing**; their interfaces are assumed and flagged.
**Confidence overall:** medium-high for the mechanisms (browser vendor protocol docs and process-model docs, a comparable engine's rendering docs, two automation tools' docs, an OSS archival crawler's configuration, an OSDI paper, a CDN's bot and challenge docs, and the W3C WebDriver draft agree); **medium-low for the numbers**: the per-render time, memory, request mix and render-gain figures come from a small local run (106 renders of home and inner pages of 57 sites sampled from a top-10k list, on a laptop), which is good for shape and for 2× sizing, not for the fleet. Exa's production renderer is **unknown** (04_A4).

> **Labels.** DOCUMENTED (E2) · DISCLOSED (E1, dated) · INFERRED · PROPOSED (ours) · UNKNOWN. Provisional ids introduced here: `CT-C5-01…07`, `INV-C5-a…d`, `REQ-C5-01…24`, `N1…N22`, `F1…F14`, `D1…D14`. The coordinator assigns final ids at fold. Facts about Exa are as of 2026-11-29 (Q-20).

---

## Verdict

1. **Render only when it pays, and let the scheduler set the price.** The static fetch is always first. A render is an escalation decided per URL from three inputs: D1's insufficiency signal (CT-D1-03), a per-host-template **render-gain posterior** (a Beta estimate, refreshed by paired static/render samples), and the URL's value from C2. A URL renders when `p_gain × V_i ≥ Λ_render × E[browser-seconds]`. Λ_render is C2's render multiplier (16_C2 D3), so the 12% budget (`render_fraction`, REQ-B2-07) is enforced by a price, not by a hard-coded threshold. The "classifier" is rules plus counted rates, with no trained model (HD-9; Q-38 "scalar fitting = tuning") (D1).
2. **Most pages do not need it, and the gain is concentrated.** In the HTTP Archive's 2025 crawl, rendered pages carry a median of only 16–18% more words than raw HTML, a canonical appears only after rendering on ≈ 2% of sites, and structured data is injected by script on 2% (F6). Our local run agrees in shape: median rendered/raw word ratio 1.1×, one SPA shell in 106 pages, and a material word gain (≥ 1.5× and ≥ +100 words) on 23%, which is an **upper bound** because a crude extractor counts injected chrome too (F9). The design therefore spends its complexity on picking the right 12%, not on rendering everything.
3. **A render is an observation, not a derivation.** Page script reads the clock, random numbers, cookies, screen size and live API responses (Jawa's four sources of non-determinism, F8). So a render cannot be keyed as `H(definition, inputs)` (INV-2). It is committed through P-OBS as its **own representation** (`render_mode = rendered`), with its client characteristics, browser build and settle state in the observation metadata (INV-1). D1 extracts it with the same code it uses for static HTML (D2).
4. **One origin request where possible.** An escalation after a fresh static fetch **fulfils the navigation from the committed static body** (age ≤ 10 min), so the origin sees the document once. A host-template whose policy is `always` renders directly, and the navigation response is committed as the static observation too: one request, two observations (D3).
5. **The browser has no network.** Every request the page makes is paused by the browser's request-interception protocol and executed by C4's egress gateway under a `subresource` permit: guard, identity, signature, budget and attempt log included (REQ-C4-12). The browser runs in a network namespace with no route. Anything the interception layer misses (WebSockets, DNS prefetch, a protocol bug) **fails closed** (D4; INV-C5-a).
6. **Subresources, not documents, are the gateway load.** A render made ≈ 93 network requests after blocking images, fonts and media (median 65; 41% to third parties; F10). At 10,615 renders/s that is up to **≈ 10⁶ subresource attempts/s, 6–9× the page attempt rate** that sized C4 (`attempts_per_s`). Type blocking, a tracker blocklist, a zonal cache for scripts and stylesheets and a per-render request cap bring it to ≈ 4–7×10⁵/s. C4's gateway sizing must add a subresource row (D5; a conflict for X2).
7. **Isolation is layered, because a browser context is a state boundary, not a security boundary.** Contexts are single-use. Browsers are recycled. Each browser runs inside an outer sandbox (a microVM or a user-space-kernel sandbox) with no credentials and no route. Background, interactive (live fetch) and evaluation pools are separate, and tenant-scoped renders never share a browser process with public ones (D6).
8. **Settle on "almost idle", never on "network idle".** 16% of our renders never reached network idle within 20 s. Waiting for `load`, then ≤ 2 requests in flight for 500 ms, with a 10 s cap, gave a mean service time of **3.5 s (p50 2.4 s, p90 7.9 s)**, and innerText grew ≥ 5% after that point on only 2 of 100 pages (F9). That halves B2's 6 s and cuts the fleet from 166 nodes to ≈ 115 even at our higher measured memory (≈ 0.6 GiB per context) (D7, §1).
9. **Capture the DOM, not pixels.** The primary capture is the serialised DOM with shadow DOM flattened and same-origin frames inlined, plus a compact layout sidecar (visibility and box per text node). Screenshots are sampled (0.1%), plus every K1 gold item and every suspected challenge. Storing a full-page screenshot per render would cost ≈ 54 PB over the 180-day history; the DOM costs ≈ 12 PB (D9).
10. **Anti-bot posture: identify, detect, back off, never evade.** The renderer presents the crawler's identity in both the wire `User-Agent` and the script-visible one, signs every request at the gateway (Web Bot Auth), leaves `navigator.webdriver` true and uses no stealth patches, proxies or CAPTCHA solving (Exa's crawler "does not attempt to bypass … CAPTCHAs", F13). A challenge (`cf-mitigated: challenge`, or a fingerprint) or an HTTP 402 is a typed outcome that goes to C3 and K3. It never triggers a render escalation, because a render cannot honestly fix it (D11).
11. **Self-run beats managed at the design point; managed wins at v0.** A managed browser at $0.10 per browser-hour would cost ≈ $4.6M/month for our 63,690 mean contexts, 4.5× the self-run fleet. At v0's two contexts it costs ≈ $156/month against ≈ $260 for a dedicated node (D14).

---

## 0. Requirements

**Functional.** C5 must:
- (R1) decide, per URL and per request, whether a static fetch is enough or a browser render is needed, and record why (A6-033: "recording the reason");
- (R2) render with JavaScript, within the contract promise that Contents handles "JavaScript-rendered pages … automatically" (F13; 11_B1 row "PDFs and JavaScript-rendered pages") for both the background crawl and live fetch (C6);
- (R3) route every byte the page requests through C4's gateway (REQ-C4-12), so politeness, SSRF guard, identity and attempt logging hold for renders exactly as for fetches;
- (R4) capture the post-script document (DOM, layout facts, rendered links) and, on demand, screenshots, and hand them to E1 as an observation for D1;
- (R5) charge every render to a durable owner before it runs (INV-6; REQ-A6-09) and keep the render volume inside B2's budget (REQ-B2-07);
- (R6) publish the per-host render share C2 needs for its dispatch rule (16_C2 D3) and the rendered-vs-raw link delta C1 asked for (15_C1 OQ 5);
- (R7) supply K1 and D1 with paired static/render samples and gold capture (D1 D9 (b)).

**Non-functional.**
- Sustain 10,615 renders/s mean (`render_per_s`) with 1.5× burst headroom (`render_burst_factor`).
- Live renders finish inside the caller's `livecrawlTimeout` budget (default 10 s; 20_C6) or are skipped with a notice, never silently.
- No page script can reach the network, the host, another render's state or a secret.
- A render never breaks politeness: every subresource is a logical request charged to a host budget (A6-023).
- Render failure degrades to the static observation, never to nothing (INV-8).

**Boundaries.**
- **C2** prices renders (Λ_render) and sets class budgets. **C5** decides which URLs render and runs the fleet.
- **C4** executes every network request. C5 never opens a socket to the internet.
- **D1** signals insufficiency and extracts rendered DOM like any payload. D1 never asks for a render itself (REQ-D1-13).
- **C6** owns live-fetch semantics and decides whether a live request may wait for a render. C5 supplies the interactive pool and a latency estimate.
- **C3** owns robots verdicts and host and IP limits, including for subresource hosts (assumed; C3 absent).
- **K3** owns legal posture on challenges, paywalls, 402 and consent walls. **K1** owns evaluation execution.
- **E3** owns the GPU model-serving plane (Q-38 C5). C5 uses no GPU at C0.

---

## 1. Numbers (worksheet rows cited by id; new inputs labelled)

**From the B2 worksheet (`docs/design/capacity/`, design point):**

| Quantity | Value | Worksheet id | Kind |
|---|---|---|---|
| Renders | 9.17×10⁸/day = 10,615/s | `rendered_per_day`, `render_per_s` | E5 |
| Share of successful background fetches rendered | 12% | `render_fraction` | E5 (A6-027 used 20%) |
| Render service time | 6 s mean | `render_service_s` | E5 |
| Concurrent contexts (Little's law) | 63,690 mean; 95,536 provisioned at ×1.5 | `render_concurrency`, `render_concurrency_peak` | E5 |
| Contexts per node | 576 (memory-bound: 384 GiB × 0.75 ÷ 0.5 GiB) | `render_ctx_per_node`, `render_ctx_mem_gib`, `render_node_mem_usable` | E5 |
| Render nodes; cost | 166; $1.04M/month, 13% of the list cost | `render_nodes`, `cost_render_fleet` | E5 on E4 prices |
| Extra bytes per render before cache; cache hit | 800 KB; 0.5 | `render_extra_bytes`, `render_subresource_cache_hit` | E4-anchored E5; E5 |
| Render share of inbound bytes | 52% | `fetch_bytes_per_s` (§4.2 of 13_B2) | E5 |
| Live fetches | 1,090/s mean | `live_fetch_per_s` | E5 |
| CPU node | 192 vCPU, 384 GiB, $8.568/h | `cpu_node_vcpu`, `cpu_node_gib`, `cpu_node_usd_h` | E4 |

**New in this note** (E5 unless stated; "measured" = the local run of F9/F10, 106 renders, small and biased toward large sites):

| # | Quantity | Arithmetic | Value | Kind · source | Decision it drives |
|---|---|---|---|---|---|
| N1 | Cost per render | $1,038,270 ÷ (9.17×10⁸ × 30.42 days) | **$37 per 10⁶ renders** | E5 on B2 | the unit K4 prices |
| N2 | Cost per page attempt | 15 fetch nodes × $8.568 × 730 ÷ (9.55×10⁹ × 30.42) | $0.32 per 10⁶ attempts | E5 on 18_C4 N8 | a render ≈ **115×** a fetch attempt |
| N3 | Rendered/raw word ratio, HTTP Archive 2025 | median difference, home and inner pages | 16–18% | E4 (F6) | rendering's value is concentrated, so escalate selectively (D1) |
| N4 | Rendered/raw word ratio, measured | DOM words ÷ static words, n = 106 | p10 1.0, p50 1.1, p90 2.4 | measured (F9) | same shape as N3 |
| N5 | SPA shells, measured | static < 50 words, rendered ≥ 150 | 1 / 106 | measured | shells are rare; they are the easy case |
| N6 | Material word gain, measured | ≥ 1.5× and ≥ +100 words | 24 / 106 = 23% (upper bound) | measured | consistent with a 12% budget once injected chrome is excluded (D1) |
| N7 | Rendered links gained, measured | ≥ 1.5× and ≥ +10 same-site links | 3 / 106 | measured | rendered links matter for few hosts (15_C1 OQ 5) |
| N8 | Time to `load`, measured | from navigate | p50 1.5 s, p90 4.0 s | measured | settle rule (D7) |
| N9 | Network idle reached within 20 s | | 89 / 106 (16% never) | measured; E4 (F7 "DISCOURAGED") | never settle on network idle (D7) |
| N10 | Service time under the D7 rule | min(network-almost-idle after load, 10 s) | **mean 3.46 s**, p50 2.4 s, p90 7.9 s, 9 capped | measured | proposed `render_service_s` 6 → 3.5 |
| N11 | Text growth after the D7 settle point | innerText final ÷ at almost-idle ≥ 1.05 | 2 / 100 | measured | waiting longer buys almost nothing |
| N12 | Memory per concurrent context | Δ RSS of all browser processes ÷ 8 contexts, 6 batches | 458–752 MB, mean ≈ 620 MB | measured; RSS overcounts shared pages | proposed `render_ctx_mem_gib` 0.5 → 0.6 |
| N13 | CPU per render | 112.7 CPU-s ÷ 106 renders (all browser processes) | ≈ 1.06 CPU-s; ≈ 0.17 vCPU per context at 6.25 s wall | measured on a laptop core | keep `render_ctx_vcpu` = 0.3 (server cores are slower; headroom) |
| N14 | Render fleet under N10 + N12 | 10,615 × 3.46 × 1.5 ÷ (384 × 0.75 ÷ 0.6) | 55,092 contexts; **115 nodes; $0.72M/month** | E5 on measured | −50 nodes vs B2; 96 nodes if memory stays 0.5 GiB |
| N15 | Network requests per render, measured | after blocking image, font, media | mean 93, median 65; 41% third-party; 21 hosts | measured (F10) | subresources dominate gateway load (D5) |
| N16 | Request mix, measured | all requests incl. blocked | image 34%, script 27%, fetch+XHR 12%, other 9%, font 7%, stylesheet 5%, document 3%, ping 2% | measured | what to block, what to cache (D5) |
| N17 | Subresource attempts at the gateway | 10,615 × {93, 68, 40} | **9.9×10⁵ / 7.2×10⁵ / 4.2×10⁵ per s** (none / cache only / cache + blocklist + cap) | E5 on measured | 3.8–8.9× the page attempt mean; C4 must size for it |
| N18 | Gateway CPU for subresources | N17 × 3–8 ms | ≈ 1,300–7,900 vCPU = 7–41 nodes | hypothetical per-attempt CPU | a C4/B2 worksheet row (conflict cf1) |
| N19 | Transfer per render, measured | encoded bytes with images/fonts/media blocked | median 1.4 MB, mean 2.3 MB; 47% third-party | measured, top-site bias | B2's 800 KB is low; measure in fleet (risk rk2) |
| N20 | Rendered DOM, compressed | gzip of the serialised DOM | median 54 KB, mean 71 KB (static: 41 / 58 KB) | measured | +27 KB per render over B2's 44 KB (24_E1 OQ-E1-3) |
| N21 | Storage of rendered DOM over the history | 9.17×10⁸ × 71.4 KB × 180 days | ≈ 65 TB/day; ≈ 11.8 PB; ≈ $47k/month cold, $247k standard | E5 on measured + `s3_*` | DOM always (D9) |
| N22 | Full-page screenshots if always taken | 9.17×10⁸ × 330 KB (JPEG q60, ≤ 12,000 px) × 180 days | ≈ 303 TB/day; ≈ 54 PB; ≈ $218k/month cold | E5 on measured | screenshots sampled at 0.1% ≈ 0.3 TB/day (D9) |
| N23 | Cross-zone transfer if render pools were not zone-local | 4.25 GB/s × 86,400 × 30.42 × $0.02/GB | **≈ $223k/month** (21% of the render fleet) at B2's bytes; ≈ 2× at N19's | E4 price (F12) + E5 | zone-affine render pools (D10) |
| N24 | Managed browser alternative | 63,690 × $0.10 × 730 | **≈ $4.65M/month** (4.5× self-run); v0: 2.14 × $0.10 × 730 ≈ $156 | E4 price (F12) | build at the design point, buy at v0 (D14) |
| N25 | Self-run cost per in-use context-hour | $8.568 ÷ 576 ÷ (63,690 ÷ 95,536) | ≈ $0.022 | E5 | the break-even reference for N24 |
| N26 | Live renders (interactive pool) | 1,090/s × 15% (hypothetical) × 4 s × 2 (interactive headroom) | ≈ 1,300 contexts ≈ 3 nodes, provisioned N+1 per zone = 6 | hypothetical | a reserved, separate pool (D10, D12) |

**Sensitivity.**
- `render_fraction` is the dominant lever (13_B2 §7: ±6–13% of total cost). D1's price form makes it a target, and the alarm at 1.25× (REQ-B2-07) is its guard.
- `render_service_s` moves the fleet linearly. Our settle rule gives 3.5 s on a fast laptop; server cores, cold subresource caches and the gateway hop will add latency. The fleet should be provisioned at B2's 6 s until K2 measures (REQ-C5-20).
- `render_ctx_mem_gib`: macOS RSS overcounts shared libraries, so 0.6 GiB is a conservative reading; site isolation adds one renderer process per site in the page.
- Subresource requests per render (N15) is new and is the number that most changes **another** row's fleet (C4).

---

## 2. Findings

### F1 — Headless Chrome is the full browser; the old headless lives on as a separate shell binary; its default user agent announces "HeadlessChrome"

**Claim:**
- Since Chrome 112, Headless mode creates but does not display platform windows, and all other functions are available without limitation. "Chrome now has unified Headless and headful modes."
- "Since Chrome 132.0.6793.0 the old Headless mode is only available as a standalone binary named chrome-headless-shell."
- A local headless Chrome 158.0.8127.89 reported the user agent `… HeadlessChrome/158.0.0.0 Safari/537.36` on its `/json/version` endpoint.

**Status:** VERIFIED
**Evidence class:** E4 (vendor docs, last updated 2024-10-21) + E5 (local observation)
**Evidence:** `https://developer.chrome.com/docs/chromium/headless`; local DevTools `/json/version` output at 2026-11-29T23:55Z.
**Retrieved:** 2026-11-29T23:48:34Z
**Implication for the spec:**
- The production renderer is a normal evergreen browser build, so pages behave as for users. The lighter shell binary is a compared option with its own feature gaps (D6).
- The default user agent already discloses automation. We replace it with our crawler identity, never with a plain browser string (D11).

**Outline delta:** new E4 anchor (C5 tooling, Q-7 compared option).

### F2 — The DevTools protocol provides every primitive the design needs: per-request interception, disposable contexts, flattened DOM snapshots, full-page screenshots, lifecycle events and virtual time

**Claim** (protocol 1.3, `browser_protocol.json`):
- `Fetch.enable`: "A request will be paused until client calls one of failRequest, fulfillRequest or continueRequest". `requestPaused`: "The request is paused until the client responds"; the request stage is distinguishable from the response stage, and "redirect responses and subsequent requests are reported similarly". `continueRequest` header overrides "do not extend to subsequent redirect hops". `fulfillRequest` supplies status, headers and body.
- `Target.createBrowserContext`: "Creates a new empty BrowserContext. Similar to an incognito profile but you can have more than one", with optional `proxyServer` per context. `disposeBrowserContext`: "All the belonging pages will be closed without calling their beforeunload hooks."
- `DOMSnapshot.captureSnapshot` (experimental) returns the full DOM tree, including iframes, template contents and imported documents, "in a flattened array", with layout and allow-listed computed styles; shadow DOM in the result is flattened.
- `Page.captureScreenshot` with `captureBeyondViewport`; `Page.lifecycleEvent` for "navigation, load, paint, etc"; `Page.javascriptDialogOpening` (an unhandled dialog "will stall the page execution").
- `Emulation.setVirtualTimePolicy` (experimental) replaces "real-time with a synthetic time source" with a budget; `Network.setBlockedURLs` (experimental).

**Status:** VERIFIED
**Evidence class:** E4 (vendor protocol definition)
**Evidence:** `https://raw.githubusercontent.com/ChromeDevTools/devtools-protocol/master/json/browser_protocol.json` (the `tot` HTML pages are JavaScript shells); used live in the F9 run (Fetch, Target, Page, Network, Performance domains).
**Retrieved:** 2026-11-29T23:48:57Z
**Implication for the spec:**
- Interception at the request stage lets the gateway, not the browser, perform every fetch (D4). Each redirect hop comes back to us as a new paused request, so the guard runs per hop.
- A per-context proxy is the alternative wiring. It needs TLS interception to see requests inside HTTPS, so it is the weaker option (D4).
- DOMSnapshot gives layout and visibility for D1's sections and hidden-text rules. It is experimental, so the capture format is versioned (D9).
- Dialogs must be auto-dismissed or the render hangs (D8).

**Outline delta:** EXTENDS A6-033 (mechanism for "separate browser and HTTP pools" and "bounded completion").

### F3 — Chromium's process model: separate profiles never share a renderer process, renderers are sandboxed out of the network, and process reuse is bounded by a soft limit

**Claim:**
- "Two documents from different profiles or StoragePartitions can never share the same renderer process." Process reuse "can only happen in suitable cases, such as within a given profile or respecting a process lock."
- Site Isolation means "each renderer process is only allowed to access data from a single site", with browser-enforced checks that prevent "compromised renderer processes … from asking for cross-site data".
- On desktop, a "soft" process limit based on memory triggers random reuse of same-site processes once exceeded.
- The Linux setuid sandbox "enters new PID and network namespaces, preventing the sandboxed process from directly accessing the network", chroots to an empty directory and drops capabilities. Chrome layers setuid, namespaces and seccomp-BPF.

**Status:** VERIFIED
**Evidence class:** E4 (Chromium design docs, HEAD)
**Evidence:** `https://chromium.googlesource.com/chromium/src/+/HEAD/docs/process_model_and_site_isolation.md`; `https://chromium.googlesource.com/chromium/src/+/HEAD/sandbox/linux/README.md` (both via `?format=TEXT`).
**Retrieved:** 2026-11-29T23:48:34Z
**Implication for the spec:**
- Contexts in one browser are process-separated for page content, but they share one **browser process** and network service. A compromise of that process sees every context. So the browser instance, not the context, is the unit of security isolation (D6; A6-033 "a BrowserContext is state isolation, not a security boundary").
- Process-per-site multiplies memory per render (N12). We keep Site Isolation on because the content is hostile.

**Outline delta:** CONFIRMS A6-033 with primary sources.

### F4 — Containers are not a sandbox; microVMs start in ≤ 125 ms with ≤ 5 MiB VMM overhead; cgroup v2 gives hard memory and CPU limits

**Claim:**
- gVisor: "Containers are not a sandbox … using a single, shared kernel … means that container escape is possible with a single vulnerability." gVisor is "an application kernel", "not a syscall filter".
- Firecracker's specification: VMM thread memory overhead "<= 5 MiB"; "<= 125 ms to go from receiving the Firecracker InstanceStart API call to the start of the Linux guest user-space"; the virtualisation layer adds "on average 0.06ms of latency".
- cgroup v2: `memory.max` is the "memory usage hard limit … If a cgroup's memory usage reaches this limit and can't be reduced, the OOM killer is invoked in the cgroup." `cpu.max` sets "the maximum bandwidth limit" as `$MAX $PERIOD`.

**Status:** VERIFIED
**Evidence class:** E4 (OSS docs; kernel docs)
**Evidence:** `https://raw.githubusercontent.com/google/gvisor/master/README.md`; `https://raw.githubusercontent.com/firecracker-microvm/firecracker/main/SPECIFICATION.md`; `https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/cgroup-v2.rst`.
**Retrieved:** 2026-11-29T23:59:09Z
**Implication for the spec:**
- The outer boundary around a browser is a microVM or a user-space-kernel sandbox, not a bare container (D6).
- At ≤ 125 ms boot, a microVM per **browser instance** (recycled every ~50 renders) costs ≈ 2.5 ms per render. A microVM per render would add ≈ 4% to a 3.5 s render plus memory churn, so it is reserved for tenant-scoped renders (D6).
- A browser's cgroup gets `memory.max` sized to its context slots, so an OOM kills one browser, not the node (D8).

**Outline delta:** new E4 anchors (isolation options for X3).

### F5 — Google's rendering service: queue every 200 page, render with evergreen headless Chromium, re-extract links, cache aggressively, stay stateless, never interact

**Claim:**
- Googlebot queues every page with a 200 status for rendering unless a robots meta tag or header forbids indexing. A page may wait on the queue for seconds or longer; when resources allow, "a headless Chromium renders the page", and Googlebot parses the rendered HTML for links again. Rendering may be skipped for non-200 pages and for `noindex` pages, and JavaScript from blocked files or on blocked pages is not rendered.
- Googlebot "caches aggressively", and WRS may ignore caching headers.
- WRS keeps no state across page loads (local and session storage and cookies are cleared), declines user permission requests, supports no WebSockets or WebRTC connections and, by feature detection, no WebGL. It flattens shadow and light DOM.
- Lazy loading must trigger on viewport visibility, because "Google Search does not interact with your page".
- Rendering user agents carry a Chrome version and the crawler token, e.g. `… Chrome/W.X.Y.Z Mobile Safari/537.36 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)`.
- Dynamic rendering (serving pre-rendered HTML to crawler agents) "was a workaround and not a long-term solution". It is not cloaking "as long as your dynamic rendering produces similar content".

**Status:** VERIFIED
**Evidence class:** E4 (comparable-engine docs)
**Evidence:** `https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics` (updated 2026-03-04); `…/javascript/fix-search-javascript` (2025-12-18); `…/javascript/lazy-loading` (2025-12-10); `…/javascript/dynamic-rendering` (2025-12-10); `https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers`.
**Retrieved:** 2026-11-29T23:48:34Z; 2026-11-29T23:49:25Z
**Implication for the spec:**
- A render-everything policy is feasible for an engine with Google's budget. Ours is 12% (B2), so we escalate selectively (D1), but we copy the rest: a queue, stateless single-use contexts, declined permissions, no WebSockets, flattened shadow DOM, no interaction, a tall viewport, an aggressive subresource cache (D4–D9).
- Robots applies to subresources under the crawler identity (D5). Non-200 and `noindex` pages are not escalated (D1).
- Sites that serve pre-rendered HTML to crawler agents make the static fetch sufficient. So the identity on the static fetch matters to the render decision (D11).

**Outline delta:** EXTENDS A6-033 (comparable-engine anchor); CONFIRMS 15_C1 `link_rendered`.

### F6 — HTTP Archive Web Almanac 2025: rendered pages have a median of 16–18% more words than raw HTML; ≈ 2% have a canonical only after rendering; 2% inject structured data by script

**Claim:**
- Comparing rendered and raw word counts on home pages, "the discrepancy is small": the median difference is 18% on desktop and 16% on mobile. On inner pages the median is 17% (desktop) and 16% (mobile). The 10th percentile reaches 33–37%.
- "Only in around 2% of cases is there a canonical missing in the raw HTML but present in the rendered DOM." "Rendered Change Canonical issues occur in 2.71% of desktop sites and 3.02% of mobile sites."
- "Just 2% of mobile and desktop crawls have structured data added via JavaScript."
- "The more words, the less they rely on client-side rendering."

**Status:** VERIFIED
**Evidence class:** E4 (measurement; HTTP Archive crawl population: home and sampled inner pages; published 2026-01-15, updated 2026-06-09)
**Evidence:** `https://almanac.httparchive.org/en/2025/seo`. The 2025 JavaScript chapter URL returned 404.
**Retrieved:** 2026-11-29T23:52:21Z
**Implication for the spec:**
- The typical page loses little without rendering. The gain is in a tail, so the escalation policy must find the tail per host template (D1).
- D2's `rel=canonical` from rendering is a ≈ 2–3% case and must be flagged as rendered-only (22_D2 already says so).

**Outline delta:** new E4 anchor for `render_fraction`; CONFIRMS B2's choice of 12% over A6's 20% as plausible.

### F7 — "There is no way to tell that the page is loaded": automation tools discourage network-idle; an archival crawler waits up to 90 s and scrolls

**Claim:**
- Playwright: "Modern pages perform numerous activities after the load event was fired … There is no way to tell that the page is loaded." `networkidle` is "**DISCOURAGED** consider operation to be finished when there are no network connections for at least 500 ms."
- Playwright contexts are "incognito-like profiles … fast and cheap to create and are completely isolated, even when running in a single browser" (state isolation).
- Browsertrix Crawler (archival; docs at commit cd559238, 2026-10-29) defaults: `--waitUntil` `["load","networkidle2"]`, `--pageLoadTimeout` 90 s, `--behaviors` `["autoplay","autofetch","autoscroll","siteSpecific"]`, `--behaviorTimeout` 90 s, `--netIdleWait` 2 s.

**Status:** VERIFIED
**Evidence class:** E4 (OSS docs and config)
**Evidence:** `https://raw.githubusercontent.com/microsoft/playwright/main/docs/src/navigations.md`; `…/docs/src/api/params.md`; `…/docs/src/browser-contexts.md`; `https://raw.githubusercontent.com/webrecorder/browsertrix-crawler/main/docs/docs/user-guide/cli-options.md`.
**Retrieved:** 2026-11-29T23:49:52Z; 2026-11-29T23:52:21Z
**Implication for the spec:**
- The settle rule is a budgeted heuristic with a hard cap, never "until idle" (D7).
- Archival fidelity (scroll, autoplay, 90 s) is a different objective. Its defaults would cost ≈ 15–25× our service time. Interaction is excluded at C0 (D7, D11).

**Outline delta:** CONFIRMS A6-033 ("bounded completion (not network-idle)").

### F8 — Jawa (OSDI 2022): JavaScript is 44% of median page bytes; page execution depends on server state, client state, client characteristics and Date/Random/Performance APIs

**Claim:**
- "JS accounts for 44% of the bytes on the median page today; up from 20% in 2000" (landing pages of 300 sites).
- Many pages adapt how they render to four inputs: server-side state, client-side state (cookies, local storage), client characteristics (user agent, screen size), and the `Date`, `Random` and `Performance` APIs.
- Archives that "store the end-state of page loads (e.g., screen captures) break post-load interactions". On 1M archived pages Jawa cuts storage by 41% and raises crawl rate by 39% relative to the Internet Archive's techniques.

**Status:** VERIFIED
**Evidence class:** E4 (peer-reviewed paper, July 2022)
**Evidence:** Goel, Zhu, Netravali, Madhyastha, "Jawa: Web Archival in the Era of JavaScript", OSDI '22, `https://www.usenix.org/system/files/osdi22-goel.pdf` (text extracted locally from the PDF).
**Retrieved:** 2026-11-29T23:52:21Z
**Implication for the spec:**
- A render's output is a function of time, randomness and live server responses, so it is an observation (INV-1), not a reproducible derivation (INV-2) (D2).
- Client characteristics are part of the render profile and are recorded: user agent, viewport, locale, timezone (D2).
- We are not an archive. We store the end state (DOM), not the scripts, and accept that interactions are not replayable (D9).

**Outline delta:** new E4 anchor; supports D2 against "rendering is just another derived column".

### F9 — Local measurement: render time, settle behaviour, memory, CPU, payload sizes and render gain on 106 pages

**Claim** (our run; population: home pages of 57 reachable sites from a seeded random sample of 90 domains in a top-10,000 list, plus one same-site inner page each where found; 33 domains failed the static fetch or returned 4xx/5xx and were not rendered):
- Headless Chrome 158 via CDP; one fresh context per render; images, fonts and media blocked by interception; 1280×2000 viewport; 4 renders in parallel; hard cap 20 s.
- Time to `load`: p50 1.5 s, p90 4.0 s. 17 of 106 renders (16%) **never reached network idle** in 20 s. Network-almost-idle after load: p50 2.3 s, p90 6.2 s.
- Under the D7 rule (stop at almost-idle after load, cap 10 s): mean 3.46 s, p50 2.4 s, p90 7.9 s; 9 renders capped. innerText grew ≥ 5% after that point on 2 of 100.
- Main-thread task time: p50 0.35 s, mean 0.67 s. All browser processes together used 112.7 CPU-s for 106 renders (≈ 1.06 CPU-s each).
- Memory: 8 concurrent contexts added 458–752 MB of RSS per context across 6 batches (mean ≈ 620 MB).
- Bytes: median 1.4 MB, mean 2.3 MB transferred per render with images, fonts and media blocked.
- Payloads: rendered DOM gzip median 54 KB, mean 71 KB; static HTML gzip median 41 KB, mean 58 KB. Viewport JPEG (q60) mean 123 KB; full-page JPEG (≤ 12,000 px) median 291 KB, mean 330 KB.
- Render gain (crude tag-stripping word count, applied to both raw HTML and the serialised DOM): ratio p10 1.0, p50 1.1, p90 2.4. One SPA shell (1 → 427 words). 24 pages (23%) gained ≥ 1.5× and ≥ 100 words. 4 lost words. 3 gained ≥ 1.5× same-site links. No `cf-mitigated` header was seen.

**Status:** VERIFIED (as a measurement of this sample; not representative of our corpus)
**Evidence class:** E5 (our measurement; Apple M3 Pro laptop, macOS 14.4; RSS overcounts shared memory; no gateway hop; no shared subresource cache)
**Evidence:** local run, 2026-11-29T23:57:39Z–2026-11-30T00:01:39Z; domain list from `https://tranco-list.eu/top-1m.csv.zip` (list id PY4VJ), retrieved 2026-11-29T23:54:39Z.
**Retrieved:** 2026-11-30T00:01:39Z (end of run)
**Implication for the spec:**
- Settle rule and cap (D7); proposed `render_service_s` 3.5 s for planning and 6 s for provisioning until fleet-measured.
- Proposed `render_ctx_mem_gib` 0.6 (§1 N12, N14).
- Material gain is a minority even in a JavaScript-heavy, large-site sample, and a crude count overstates it. That supports selective escalation and per-template learning (D1).

**Outline delta:** CORRECTS 13_B2 `render_service_s` (6 → 3.5, E5-measured) and `render_ctx_mem_gib` (0.5 → 0.6); answers part of OQ-B2-7 (render memory).

### F10 — Local measurement: a render makes ≈ 93 network requests after blocking, 41% of them to third parties across ≈ 21 hosts

**Claim** (48 of the F9 pages, rendered again in batches of 8):
- All requests per page: mean 156, median 115. Mix: image 34%, script 27%, "other" 9%, fetch 8%, font 7%, stylesheet 5%, XHR 4%, document 3%, ping 2%, media 0.4%.
- Blocked per page: images 51.8, fonts 10.6, media 0.6. **Network requests after blocking: mean 93, median 65.**
- Third-party share: 41% of requests and 47% of bytes; distinct hosts per page: mean 20.6.

**Status:** VERIFIED (as a measurement of this sample)
**Evidence class:** E5 (our measurement)
**Evidence:** local run, 2026-11-30T00:02Z–00:04:15Z.
**Retrieved:** 2026-11-30T00:04:15Z
**Implication for the spec:**
- Renders, not page fetches, set the gateway's request rate (N17). C4's 15-node sizing counts page attempts only (18_C4 §1) (conflict cf1).
- Scripts plus stylesheets are about a third of all requests and are the cacheable class. Ping and analytics hosts are pure cost (D5).
- 21 hosts per render means per-host politeness for subresource hosts spans every cell (D5).

**Outline delta:** CONTRADICTS 18_C4 N8/§1 sizing (subresource attempts missing); EXTENDS A6-023.

### F11 — Anti-bot realities: challenge pages are machine-detectable, payment can be demanded with HTTP 402, honest identity is verifiable by signature, and automation is self-declared

**Claim:**
- Cloudflare: a Challenge Page response "will have the cf-mitigated header present and set to challenge … regardless of the Challenge Page type". "The content-type of a challenge will be text/html." (Last updated 2026-05-05.)
- Pay per crawl (closed beta): crawlers either present payment intent in request headers and get a 200, or receive "an HTTP 402 Payment Required response with pricing". WAF or Bot Management blocks override it.
- A Verified bot "represents itself honestly" through a Web Bot Auth signature, a published IP list with a stable user agent, or reverse DNS. As of 2026-07-01, signed agents are folded into Verified bots. Customers set AI crawler and agent access policies that define what to block or allow. Web Bot Auth uses Ed25519 keys and a directory at `/.well-known/http-message-signatures-directory`.
- W3C WebDriver (Working Draft, 2026-11-26): `navigator.webdriver` "Returns true if webdriver-active flag is set", defined as "a standard way for co-operating user agents to inform the document that it is controlled by WebDriver".
- Cloudflare fronts 30.5% of websites (18_C4 F13), so one CDN's bot policy reaches about a third of sites.

**Status:** VERIFIED
**Evidence class:** E4 (CDN vendor docs; W3C draft)
**Evidence:** `https://developers.cloudflare.com/cloudflare-challenges/challenge-types/challenge-pages/detect-response/`; `https://developers.cloudflare.com/ai-crawl-control/features/pay-per-crawl/what-is-pay-per-crawl/index.md`; `https://developers.cloudflare.com/bots/concepts/bot/signed-agents/index.md` (serves the Verified bots page, updated 2026-11-12); `https://developers.cloudflare.com/bots/reference/bot-verification/web-bot-auth/index.md`; `https://www.w3.org/TR/webdriver2/`.
**Retrieved:** 2026-11-29T23:49:25Z (challenge); 2026-11-29T23:52:21Z (others)
**Implication for the spec:**
- The honest path to access is identity plus signatures, which C4 already provides (D4). A renderer that hides automation would undercut it (D11).
- `cf-mitigated` must survive C4's header allow-list (18_C4 §4 does not list it) so C3 and D3 can classify challenges. 402 needs its own outcome class (D11; conflict cf3).
- A challenge is never "content insufficient", so escalation must check for it first (D1).

**Outline delta:** EXTENDS HD-11 and 18_C4 D11 (block = policy signal) to the render path.

### F12 — Prices: managed browsers at $0.10–0.12 per browser-hour; cross-zone transfer at $0.01/GB in each direction

**Claim:**
- Browserbase: Developer plan "100 browser hours then $0.12/browser hr"; Startup plan "500 browser hours then $0.10/browser hr", 100 concurrent browsers; larger browser sizes at $0.20–0.48/browser-hour; "a typical web scrape runs in under 2 minutes".
- AWS: data "across Availability Zones in the same AWS Region is charged at $0.01/GB in each direction"; within one zone it "is free".

**Status:** VERIFIED (list prices on the retrieval date)
**Evidence class:** E4 (price lists)
**Evidence:** `https://www.browserbase.com/pricing`; `https://aws.amazon.com/ec2/pricing/on-demand/` (section "Data Transfer within the same AWS Region").
**Retrieved:** 2026-11-29T23:52:21Z
**Implication for the spec:** N23–N25; D10 (zone affinity) and D14 (build vs buy).
**Outline delta:** EXTENDS 13_B2 OQ-B2-6 (prices).

### F13 — Exa: Contents handles JavaScript pages "automatically"; its eval gold is rendered in a managed cloud browser and read by a multimodal model; the crawler does not bypass CAPTCHAs; the production renderer is undisclosed

**Claim:**
- Contents "returns clean page content from URLs, handling JavaScript-rendered pages, PDFs, and complex layouts automatically" (DOCUMENTED).
- WebCode (2026-03-23): "we render each page in a Browserbase cloud browser, screenshot it end-to-end", then give the screenshots and the DOM to a multimodal model, so the page is seen after JavaScript execution, lazy loading and dynamic rendering. It also reports a competitor fetch tool that "returned a JavaScript-required shell with no documentation content" (DISCLOSED).
- ExaSearchBot "does not attempt to bypass logins, paywalls, or CAPTCHAs, and submits no forms" (DOCUMENTED, updated 2026-11-13).
- The crawl role posting asks for "dynamic content, JavaScript rendering, and anti-bot measures" and names "TypeScript, Playwright, … CDP" (E3; A5).
- The production renderer, render classifier and browser fleet are undisclosed (04_A4 per-plane summary).

**Status:** VERIFIED (re-fetch of 03_A3 F14, 04_A4 row 27 and 18_C4 F1 sources)
**Evidence class:** E2, E1, E3
**Evidence:** `https://exa.ai/docs/contents/quickstart.md`; `https://exa.ai/blog/webcode.md`; `https://crawler.exa.ai/`; A5 (public job postings); 04_A4.
**Retrieved:** 2026-11-29T23:54:00Z
**Implication for the spec:**
- R2 is a contract obligation, so rendering is C0 scope.
- The WebCode gold method is our K1 gold method (D13). A managed browser for that low-volume use is consistent with D14.
- The no-bypass statement binds our render posture (D11).

**Outline delta:** CONFIRMS 04_A4 and 21_D1 F2; CONFIRMS HD-11 posture.

### F14 — Sources read but not cited as load-bearing

- The 2025 Web Almanac JavaScript chapter URL (`https://almanac.httparchive.org/en/2025/javascript`) returned **404** (INACCESSIBLE) at 2026-11-29T23:52:21Z, so no client-side-rendering share is cited.
- The Cloudflare AI Crawl Control index (`…/ai-crawl-control/llms.txt`) was read for navigation only.

---

## 3. Interfaces (contracts produced and consumed)

**Produced by C5** (provisional ids; X2 assigns final `CT-`):

| id | Interface (kind) | Consumers | Key semantics |
|---|---|---|---|
| **CT-C5-01** | `RenderRequest` (RPC / queue item) | producers: C5 escalation (from CT-D1-03), C1/C2 dispatch (render-direct), C6 live fetch, K1 capture, D3 sample re-fetch | `{request_id, url_key@p, trigger ∈ {d1_signal, policy_always, live, eval_capture, d3_sample, explore}, base_obs_id?, owner{class ∈ crawl_class \| tenant \| eval, budget_ref}, pool ∈ {bulk, interactive, eval}, deadline (monotonic), capture ⊆ {dom, layout, links, screenshot_view, screenshot_full}, profile_version, reason{d1_reasons[], p_gain, V_i, Λ_render}}`. Idempotent on `request_id`. Expired items are dropped, never run late |
| **CT-C5-02** | `RenderGrant` (token minted by the owning cell's fetch controller) | render host agent → gateway (CT-C4-02) | `{grant_id, g, vbucket, assignment_epoch, identity_id, page_host_key, nav_mode ∈ {fulfil_from_obs, fetch}, max_requests (default 150), max_bytes (decoded, 8 MiB), deadline, not_after}`. The agent derives one `subresource` permit (CT-C4-01) per intercepted request from it. The gateway rejects a stale epoch, an exhausted grant or an expired deadline |
| **CT-C5-03** | `RenderOutcome` (producer side of CT-C4-03 → CT-B3-10) | E1 ingest; D1 (via `ObservationCommitted`) | One per render. `{dedup_key = (url_key, profile{render_mode = rendered, …}, g), base_obs_id?, t_fetch (navigation response, gateway clock), t_render (capture instant), outcome ∈ §4 enum, settle ∈ {almost_idle, load_only, deadline}, payload{rendered_dom (HTML, shadow DOM flattened), layout_sidecar?}, render_profile{browser_build, ua_id, viewport, locale, timezone, blocklist_version, settle_policy_version}, sub{requests, bytes, blocked_by_type{}, cache_hits, failed, robots_blocked, third_party_hosts}, console_errors, challenge?{kind, signal}, rendered_link_count}` |
| **CT-C5-04** | Render policy record per host template (table) | C5 escalation; C2 (render share r_i, CT-C2 D3); C6 (live escalation); K2 | `{host_key, template_id, policy ∈ {never, on_signal, always}, gain_alpha, gain_beta, n_paired, last_paired_at, mean_service_s, p75_service_s, challenge_rate, policy_version, op_id}`. Single writer: C5 policy job. Hysteresis on transitions (D1) |
| **CT-C5-05** | Paired comparison record (table) | K1 slices; C5 policy job; D1 (render-gain metrics); C1 (link delta) | `{url_key, static_obs_id, rendered_obs_id, d1_extractor_version, Δmain_chars, Δprojection_hash?, Δsame_site_links, materialization_static, materialization_rendered, structured_data_delta, gain ∈ {material, minor, none, negative}}` |
| **CT-C5-06** | Render budget ledger entries | C2 (class envelopes), J1/C6 (tenant metering for live), K4 | Reservation in browser-seconds before start (`E[service_s]` × pool factor); settlement with the actual seconds. Keyed by `request_id` (INV-16). Uncertain outcomes keep their reservation until reconciled (REQ-A6-09) |
| **CT-C5-07** | Render capacity and latency estimate (published record) | C6 (live gate), C2 (Λ_render controller), K2 | Per pool and zone: `{free_slots, queue_depth, queue_age_p95, service_p50, service_p75, shed_state}`, refreshed every 5 s |

**Consumed by C5:**
- CT-D1-03 `ContentInsufficiency` (reasons `empty_main`, `spa_shell_markers`, `noscript_only`, `script_text_ratio`, `consent_wall`, `truncated_input`).
- CT-C4-02 gateway fetch API (render subresource path), CT-C4-01 permits, CT-C4-07 assignment table (to find the owning gateway), CT-C4-06 attempt log (render requests appear there).
- CT-C2-06 `crawl_class` and C2's Λ_render; the value `V_i` on dispatch items.
- C3 robots verdicts and host limits for subresource hosts (**assumed**: `{robots verdict(identity, url), host_rate, host_concurrency, subresource_capacity?, cdn_class?}`).
- E1 observation ingest (P-OBS) and the static observation's payload reference (for `fulfil_from_obs`).
- The deny set (INV-4) through C1's `do_not_fetch` flags: a suppressed URL is never rendered.

**Changes requested of other contracts:**
- CT-C4-02 / 18_C4 §4: add `cf-mitigated` and `Retry-After`-on-402 to the stored-header allow-list; add outcome class `payment_required_402` and `challenge(kind)` (cf3).
- CT-C4-01: add the `render_grant_id` field to `subresource` permits.
- CT-C2 D3: C5 publishes `r_i` as `P(render | host template)` from CT-C5-04.

---

## 4. Data model

**Representation.** `(url_key, profile)` with `profile.render_mode ∈ {static, rendered}` (B3 D1). A rendered representation has its own head, its own generation sequence (C4 D3: `g = (epoch, seq)` from the same vbucket) and its own observations.

**Render job (in memory at the render host; durable only as the queue item and the outcome).** `request_id`, grant, browser slot, timestamps (`t_admit`, `t_start`, `t_nav_commit`, `t_load`, `t_settle`, `t_capture`), in-flight intercepted requests, counters.

**Render outcome classes (closed enum).**
- `ok(settle ∈ almost_idle | load_only | deadline)`;
- `nav_failed(C4 outcome class)` (the navigation itself failed: DNS, 4xx, 5xx, guard, …);
- `challenge(kind ∈ cf_mitigated | fingerprint | interstitial)`, `payment_required_402`;
- `crashed(kind ∈ renderer_oom | browser_oom | renderer_crash | hang)`;
- `capture_failed(reason)`, `dom_cap_truncated`, `grant_exhausted` (subresource cap reached; the render continues and captures, so this is a flag on `ok` as well);
- `policy_refused(reason ∈ suppressed | robots | noindex | non_200 | budget | expired)` (no browser started).

**Host-template policy (CT-C5-04).** One row per `(host_key, template_id)`; `template_id` comes from D1's host template signal (CT-D1-03 `host_template_id`). Roughly one row per active host template. At ≥ 1.1×10⁵ active hosts (`active_hosts_min`) and a few templates per host, the table holds ≈ 10⁶ rows of ≈ 100 B, about 100 MB, cell-partitioned by vbucket like C1's host record.

**Settle policy and render profile (versioned config artefacts).** Viewport 1280×2000 (desktop) at C0; locale from the region; timezone UTC; blocked resource types; the tracker blocklist version; caps (§D8); the user-agent identity id. A change of `render_profile_version` is a new **acquisition policy**, recorded per observation (INV-1), and gated by K1 (D13).

**Subresource cache entry (zonal, RAM + NVMe).** Key `(normalised URL, request-relevant headers per Vary)`; value `{status, headers (allow-list), body, digest, t_fetch, validators}`. Only `script` and `stylesheet` resource types, only responses without `Set-Cookie`, `Vary: Cookie` or `Cache-Control: private/no-store`, and never any credentialed request (we send none). TTL = max(origin freshness, 24 h) for content-hashed URLs and origin freshness capped at 24 h otherwise, revalidated with validators.

**Layout sidecar.** Per text-bearing element: `{node_index, visible: bool, rect{y, h}, font_px, display}`, delta-encoded. Estimated ≤ 10% of the DOM payload (to be measured; OQ 6).

---

## 5. Design

```
                     C2 Λ_render, class budgets ─────────────┐                 C3 robots / host limits
                                                              ▼                         │
 static observation ─▶ D1 extract ─CT-D1-03─▶ ESCALATION (per cell; policy table CT-C5-04)
 (committed, P-OBS)                          ① challenge / 402 / non-200 / noindex? → no render
                                             ② p_gain from host-template posterior + D1 reasons
                                             ③ render iff p_gain·V ≥ Λ_render·E[s]; reserve budget
 C1/C2 dispatch (policy = always) ──────────────────────┐   │
 C6 live (deadline T) ── CT-C5-01 ──────────────────────┼───┤  K1 capture · D3 sample · exploration ε
                                                        ▼   ▼
                         RENDER QUEUES per zone × pool {interactive ▸ bulk ▸ eval}; max queue age
                                                        │ grant CT-C5-02 from the owning cell (g, epoch)
 ┌─ RENDER NODE (zone-local to the cell) ───────────────▼──────────────────────────────────────────────┐
 │ render host agent (only process with a socket to the gateway; speaks CT-C4-02)                      │
 │   ├─ BROWSER SLOT 1..B  [outer sandbox: microVM or user-space kernel · no route · no secrets ·       │
 │   │     cgroup memory.max/cpu.max · recycled every 50 renders or on RSS/crash]                       │
 │   │     └─ context (single use) → page → CDP: Fetch.requestPaused ─▶ agent ─▶ gateway                │
 │   │          block: image · font · media · ping · websocket · beacon · tracker list                  │
 │   │          cache hit (script/css, zonal) ─▶ fulfil      miss ─▶ gateway ─▶ fulfil                  │
 │   │          settle: load → ≤2 in flight for 500 ms → cap 10 s (live: min(cap, T−elapsed))          │
 │   │          capture: DOMSnapshot (flattened) → HTML + layout sidecar · links · [screenshot sample]  │
 │   └─ outcome CT-C5-03 ─▶ cell spool ─▶ E1 P-OBS ─▶ ObservationCommitted ─▶ D1 (rendered_dom)       │
 └───────────────────────────────────────────────────────────────────────────────────────────────────┘
   ZONAL SUBRESOURCE CACHE (script/css)          EGRESS GATEWAY of the owning cell (C4): permit check,
                                                  guard, identity + signature, host budget, attempt log
```

**Background escalation, step by step.**
1. D1 commits a `content_doc` for a static observation and emits CT-D1-03 with reasons (say `spa_shell_markers`, `empty_main`).
2. The cell's escalation step reads the host-template policy and the URL's `V_i` and `crawl_class`. It checks the hard refusals first: a challenge, a 402, a non-200 status, `noindex`, suppression or robots (D1 step ①).
3. It computes `p_gain` (D1) and compares `p_gain × V_i` with `Λ_render × E[service_s]`. If it renders, it reserves browser-seconds from the class budget (CT-C5-06) and enqueues CT-C5-01 with `base_obs_id` and `nav_mode = fulfil_from_obs` if the static body is ≤ 10 min old.
4. The fetch controller mints `g` for the rendered representation and a `RenderGrant`.
5. A zone-local render node takes the item, opens a fresh context in a warm browser, fulfils the navigation from the stored body, and sends each paused subresource request to the owning gateway (or the zonal cache).
6. It settles (D7), captures (D9), and emits one `RenderOutcome`. The cell spools it and commits it through P-OBS. The reservation is settled with the actual seconds.
7. D1 extracts the rendered DOM. A paired record (CT-C5-05) is written. The policy job updates the host-template posterior.

**Render-direct (policy = `always`).** C2 dispatches the URL with `r_i = 1`. The navigation is fetched through the gateway as a normal `page` request under the grant. The navigation response is committed as the **static** observation (same `g`, `render_mode = static`), and the capture as the rendered one. The origin sees one document request.

**Live fetch (C6).** C6 sends CT-C5-01 with `pool = interactive` and the remaining deadline. If the host template is `always`, C6 goes render-direct at once. Otherwise it fetches statically first and escalates only if `remaining ≥ p75_service_s(interactive) + 0.5 s`. Otherwise it returns the static extraction with `LIVE_RENDER_SKIPPED` (20_C6). The live render's subresources use the user identity and the user share of host budgets.

---

## 6. Decisions

### D1 — Static first; escalate by expected gain priced at C2's Λ_render; per-host-template posteriors with paired exploration; no trained model

**Decision:**
- **Hard refusals first** (no browser starts): a challenge or 402 on the static fetch; a non-200 final status; `noindex` (header or meta) in the static HTML; suppression; robots disallow; `materialization = empty_legitimate`. The reason is recorded as `policy_refused(reason)`.
- **Gain probability.** `p_gain = P(material gain | host template, D1 reasons)`. It is a Beta(α, β) posterior per host template, prior Beta(1, 4) (≈ 20%), updated from paired comparisons (CT-C5-05). D1 reasons shift it by fixed, tuned likelihood ratios: `spa_shell_markers` or `noscript_only` with `empty_main` → ×8; `script_text_ratio` alone → ×2; `consent_wall` → ×0.5 (rendering rarely removes a wall we may not click); none → ×0.3.
- **Price test.** Render iff `p_gain × V_i ≥ Λ_render × E[service_s]`. `V_i` is C2's value of fetching the URL now. `Λ_render` is C2's render multiplier, adjusted by C2 to hold rendered volume at `render_fraction` of successes (16_C2 D3; REQ-B2-07).
- **Policy states** per host template: `never` (posterior mean ≤ 0.05 with ≥ 20 pairs), `always` (≥ 0.8 with ≥ 20 pairs: render-direct, D3), `on_signal` otherwise. Transitions need two consecutive policy-job runs to agree (hysteresis).
- **Exploration.** ε = 1% of escalation-eligible static fetches per template, and at least one pair per active template per 30 days, are rendered regardless of the test and charged to an `explore` budget (≤ 5% of render volume). This keeps `never` from becoming permanent and feeds K1 (D13).

**Options considered:** (a) render everything (Google's practice, F5); (b) render only on D1's SPA signal; (c) a trained page-level classifier; (d) the priced, per-template posterior with exploration (chosen).

**Why not the others:**
- (a) at our scale is 7.64×10⁹ renders/day: 8.3× the budgeted fleet, ≈ $8.6M/month at B2's unit cost (N1), for a median 10–18% word gain (F6, F9).
- (b) misses pages that are not shells but load main content late (24 of 106 gains were not shells, F9), and it has no budget control.
- (c) needs training (HD-9 forbids it) and drifts silently. Rates per template are explainable and self-correcting.
- (d) uses the site's own history, the scheduler's price and D1's evidence, and its output (`r_i`) is exactly what C2's dispatch rule consumes.

**Evidence class:** E4 (F5, F6), E5 (F9), E5 design
**Invariant:** INV-6 (every render charged to a durable owner); proposed **INV-C5-c** (a render is reserved before it starts and settled after); INV-21 spirit (a policy change cannot silently drop the static baseline: the static observation is always kept).
**Failure mode:** **A site redesign turns a `never` template into a shell.** *Detect:* D1's `empty_suspected_client_rendered` rate for the template jumps; the exploration pair shows material gain. *Recover:* the D1 reason likelihood ratio raises `p_gain` at once, and the posterior flips the template to `on_signal`, then `always`. Served documents are protected meanwhile by D2's head rule (the old rendered copy stays primary).
**Implication for the spec:** C2 publishes Λ_render. D1 publishes the reasons. K2 alarms on render volume ≥ 1.25× budget and on explore spend.
**Outline delta:** REALISES A6-033 ("escalate when cheap content is insufficient, when history shows client rendering, or when the caller explicitly asks, recording the reason") and DI-B2-4.

### D2 — A render is an acquisition observation in its own representation; the content head picks the policy-designated representation, not merely the newest

**Decision:**
- A render commits a `RenderOutcome` as an observation of `(url_key, profile{render_mode = rendered})` through P-OBS, with its client characteristics, browser build, settle state and subresource summary (CT-C5-03). It is immutable (INV-1).
- It is **never** modelled as a derived column of the static observation.
- **Head selection across render modes** (proposed refinement of B3 W1 and 21_D1 §7.7): for content, the primary representation is `rendered` when the host template's policy is `always`, or when the newest static copy is `empty_suspected_client_rendered` and a rendered copy younger than the URL's refresh tier `T_max` exists. Otherwise it is `static`. Within the chosen representation, W1 (newest by `t_fetch`) applies.
- Clocks: `t_fetch` = the navigation response's gateway stamp (for `fulfil_from_obs`, the base observation's); `t_render` = the capture instant. `maxAgeHours` keys on `t_fetch` (B3 W2). The rendered observation records both.

**Options considered:** (a) rendering as a derived column keyed by `H(renderer version, static obs)`; (b) overwrite the static observation; (c) a separate representation, newest-wins across modes; (d) a separate representation with policy-designated primacy (chosen).

**Why not the others:**
- (a) claims a reproducibility it lacks. The same inputs give different DOMs, because of time, randomness and live API data (F8). Two "identical" derivations would disagree, which breaks INV-2's "at most one output per key".
- (b) breaks INV-1.
- (c) lets tomorrow's static refetch of a shell (newest, but empty) displace yesterday's good render. That is a silent quality regression, contrary to INV-8.
- (d) keeps both copies, chooses by policy, and stays explainable.

**Evidence class:** E4 (F8), E5
**Invariant:** INV-1; INV-2 (renders are excluded from it by construction); INV-7 (`t_render` is a registered clock; Y2 §7); INV-11 (a result's text comes from one observation, the primary); proposed **INV-C5-b** (a render is an observation with recorded client characteristics, never a derivation).
**Failure mode:** **A static refetch of a shell becomes the head and the served text goes empty.** *Effect under (d):* none. The head stays on the rendered representation. *Detect:* a K2 counter of `head_mode_flip` events per template.
**Implication for the spec:** B3/E1 must extend the content-head rule (conflict cf2 with 21_D1 §7.7 "newest admissible one"). D1 extracts `rendered_dom` with its normal code.
**Outline delta:** REFINES 14_B3 D1 (render mode in the profile) and W1; CORRECTS 21_D1 §7.7's head rule.

### D3 — Fulfil the navigation from the committed static body when fresh; render-direct yields both observations from one origin request

**Decision:**
- `nav_mode = fulfil_from_obs` when the escalation follows a static observation whose `t_fetch` is ≤ 10 min old. The agent answers the paused navigation with the stored status, the allow-listed headers and the body. No document request reaches the origin.
- Otherwise `nav_mode = fetch`: the navigation goes through the gateway as a `page` request under the grant (render-direct and stale bases).
- In `fetch` mode, the navigation response is also committed as a `static` observation with the same `g` (a different profile, so a different dedup key). D1 extracts both, and a paired record is written for free.

**Options considered:** (a) always re-fetch the document in the browser; (b) always fulfil from the stored body; (c) fulfil when fresh, fetch otherwise (chosen).

**Why not the others:**
- (a) doubles document requests to rendered hosts: +9.17×10⁸ requests/day, charged to exactly the hosts that are heaviest to crawl.
- (b) renders an old document against today's API data and scripts, a cross-time mixture that no clock describes.
- (c) bounds the skew to 10 minutes and records it (`base_obs_id`, `t_fetch` vs `t_render`).

**Evidence class:** E2 (F2: `fulfillRequest`), E5
**Invariant:** INV-6 (no redundant origin load); INV-7 (both clocks recorded).
**Failure mode:** **The stored body carries a nonce-bound CSP or a short-lived token, so scripts fail when replayed.** *Detect:* console errors and `script` failures above the template's norm; a material-gain drop in paired records. *Recover:* the template is marked `nav_fetch_required`; later escalations re-fetch.
**Implication for the spec:** E1 serves payload reads to render nodes in-zone. K2 tracks the fulfil share.
**Outline delta:** new.

### D4 — The browser has no network: every request is intercepted and executed by the owning cell's gateway; the browser's namespace has no route, so misses fail closed

**Decision:**
- `Fetch.enable` with no pattern filter pauses every HTTP(S) request at the request stage. The host agent decides: block (`failRequest`), serve from the zonal cache (`fulfillRequest`), or fetch through the gateway under a `subresource` permit derived from the grant (CT-C5-02) and fulfil with the result.
- Redirects are returned by the gateway as responses. The browser re-requests the `Location`, which is paused again, so the D5 guard and the destination host's budget apply at every hop (F2).
- The browser runs with no route out, no resolver (`MAP * ~NOTFOUND`-style host resolver rules), and DNS prefetch, preconnect, QUIC, WebRTC and service workers disabled. Only the host agent has a socket, and only to the gateway and the zonal cache.
- Same-origin `data:` and `blob:` URLs are local and allowed. `file:`, `chrome:`, `ws:`/`wss:` and anything unknown are refused.

**Options considered:** (a) direct browser egress behind a firewall; (b) a per-context forward proxy (`proxyServer`, F2) pointed at the gateway, with TLS interception; (c) request interception plus a no-route namespace (chosen).

**Why not the others:**
- (a) bypasses the guard, the identity and the per-host counters: the C4 invariants would hold for fetches but not for renders (INV-C4-a).
- (b) the gateway would see CONNECT tunnels, not requests, unless it terminated TLS with a private CA installed in the browser. That is a second TLS stack and a trust anchor to protect, for no gain over (c). 18_C4's probe answer makes the same point ("a CONNECT proxy sees only tunnels").
- (c) makes the gateway the only HTTP client, and its failure mode is a broken page, never an unguarded request.

**Evidence class:** E4 (F2, F3, F5), E2 (18_C4 D5)
**Invariant:** proposed **INV-C5-a**: no byte from a renderer reaches the network except as an intercepted request admitted by the owning cell's gateway; INV-C4-a, INV-C4-c.
**Failure mode:** **A browser feature opens a connection that interception does not see** (a WebSocket, an HTTP/3 attempt). *Effect:* it fails, because there is no route. *Detect:* a firewall drop counter on render nodes (should be > 0 only for these classes) and a page `console_errors` rise. *Drill:* FD-3.
**Implication for the spec:** C4's CT-C4-02 accepts requests from render agents and returns redirects unfollowed for `subresource`. The host agent is part of the C4 trust boundary (REQ-C4-01 extended).
**Outline delta:** REALISES REQ-C4-12; EXTENDS INV-C4-a to renderers.

### D5 — Subresource policy: block by type and list, cache scripts and styles per zone, cap per render, obey robots, charge every request; and size the gateway for it

**Decision:**
- **Blocked always:** image, media, font, ping/beacon, WebSocket, EventSource, manifest, prefetch/prerender, CSP reports, text tracks. **Blocked by list:** a versioned tracker and ad host list (an EasyList-class artefact, PROPOSED), applied to third-party hosts only. **Allowed:** document, sub-frame document, script, stylesheet, XHR, fetch.
- **Zonal cache** for script and stylesheet responses (§4). Data requests (XHR, fetch) and documents are never cached: they are the content.
- **Caps per render:** ≤ 150 network requests and ≤ 8 MiB decoded subresource bytes (grant limits; the gateway enforces). On exhaustion further requests fail with `BlockedByClient`, and the outcome carries `grant_exhausted`.
- **Robots:** subresources under the crawler identity obey the robots verdict of **their** host (F5: "won't render JavaScript from blocked files"). Disallowed ones are failed and counted (`robots_blocked`). Live renders under the user identity follow the user identity's policy (C3).
- **Politeness accounting:**
  - Requests to the page's own registrable domain are charged to the page host's counters in the owning cell (exact, as for fetches).
  - Third-party requests are charged to a per-host **subresource budget**, held by that host's owner cell and leased to other cells' gateways as expiring tokens (the C4 D1 pattern for cross-cell budgets; bounded overshoot). C3 may class a host as `cdn_class` with a high subresource capacity.
- **Gateway sizing:** C4 and B2 add a `subresource_attempts_per_s` row = `render_per_s × net_requests_per_render × (1 − cacheable_share × cache_hit)`. At our measurements that is 4.2–7.2×10⁵/s (N17), plus CPU at a measured per-subresource cost (N18).

**Options considered:** (a) no blocking (archival fidelity, F7); (b) block by type only; (c) type + list + cache + caps (chosen); (d) a page-specific allow-list learned per template (C1 tier).

**Why not the others:**
- (a) adds ≈ 52 image and 11 font requests per page (F10) that change no text, and multiplies bytes.
- (b) leaves 41% third-party requests, mostly analytics, in the path.
- (c) cuts requests by half or more while keeping everything that builds the DOM. Blocking can break pages that wait on a blocked script. The paired records catch that per template, and the template can then get an allow-list entry (d).

**Evidence class:** E5 (F10), E4 (F5, F7)
**Invariant:** INV-6 and A6-023 (every subresource is a logical request charged to a budget); INV-C4-a.
**Failure mode:** **A blocked analytics script gates the app's boot, so the DOM stays empty.** *Detect:* paired record `gain = negative` or `none` with `console_errors` up on a template with shell markers. *Recover:* a per-template allow-list override (versioned, K1-gated).
**Implication for the spec:** C4 sizing changes (conflict cf1). C3 adds `subresource_capacity`. K4 prices the subresource path.
**Outline delta:** REALISES A6-023 ("separate budgets for navigations and subresources"); CORRECTS 18_C4 §1 (gateway load).

### D6 — Isolation is layered: single-use contexts, recycled browsers, an outer sandbox per browser with no route and no secrets, and separate pools

**Decision:**
- **Context:** one per render, disposed at the end (F2). No cookies, storage, service workers or permissions survive (F5's stateless model). Permissions are denied, popups blocked, downloads refused, dialogs dismissed.
- **Browser instance:** the security unit (F3). Up to `B` contexts at once (B ≈ 8–16, so one browser crash costs ≤ 16 renders). Recycled after 50 renders, on RSS above its slot budget, or on any renderer crash. Site Isolation stays on.
- **Outer sandbox per browser:** a microVM (≈ 125 ms boot, ≤ 5 MiB overhead, F4) or a user-space-kernel sandbox, with a read-only image, no credentials, no metadata service, no route (D4) and one socket to the host agent. The Chromium sandbox runs inside it (F3).
- **Pools:** `interactive` (live fetch; reserved capacity; N26), `bulk` (background), `eval` (K1 capture, possibly a managed service, D14). They share no browsers. Tenant-scoped renders (Q-33, C3 tier) run in browsers dedicated to one tenant scope, in their own microVM, never shared with public renders.

**Options considered:** (a) contexts in one long-lived browser per node; (b) a container per browser; (c) a microVM per render; (d) the layered design (chosen).

**Why not the others:**
- (a) one browser-process compromise exposes every concurrent render on the node, and memory leaks accumulate.
- (b) "containers are not a sandbox": one kernel bug escapes (F4).
- (c) is the strongest, but it multiplies boots by 50 and adds per-VM memory to every render. It is worth it only for tenant-scoped renders.
- (d) gives two independent boundaries (Chromium sandbox, then the VM) and an empty blast radius: no secrets, no route.

**Evidence class:** E4 (F2–F4), E4 (F5)
**Invariant:** INV-C5-a; INV-10 (EU live renders run in EU pools); tenant scope never mixes (B3 D1 representation rule).
**Failure mode:** **A renderer exploit escapes the Chromium sandbox.** *Effect:* the attacker holds a VM with no route, no secrets and other contexts of the same browser (≤ 16 public pages). *Detect:* syscall anomaly and VM integrity alarms. *Recover:* kill the VM; quarantine the URL's host template; patch the browser (evergreen builds within 7 days of a security release, REQ-C5-12).
**Implication for the spec:** K3 owns the sandbox policy text. X3 picks the VM technology.
**Outline delta:** CONFIRMS A6-033 ("a BrowserContext is state isolation, not a security boundary"; "separate browser and HTTP pools").

### D7 — Settle on load plus network-almost-idle with a hard cap; never on network idle; no virtual time at C0

**Decision:**
- Background: wait for `load`, then for ≤ 2 requests in flight for 500 ms (network-almost-idle), then capture. Hard cap 10 s from navigation commit. If `load` has not fired by the cap, capture anyway with `settle = deadline`.
- A cheap DOM-stability check (no main-region mutation for 300 ms) may end the wait earlier for templates whose paired history shows no late content (C1 tier).
- Live: `cap = min(10 s, T − elapsed − 0.5 s)`.
- Long-polling, analytics beacons and video heartbeats do not hold the settle point (they are blocked or excluded from the in-flight count).

**Options considered:** (a) network idle (0 in flight for 500 ms); (b) a fixed sleep after `load`; (c) almost-idle with a cap (chosen); (d) virtual time (`setVirtualTimePolicy`, F2) to fast-forward timers.

**Why not the others:**
- (a) never fires on 16% of pages (N9), so it degenerates into the cap; the tooling itself discourages it (F7).
- (b) wastes time on fast pages and is too short on slow ones.
- (c) measured mean 3.46 s with 2/100 pages gaining ≥ 5% text afterwards (N10, N11).
- (d) is experimental and can deadlock pages that wait on real network time. It is kept as a C2-tier experiment, measured on paired records.

**Evidence class:** E4 (F7), E5 (F9)
**Invariant:** INV-8 (`settle` is recorded, so a deadline capture is disclosed, never silent).
**Failure mode:** **A page renders content only after 15 s.** *Effect:* captured at the cap with `settle = deadline`; the paired record shows the gap. *Recover:* a template-level cap override up to 20 s, charged to the template, if `p_gain × V` justifies it.
**Implication for the spec:** proposed `render_service_s` = 3.5 s for planning (F9), with provisioning at 6 s until K2 measures in-fleet.
**Outline delta:** CONFIRMS A6-033 ("bounded completion (not network-idle) with a truncation flag").

### D8 — Resource caps and recycling: the browser, not the page, is the cap unit; every cap ends in a typed outcome

**Decision:**
- Per browser cgroup: `memory.max` = B × 0.6 GiB + 1 GiB overhead; `cpu.max` = B × 0.3 vCPU with burst (F4). The OOM killer then kills one browser, never the agent.
- Per renderer process: V8 old-space limit 1 GiB. Per page: DOM capture refused above 300,000 nodes (`dom_cap_truncated`, capturing the first 300,000 in document order).
- Per render: the 10 s settle cap (D7) plus a 15 s **absolute** kill timer from slot assignment; 150 requests and 8 MiB subresource bytes (D5); the 16 MiB HTML cap and decoded-byte guards from C4 for the document (18_C4 D8).
- Hang detection: no CDP response for 5 s → the context is abandoned, and the browser is recycled after its other renders finish or within 15 s.
- Every cap produces an outcome class (§4) and a K2 counter.

**Options considered:** (a) per-context limits only (not enforceable by the OS); (b) per-browser cgroups plus per-render timers (chosen); (c) one browser per render (memory-prohibitive: + a browser process per render).

**Why not the others:** (a) cannot stop a runaway renderer from starving its neighbours. (c) roughly doubles memory per render. (b) is enforceable and bounds the blast radius to one browser.

**Evidence class:** E4 (F2, F4), E5
**Invariant:** INV-8; INV-6 (a capped render is still charged its actual seconds).
**Failure mode:** **A memory leak grows a long-lived browser until it OOMs mid-render**. *Effect:* ≤ B renders fail with `crashed(browser_oom)`; they are retried once on a fresh browser; recycling at 50 renders keeps the leak bounded.
**Implication for the spec:** X3 picks the cgroup layout. K2 alarms on crash rate per browser build.
**Outline delta:** *(omitted from the public edition)*

### D9 — Capture the DOM (flattened) plus a layout sidecar and rendered links; screenshots sampled; no script or full-resource archive

**Decision:**
- **Always:** the serialised DOM, built from `DOMSnapshot` so that shadow DOM is flattened and same-origin iframes are inlined (F2; Google flattens too, F5), as `source_format = rendered_dom`; the layout sidecar (§4); the counts in CT-C5-03.
- **Links:** D1 extracts outlinks from the rendered DOM as it does for any payload, tagged `link_rendered` for C1 (15_C1). C5 reports the rendered-vs-raw link delta per template (CT-C5-05).
- **Screenshots:** viewport JPEG for 0.1% of renders (debugging, drift), full-page for every K1 gold item and every `challenge(fingerprint)` triage sample. Not stored with the observation payload: in a separate, shorter-retention evidence store (30 days).
- **Never at C0:** the page's scripts and subresource bodies (a WARC-style archive), MHTML, video.

**Options considered:** (a) text only; (b) DOM only; (c) DOM + layout + sampled screenshots (chosen); (d) DOM + full-page screenshot always; (e) a full archive (scripts and resources) for replay.

**Why not the others:**
- (a) throws away the structure D1's sections, tables and code rules need, and breaks span locators (21_D1 D1).
- (b) loses true visibility, which D1 approximates from inline styles only.
- (d) costs ≈ 54 PB over the history (N22), 4.6× the DOM, for a signal D1 cannot consume at C0.
- (e) is the archive's objective, not ours (F8): it stores 44%-of-bytes JavaScript to make pages replayable.

**Evidence class:** E4 (F2, F5, F8), E5 (F9 sizes)
**Invariant:** INV-1 (the DOM is the payload); INV-5 (span locators resolve to the rendered observation).
**Failure mode:** **The experimental snapshot API changes format in a browser upgrade.** *Detect:* the K1 shadow diff on a fixed render corpus at every browser release (D13). *Recover:* pin the previous build in the canary pool; the capture serialiser is versioned (`render_profile_version`).
**Implication for the spec:** E1 adds `rendered_dom` payloads at ≈ 71 KB mean (N20, answering OQ-E1-3). B2 adds a render payload row.
**Outline delta:** EXTENDS 21_D1 (input format `rendered_dom` with a layout sidecar).

### D10 — Fleet shape: zone-local render pools beside their cells, queues per pool with a maximum queue age, autoscaled on queue depth

**Decision:**
- Render nodes are grouped per zone. A render item is routed to a node in the **same zone** as the cell that owns the URL's vbucket (CT-C4-07), because all subresource bytes flow gateway → render node. Cross-zone placement would cost ≈ $223k/month at B2's bytes (N23). On vbucket reassignment across zones, in-flight renders finish where they are and new ones follow the owner.
- Three pools: `interactive` (reserved, ≈ 6 nodes at N26, N+1 per zone), `bulk` (≈ 115 nodes at N14, or B2's 166 until measured), `eval` (small or managed).
- Queues per pool and zone, strict priority interactive > bulk > eval. Every item has a `deadline`; expired items are dropped and their reservation released (A6-107 "maximum queue age for expiring work").
- Autoscale bulk on queue age and Λ_render. When the bulk queue age exceeds 10 minutes, C5 reports saturation (CT-C5-07), and C2 raises Λ_render: **backpressure by price**, not by unbounded queues.
- Warm browsers: each slot keeps a booted browser with zero contexts, so a render pays context creation only.

**Options considered:** (a) one global pool; (b) a pool per cell; (c) zone pools with cell affinity (chosen).

**Why not the others:** (a) pays cross-zone transfer on most renders. (b) fragments capacity into 15 pools that cannot absorb a cell's burst. (c) keeps bytes in-zone with three large pools.

**Evidence class:** E4 (F12), E5
**Invariant:** INV-6 (shedding is by price and deadline, never silent loss); INV-10 (EU pools in the EU).
**Failure mode:** **A browser-heavy news event floods one zone's bulk queue.** *Detect:* queue age per zone; CT-C5-07. *Recover:* Λ_render rises, low-value escalations stop; the interactive pool is untouched; renders older than their deadline are dropped and their static observations remain served.
**Implication for the spec:** C2 consumes CT-C5-07. K4 prices nodes by zone.
**Outline delta:** REALISES A6-011 ("isolated browser/GPU pools") at the design point.

### D11 — Anti-bot posture: identify honestly, sign everything, detect challenges and payment demands, back off, never evade, never interact

**Decision:**
- **Identity:** the script-visible user agent (`navigator.userAgent`, client hints) equals the wire user agent the gateway attaches: a browser engine string plus the crawler token, Googlebot-style (F5), e.g. `… Chrome/<ver> … (compatible; <CrawlerBot>/1.0; +<url>)`. Live renders use the user-fetch identity. Every request, including subresources, is signed at the gateway (18_C4 D4).
- **Never:** stealth patches, `navigator.webdriver` overrides (F11 says it is the cooperative signal), fingerprint randomisation, residential or rotating proxies, CAPTCHA solving, login, form submission, clicking consent dialogs, scrolling-as-a-user (F13; 18_C4 F1).
- **Detect:** `cf-mitigated: challenge` on any response (F11); interstitial fingerprints from a versioned list; HTTP 402; a 403 burst. The render outcome is `challenge(kind)` or `payment_required_402`.
- **Respond:** a C3 signal (`403_burst`/challenge per host and CDN), a D3 "never evict" mark (23_D3), and K3 outreach using the signature verification artefacts. A challenged host template gets `render_policy = never` until a non-challenged static fetch succeeds. Rendering is never the retry path for a challenge.
- **Consent walls:** no clicks. The DOM is captured as is; D1 handles `consent_wall` (most CMP overlays sit on top of content that is present in the DOM).

**Options considered:** (a) stealth rendering to maximise coverage; (b) render as a plain browser user agent; (c) honest identity, detection and back-off (chosen).

**Why not the others:**
- (a) contradicts Exa's documented posture (F13), defeats Web Bot Auth verification (F11), and is evasion (18_C4 D11).
- (b) is cloaking from the site's side: the site sees a "user", while the signature says "crawler". Inconsistent identity is worse than either.
- (c) is consistent with HD-11, verifiable, and keeps the render budget off pages it cannot fix.

**Evidence class:** E2 (F13), E4 (F5, F11)
**Invariant:** INV-C4-b (the identity on the wire is the approved one), extended: proposed **INV-C5-d** (the script-visible identity equals the wire identity; no render runs to work around a challenge or payment demand).
**Failure mode:** **A CDN begins challenging all renders but not static fetches** (it fingerprints the headless browser). *Detect:* challenge rate on renders ≫ on static fetches for the same hosts. *Recover:* stop escalation for that CDN's hosts (template policy `never`); serve static extractions; K3 contacts the CDN with the signed identity. Do not change the fingerprint.
**Implication for the spec:** C4 adds `cf-mitigated` to the header allow-list and the 402 outcome class (cf3). K3 writes the posture text and the 402 policy (q-candidate).
**Outline delta:** EXTENDS 18_C4 D4/D11 to the renderer; CONFIRMS the public crawl posting's "anti-bot measures" (A5) as detection and back-off, not evasion.

### D12 — Live rendering (C6 interface): deadline-aware escalation, render-direct for `always` templates, and a reserved interactive pool

**Decision:**
- C5 publishes per pool and zone `service_p50` and `service_p75` and free slots (CT-C5-07).
- C6 escalates after a static live fetch only if `remaining ≥ p75_service(interactive) + 0.5 s` and a slot is free. Otherwise it returns the static extraction with `LIVE_RENDER_SKIPPED` (20_C6). This replaces 20_C6's PROPOSED `render_p50` = 6 s with the measured p75 (≈ 4 s, N10).
- For `always` templates C6 renders directly, saving one round trip.
- The live render's observation is written back under C6's rules (20_C6; B3 D7), on the user-fetch representation with `render_mode = rendered`.
- The interactive pool is never borrowed by bulk work. Bulk may borrow idle interactive slots only for items with a deadline ≤ 15 s and is preempted (killed and requeued) when a live item arrives.

**Options considered:** (a) live always static; (b) live renders through the bulk queue; (c) a reserved pool with a deadline gate (chosen).

**Why not the others:** (a) breaks the "JS-rendered pages automatically" contract (F13). (b) puts a 10 s deadline behind a minutes-long queue. (c) costs ≈ 6 nodes.

**Evidence class:** E2 (F13; 20_C6), E5
**Invariant:** INV-8 (a skipped render is disclosed); INV-10 (EU live renders in EU pools).
**Failure mode:** **The interactive pool saturates under a tenant's burst.** *Detect:* free slots = 0, queue age > 1 s. *Recover:* C6's per-tenant quotas (20_C6) shed first; skipped renders carry the notice.
**Implication for the spec:** C6 consumes CT-C5-07. J1 meters live renders as part of the live fetch (no separate price in `compat`).
**Outline delta:** REFINES 20_C6's render escalation rule.

### D13 — Evaluation interplay: paired samples are the classifier's ground truth, render-profile changes are gated, and gold capture is a C5 mode

**Decision:**
- **Paired records** (CT-C5-05) come from exploration (D1), render-direct (D3) and D3's sample re-fetches. D1 computes the gain with its own projections (main-text characters, projection hash, links, structured data), so the gain metric is the extraction metric.
- **K1 slices** for render: per layout type × host class × render mode, with negative controls: SPA shells must be empty statically and non-empty rendered; challenge pages must yield `challenge`, never content (21_D1 NC-1); nonce-perturbed static copies served through `fulfil_from_obs` must surface the nonce in the rendered extraction.
- **Gated changes:** a new browser build, `render_profile_version`, blocklist or settle policy runs first in a canary pool on a fixed URL corpus (≈ 10,000 URLs) and a live shadow sample. It ships only if the per-slice extraction metrics do not regress beyond the K1 threshold and the render failure rate does not rise.
- **Gold capture mode:** K1 requests `capture = {dom, screenshot_full}` in the `eval` pool for its WebCode-style gold (21_D1 D9 (b); F13).

**Options considered:** (a) evaluate rendering by render success rate only; (b) a separate render-quality metric; (c) extraction metrics on paired samples (chosen).

**Why not the others:** (a) a render that succeeds and adds only chrome is a cost, not a gain. (b) creates a second definition of "better" that can disagree with D1's. (c) measures what the index receives.

**Evidence class:** E1 (F13 method), E4 (F6), E5
**Invariant:** INV-2 holds for D1's extraction of either representation; INV-3 (render policy versions are recorded per observation, so evaluations can be sliced by them).
**Failure mode:** **A browser upgrade changes the flattened DOM and silently shifts D1's sections.** *Detect:* the canary corpus diff. *Recover:* hold the build; fix the serialiser.
**Implication for the spec:** K1 owns execution. D1 owns the metric definitions. C5 owns the canary pool.
**Outline delta:** answers the ledger row's "interplay with the extraction-quality evaluation (D1, K1)".

### D14 — Build the bulk fleet, buy or build the eval pool, start v0 on a managed or single-node browser

**Decision:**
- Design point: a self-run fleet (≈ $0.022 per in-use context-hour, N25) for bulk and interactive.
- Eval pool: either a small self-run pool or a managed browser service, because gold capture is low-volume and Exa itself uses a managed browser for this (F13).
- v0: one render node, or a managed service (≈ $156/month at v0's 2.14 mean contexts, N24). The interception, grant, outcome, policy and isolation contracts stay the same, because the gateway is still the only HTTP client.

**Options considered:** (a) managed everywhere; (b) self-run everywhere; (c) split by volume (chosen).

**Why not the others:** (a) ≈ $4.65M/month at the design point, 4.5× self-run (N24), and a managed browser's egress would bypass our gateway unless it supports full request interception back to us. (b) is fine but spends ops effort on a tiny eval pool.

**Evidence class:** E4 (F12), E5
**Invariant:** INV-C5-a must hold for any managed option. A provider that cannot route every request through our gateway is acceptable only for K1 gold capture of already-public pages, under the eval identity.
**Failure mode:** **A managed provider changes egress behaviour.** *Effect:* contained to eval; K1 gold is regenerated.
**Implication for the spec:** X3 chooses providers. K4 prices both paths.
**Outline delta:** EXTENDS A6-040 ("self-managed vs managed browsers").

---

## 7. Deep dives (mechanism → invariant → decision)

### 7.1 Why the render decision is a price, not a classifier threshold

*Mechanism.* Three scarce resources bind independently: a class's fetch envelope, a host's politeness capacity, and the render fleet (16_C2 D3). A fixed "render if score > 0.7" threshold ignores the fleet's actual load. When demand rises, either the queue grows without bound or renders are dropped arbitrarily. A shadow price Λ_render on browser-seconds turns the threshold into the marginal value of a render-second. C2 raises Λ when the queue ages and lowers it when slots are idle, so the fleet always spends its seconds on the highest `p_gain × V` pages.

*Invariant.* INV-6: every render is charged. The 12% budget is conserved by the price (REQ-B2-07's alarm is the backstop).

*Decision.* D1, D10. The classifier's job shrinks to estimating `p_gain` honestly, which per-template counting does well.

### 7.2 Why a render is not a derived column

*Mechanism.* The derivation model (INV-2) requires that the same definition applied to the same inputs gives the same output, so artifacts can be keyed and reused. A browser run reads the clock, `Math.random`, cookies (none for us), the viewport and live API responses (F8). Two renders a minute apart of the same base document can differ. Keying them as one artifact would make the second either a silent duplicate or a conflicting output.

*Invariant.* INV-1 for renders; INV-2 for D1's extraction of a render (deterministic given the rendered DOM).

*Decision.* D2. The non-determinism is captured once, at acquisition, and everything downstream is deterministic again.

### 7.3 The subresource multiplier

*Mechanism.* A crawler's politeness and capacity models count documents. A browser turns one document into ≈ 93 network requests to ≈ 21 hosts (F10). At 10,615 renders/s that is 6–9× the page attempt rate, and the extra load is concentrated on CDNs and third-party script hosts that every cell touches.

*Invariant.* A6-023 / INV-6: every logical request is charged to a budget; INV-C4-a: every request passes a gateway.

*Decision.* D5: block what cannot change text, cache what is shared and immutable, cap per render, lease budgets for third-party hosts, and size the gateway for the subresource rate.

### 7.4 Fail-closed networking

*Mechanism.* Interception is an allow path. Anything that bypasses it (a protocol the interceptor does not cover, a bug) would be a direct connection if the browser had a route. With no route and no resolver, the bypass becomes a failed request. The security property then depends on the network configuration, which is simple and testable, rather than on the interceptor's completeness, which is not.

*Invariant.* INV-C5-a; INV-C4-c (every connected address validated: only the gateway connects).

*Decision.* D4, D6.

### 7.5 Settle: buying the last 2% of text

*Mechanism.* After `load` and network-almost-idle, innerText grew ≥ 5% on 2 of 100 pages (N11), while waiting for full network idle failed on 16% (N9) and would push the mean towards the cap. Each extra second of settle on every render costs 10,615 context-seconds per second, ≈ 28 nodes (10,615 × 1.5 ÷ 576).

*Invariant.* INV-8: deadline captures are flagged.

*Decision.* D7, with per-template overrides when paired history proves late content.

---

## 8. Trade-offs and alternatives (by mechanism)

| Mechanism | Alternatives compared | Chosen and why | Exa (labelled) |
|---|---|---|---|
| When to render | everything · SPA signal only · trained classifier · priced per-template posterior | priced posterior with exploration (D1): budgeted, explainable, no training (HD-9) | **UNKNOWN** (04_A4); contract says "JavaScript-rendered pages … automatically" (**DOCUMENTED**, F13) |
| What a render is | derived column · overwrite · separate representation | separate representation, policy-designated head (D2) | **UNKNOWN** |
| Navigation | re-fetch · fulfil from stored · fulfil when fresh | fulfil when ≤ 10 min, else fetch; render-direct writes both (D3) | **UNKNOWN** |
| Browser networking | direct + firewall · forward proxy with TLS interception · request interception + no route | interception + no route (D4) | **UNKNOWN**; posting names CDP (**E3**, A5) |
| Subresources | none blocked · type blocking · type + list + cache + caps | type + list + zonal cache + caps (D5) | **UNKNOWN** |
| Isolation | shared browser · container · microVM per render · layered | layered; microVM per browser, per render only for tenant scope (D6) | **UNKNOWN** |
| Settle | network idle · fixed sleep · almost-idle + cap · virtual time | almost-idle + 10 s cap (D7) | **UNKNOWN** |
| Capture | text · DOM · DOM + layout + sampled screenshots · always screenshots · archive | DOM + layout + sampled screenshots (D9) | eval gold uses screenshots + DOM + a multimodal model (**DISCLOSED**, 2026-03-23, F13) |
| Anti-bot | stealth · plain browser UA · honest identity + back-off | honest identity, signed, detect and back off (D11) | "does not attempt to bypass logins, paywalls, or CAPTCHAs" (**DOCUMENTED**, 2026-11-13, F13) |
| Build vs buy | managed · self-run · split | self-run bulk; managed or small eval; v0 either (D14) | managed cloud browser for eval gold (**DISCLOSED**, F13); production unknown |
| Tooling (Q-7, compared only) | CDP directly · a high-level automation library · WebDriver BiDi | protocol-level control of interception and contexts; X3 picks the library | posting names TypeScript, Playwright, CDP (**E3**) |

---

## 9. Invariants upheld

- **INV-1:** every render is one immutable observation with its profile, browser build and settle state (D2, D9).
- **INV-2:** D1's extraction of a rendered DOM is a normal derivation; the render itself is outside INV-2 by construction (D2).
- **INV-4:** suppressed URLs are refused before a browser starts (`policy_refused(suppressed)`), and rendered observations are purged like any other.
- **INV-6:** every render reserves browser-seconds against a class, tenant or eval owner before it starts, and every subresource is charged to a host budget (D1, D5, CT-C5-06).
- **INV-7:** `t_fetch` and `t_render` are both recorded; freshness keys on `t_fetch` (D2).
- **INV-8:** deadline captures, skipped live renders, challenges, caps and crashes are typed outcomes, never silent (D7, D8, D11, D12).
- **INV-10:** EU live renders run in EU pools and egress through EU gateways (D6, D10).
- **INV-11:** a result's text comes from the one primary representation's observation (D2).
- **INV-16:** `RenderRequest` is idempotent on `request_id`; the outcome dedup key is `(url_key, profile, g)`.
- **INV-C4-a/b/c:** extended to renderers (D4, D11).
- **Proposed INV-C5-a:** no renderer byte reaches the network except as an intercepted request admitted by the owning cell's gateway; any other path fails closed.
- **Proposed INV-C5-b:** a render is an acquisition observation with recorded client characteristics, never a derived artifact.
- **Proposed INV-C5-c:** a render is reserved against an owner's browser-second budget before it starts and settled after, and the render volume is controlled by Λ_render.
- **Proposed INV-C5-d:** the script-visible identity equals the wire identity, and no render runs to work around a challenge or payment demand.

---

## 10. Failure modes and drills

| # | Inject | Detect | Recover | Invariant |
|---|---|---|---|---|
| FD-1 | A memory-leaking page set (a leak fixture) on one template | browser RSS per slot; `crashed(browser_oom)` rate | cgroup OOM kills one browser; recycle at 50 renders; template cap override | INV-8, INV-6 |
| FD-2 | A page that never settles (infinite XHR polling, long-poll, heartbeat) | `settle = deadline` share per template | 10 s cap; heartbeats excluded from the in-flight count | INV-8 |
| FD-3 | Fixtures that try WebSocket, WebRTC, `fetch('http://10.0.0.5')`, `http://169.254.169.254`, a 302 to `127.0.0.1`, DNS prefetch | gateway `guard_refused`; firewall drop counter on render nodes; zero packets to private space | none needed (a test) | INV-C5-a, INV-C4-c |
| FD-4 | A renderer exploit simulation: a process in the browser VM tries to open sockets and read host files | VM syscall audit; no route; no secrets present | kill the VM; quarantine the template | INV-C5-a |
| FD-5 | A CDN challenges every render (`cf-mitigated: challenge`) | challenge rate per CDN, renders vs static | template policy `never`; C3 back-off; K3 outreach; no fingerprint change | INV-C5-d |
| FD-6 | Λ_render too low: escalations flood the bulk queue | render volume > 1.25× budget; queue age | C2 raises Λ_render; expired items dropped with reservations released | INV-C5-c |
| FD-7 | A blocklist update breaks a framework's boot | paired gain drops to `none`/`negative` on affected templates | canary gate; per-template allow-list; roll back the list version | INV-8 |
| FD-8 | A browser build changes DOM serialisation | canary corpus diff in D1 sections | hold the build in canary | INV-2 (downstream) |
| FD-9 | One zone's render pool lost | queue age in that zone; CT-C5-07 shed state | bulk pauses there (static observations still served); interactive fails over within the region to another zone at cross-zone cost | INV-10, INV-6 |
| FD-10 | The static refetch of an `always` template returns a shell | `head_mode_flip` counter | D2 keeps the rendered head; next render refreshes it | INV-8, INV-11 |
| FD-11 | Live render deadline pressure (T = 3 s) | `LIVE_RENDER_SKIPPED` rate | static extraction with notice | INV-8 |

---

## 11. Evolution (v0 → design point → 10×)

- **v0** (B2 v0: 30,857 renders/day ≈ 0.36/s; 2.14 mean contexts).
  - One render node, or a managed browser for bulk (D14). The host agent, interception, grant, outcome enum, policy table and fail-closed network are already in place, because they are safety properties.
  - D1 signal plus a static `on_signal` policy (no posteriors yet). Exploration at 5% to build the first paired set.
  - No zonal cache. Screenshots only for eval.
- **Mid** (≈ 9.6×10⁶ renders/day, ≈ 111/s, ≈ 670 contexts). Two zones, posteriors live, Λ_render from C2, the subresource cache, the interactive pool.
- **Design point** (9.17×10⁸/day). ≈ 115–166 bulk nodes over three zones, ≈ 6 interactive, an eval pool; leased third-party subresource budgets; the canary pool.
- **10×** (≈ 10⁵ renders/s).
  - Λ_render keeps the fraction honest, so the fleet grows only with fetches.
  - Per-template DOM-stability early exit and virtual time (if measured safe) cut service time.
  - Subresource caching moves toward a shared, content-addressed script store across zones.
  - What does **not** change: static-first, renders as observations, the gateway as the only HTTP client, and honest identity.

---

## Reference product (non-normative)

> **Reference product** (public sources, dated; non-normative comparison, Q-5):
> - **DOCUMENTED** (Exa Contents quickstart, retrieved 2026-11-29): Contents handles "JavaScript-rendered pages, PDFs, and complex layouts automatically".
> - **DISCLOSED** (WebCode blog, 2026-03-23): eval gold is rendered in a managed cloud browser, screenshotted end to end and read with the DOM by a multimodal model.
> - **DOCUMENTED** (crawler.exa.ai, 2026-11-13): no bypassing logins, paywalls or CAPTCHAs; no forms.
> - **E3** (public crawl posting, A5): "dynamic content, JavaScript rendering, and anti-bot measures"; Playwright and CDP named.
> - **UNKNOWN** (04_A4): the render classifier, fleet, isolation and settle policy.

---

## Open questions

1. **Gateway sizing for subresources (cf1).** C4's 15 nodes count page attempts only. At 4.2–9.9×10⁵ subresource attempts/s (N17) the gateway needs a new worksheet row and a measured per-subresource CPU cost. *Hedge:* C4 provisions for 5×10⁵/s at 4 ms each (≈ 2,000 vCPU, ≈ 11 nodes) until K2 measures. X2 reconciles with 18_C4.
2. **Content-head rule across render modes (cf2).** D2's policy-designated primary contradicts 21_D1 §7.7's "newest admissible one". *Hedge:* D2's rule; B3/E1 own the head CAS. X2 rules.
3. **HTTP 402 and pay-per-crawl (q-candidate).** Do we ever pay for access, or treat 402 as a refusal? *Hedge:* a typed outcome and a refusal; K3 rules on any payment.
4. **Render bytes.** Measured transfer per render (median 1.4 MB, mean 2.3 MB, N19) is above B2's 800 KB, on a large-site sample. If it holds after blocking and caching, render inbound bytes could exceed static fetch bytes. *Hedge:* keep B2's row; K2 measures in-fleet first (REQ-C5-20).
5. **C3 absent.** Assumed: robots verdicts per subresource host and identity, a `subresource_capacity` per host, and a `cdn_class`. X2 reconciles with 17_C3.
6. **Layout sidecar size and D1's use of it.** Not measured. *Hedge:* capture it at C0 behind a flag; D1 consumes it for visibility when present.
7. **Live render share.** N26 assumes 15% of live fetches render; 20_C6 assumes 12% (`live_render_fraction`). Both are hypothetical. K2 measures.
8. **Ledger scale.** The row text has no numeric design point; this note designs for B2's 9.17×10⁸ renders/day.
9. **Measurement representativeness.** F9/F10 are 106 pages from large sites, on a laptop. K2 must re-measure service time, memory, CPU, bytes and request counts on the real corpus mix (REQ-C5-20) before `assumptions.csv` changes are accepted as more than E5.
10. **Tenant-scoped renders (Q-33, C3 tier).** Per-tenant microVMs are proposed; the credential custody for authenticated renders is deferred with C4 OQ 8.

## Spec requirements emitted

1. **REQ-C5-01 (MUST)** Every background URL is fetched statically before any render, except host templates with `render_policy = always`, whose render-direct navigation is also committed as the static observation. *Acceptance:* a trace audit shows no render without a static observation of the same `g` or an older one.
2. **REQ-C5-02 (MUST)** Escalation applies the hard refusals (challenge, 402, non-200, `noindex`, suppression, robots, `empty_legitimate`) before any browser starts, and records `policy_refused(reason)`. *Acceptance:* a fixture per refusal yields no browser session.
3. **REQ-C5-03 (MUST)** Escalation renders iff `p_gain × V_i ≥ Λ_render × E[service_s]`, with `p_gain` from the host-template posterior (CT-C5-04) adjusted by D1 reasons, and records the inputs in CT-C5-01 `reason`. *Acceptance:* a replay of logged decisions reproduces them; render volume tracks the budget within ±10% under a Λ step test.
4. **REQ-C5-04 (MUST)** Exploration renders ≥ 1 paired sample per active host template per 30 days and ε = 1% of eligible fetches, within ≤ 5% of render volume. *Acceptance:* a coverage report of paired records per template.
5. **REQ-C5-05 (MUST)** A render is committed through P-OBS as one observation of `(url_key, profile{render_mode = rendered}, g)` with `t_fetch`, `t_render`, `render_profile` and `settle` (CT-C5-03). It is never stored as a derived artifact. *Acceptance:* schema validation; a duplicate-render test produces two observations with distinct `g` and no INV-2 artifact.
6. **REQ-C5-06 (MUST)** The content head selects the rendered representation when the template policy is `always` or the newest static copy is `empty_suspected_client_rendered` and a rendered copy within `T_max` exists. *Acceptance:* FD-10 passes (pending X2, cf2).
7. **REQ-C5-07 (SHOULD)** Escalations following a static observation ≤ 10 min old fulfil the navigation from the stored body. *Acceptance:* the gateway attempt log shows no document request for such renders.
8. **REQ-C5-08 (MUST)** Every renderer HTTP(S) request is intercepted and executed by the owning cell's gateway under a `subresource` permit derived from a `RenderGrant`, or served from the zonal cache, or failed. *Acceptance:* every network request of a fixture render appears in CT-C4-06 or the cache log; REQ-C4-12 test.
9. **REQ-C5-09 (MUST)** Browsers run with no network route and no usable resolver; WebSocket, WebRTC, QUIC, DNS prefetch and service workers are disabled. *Acceptance:* FD-3; the render-node firewall log shows only drops.
10. **REQ-C5-10 (MUST)** Subresource policy: block image, media, font, ping, beacon, WebSocket, EventSource, prefetch, CSP reports and listed third-party tracker hosts; cache only script and stylesheet responses without cookies or private caching; cap 150 requests and 8 MiB per render. *Acceptance:* a fixture page shows each class handled; `grant_exhausted` on an over-cap fixture.
11. **REQ-C5-11 (MUST)** Subresources under the crawler identity obey their own host's robots verdict and are charged to host budgets (same-site to the page host; third-party to leased subresource budgets). *Acceptance:* a robots-disallowed script fixture is not fetched and is counted; per-host counters include subresources.
12. **REQ-C5-12 (MUST)** Isolation: one context per render, disposed after; browsers recycled after ≤ 50 renders or on crash or RSS breach; each browser inside an outer sandbox (microVM or user-space kernel) with no credentials and no metadata access; browser builds updated within 7 days of a security release. *Acceptance:* a config audit; FD-4.
13. **REQ-C5-13 (MUST)** Pools `interactive`, `bulk` and `eval` share no browser; tenant-scoped renders run in browsers dedicated to that scope. *Acceptance:* a placement audit; a cross-tenant leakage test.
14. **REQ-C5-14 (MUST)** Settle at `load` + network-almost-idle (≤ 2 in flight for 500 ms) with a 10 s cap (live: `min(10 s, T − elapsed − 0.5 s)`), recording `settle`. *Acceptance:* FD-2; the settle distribution is exported.
15. **REQ-C5-15 (MUST)** Per-browser cgroup memory and CPU limits, a 15 s absolute kill timer per render, a 300,000-node DOM cap, and dialog auto-dismissal; every cap yields a typed outcome. *Acceptance:* FD-1 and cap fixtures.
16. **REQ-C5-16 (MUST)** Capture the flattened DOM (shadow DOM flattened, same-origin frames inlined) as `rendered_dom`; screenshots only for ≤ 0.1% samples, K1 gold and challenge triage, in a 30-day evidence store. *Acceptance:* a shadow-DOM fixture's content appears in D1's extraction; screenshot volume ≤ the sample rate.
17. **REQ-C5-17 (MUST)** The script-visible user agent equals the wire identity's user agent; `navigator.webdriver` is not altered; no stealth, proxy rotation, CAPTCHA solving, form submission or consent clicking. *Acceptance:* a fixture page echoes `navigator.userAgent` and `navigator.webdriver` into the captured DOM; config audit.
18. **REQ-C5-18 (MUST)** `cf-mitigated: challenge`, interstitial fingerprints and HTTP 402 yield `challenge(kind)` / `payment_required_402`, a C3 signal, and template policy `never` until a clean static fetch; they never trigger escalation. *Acceptance:* FD-5; a 402 fixture.
19. **REQ-C5-19 (MUST)** Every render reserves browser-seconds against its owner before start and settles after; expired queue items are dropped and released. *Acceptance:* a concurrent-overspend test on a class budget (REQ-A6-09 pattern); FD-6.
20. **REQ-C5-20 (MUST)** K2 measures per pool and zone: service time distribution, memory and CPU per context, network requests and bytes per render, cache hit rate, settle outcomes, crash and challenge rates; the B2 worksheet rows `render_service_s`, `render_ctx_mem_gib`, `render_ctx_vcpu`, `render_extra_bytes` and the new `render_net_requests` are updated from them. *Acceptance:* a dashboard; worksheet rows cite the measurements at X1.
21. **REQ-C5-21 (MUST)** Render items are placed in the same zone as the owning cell; cross-zone renders are counted and alarmed above 2%. *Acceptance:* a placement metric.
22. **REQ-C5-22 (MUST)** C5 publishes CT-C5-07 every 5 s and CT-C5-04's render share for C2; live escalation requires `remaining ≥ p75_service(interactive) + 0.5 s`, else `LIVE_RENDER_SKIPPED`. *Acceptance:* a deadline test (FD-11).
23. **REQ-C5-23 (MUST)** Browser builds, `render_profile_version`, blocklists and settle policies ship only after the canary corpus and shadow sample pass K1's per-slice gates, including the SPA, challenge and nonce negative controls. *Acceptance:* a release record per change with the gate result.
24. **REQ-C5-24 (MUST, v0)** v0 runs the same interception path, grant, outcome enum, fail-closed network and isolation on one node or a provider that routes every request back through our gateway. *Acceptance:* the X4 v0 stage runs REQ-C5-08, 09, 12 and 17 tests.

## Register deltas

### Sources (title · kind · domain · E-class · published · retrieved · URL · status)
- s1 · Chrome Headless mode · vendor docs · rendering · E4 · updated 2024-10-21 · 2026-11-29T23:48:34Z · https://developer.chrome.com/docs/chromium/headless · read
- s2 · Chrome DevTools Protocol definition (browser_protocol.json, 1.3) · vendor protocol · rendering · E4 · rolling · 2026-11-29T23:48:57Z · https://raw.githubusercontent.com/ChromeDevTools/devtools-protocol/master/json/browser_protocol.json · read (Fetch, Target, Page, DOMSnapshot, Emulation, Network)
- s3 · Chromium process model and Site Isolation · design doc · rendering/security · E4 · HEAD · 2026-11-29T23:48:34Z · https://chromium.googlesource.com/chromium/src/+/HEAD/docs/process_model_and_site_isolation.md · read
- s4 · Chromium Linux sandbox README · design doc · security · E4 · HEAD · 2026-11-29T23:48:34Z · https://chromium.googlesource.com/chromium/src/+/HEAD/sandbox/linux/README.md · read
- s5 · gVisor README · OSS docs · security · E4 · rolling · 2026-11-29T23:59:09Z · https://raw.githubusercontent.com/google/gvisor/master/README.md · read
- s6 · Firecracker SPECIFICATION.md · OSS docs · security · E4 · rolling · 2026-11-29T23:59:09Z · https://raw.githubusercontent.com/firecracker-microvm/firecracker/main/SPECIFICATION.md · read
- s7 · Linux cgroup v2 admin guide · kernel docs · resource control · E4 · rolling · 2026-11-29T23:59:09Z · https://raw.githubusercontent.com/torvalds/linux/master/Documentation/admin-guide/cgroup-v2.rst · read (memory.max, cpu.max)
- s8 · Google: JavaScript SEO basics · comparable-product docs · rendering · E4 · updated 2026-03-04 · 2026-11-29T23:48:34Z · https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics · read
- s9 · Google: Fix Search-related JavaScript problems · comparable-product docs · rendering · E4 · updated 2025-12-18 · 2026-11-29T23:49:25Z · https://developers.google.com/search/docs/crawling-indexing/javascript/fix-search-javascript · read
- s10 · Google: Fix lazy-loaded content · comparable-product docs · rendering · E4 · updated 2025-12-10 · 2026-11-29T23:49:25Z · https://developers.google.com/search/docs/crawling-indexing/javascript/lazy-loading · read
- s11 · Google: Dynamic rendering as a workaround · comparable-product docs · rendering · E4 · updated 2025-12-10 · 2026-11-29T23:48:34Z · https://developers.google.com/search/docs/crawling-indexing/javascript/dynamic-rendering · read
- s12 · Google: common crawlers (user agents) · comparable-product docs · identity · E4 · undated · 2026-11-29T23:48:34Z · https://developers.google.com/search/docs/crawling-indexing/google-common-crawlers · read
- s13 · HTTP Archive Web Almanac 2025, SEO chapter · measurement · rendering · E4 · 2026-01-15 (updated 2026-06-09) · 2026-11-29T23:52:21Z · https://almanac.httparchive.org/en/2025/seo · read
- s14 · HTTP Archive Web Almanac 2025, JavaScript chapter · measurement · rendering · E4 · — · 2026-11-29T23:52:21Z · https://almanac.httparchive.org/en/2025/javascript · INACCESSIBLE (HTTP 404)
- s15 · Playwright docs: navigations, params (waitUntil), browser contexts · OSS docs · rendering · E4 · main · 2026-11-29T23:49:52Z · https://raw.githubusercontent.com/microsoft/playwright/main/docs/src/navigations.md ; …/api/params.md ; …/browser-contexts.md · read
- s16 · Browsertrix Crawler CLI options (commit cd559238, 2026-10-29) · OSS config · archival crawling · E4 · 2026-10-29 · 2026-11-29T23:52:21Z · https://raw.githubusercontent.com/webrecorder/browsertrix-crawler/main/docs/docs/user-guide/cli-options.md · read
- s17 · Goel et al., Jawa: Web Archival in the Era of JavaScript (OSDI '22) · paper · archival/rendering · E4 · 2022-07 · 2026-11-29T23:52:21Z · https://www.usenix.org/system/files/osdi22-goel.pdf · read
- s18 · Cloudflare: Detect a Challenge Page response · CDN docs · anti-bot · E4 · updated 2026-05-05 · 2026-11-29T23:49:25Z · https://developers.cloudflare.com/cloudflare-challenges/challenge-types/challenge-pages/detect-response/ · read
- s19 · Cloudflare: What is Pay Per Crawl? · CDN docs · anti-bot · E4 · undated · 2026-11-29T23:52:21Z · https://developers.cloudflare.com/ai-crawl-control/features/pay-per-crawl/what-is-pay-per-crawl/index.md · read
- s20 · Cloudflare: Verified bots (signed agents) · CDN docs · identity · E4 · updated 2026-11-12 · 2026-11-29T23:52:21Z · https://developers.cloudflare.com/bots/concepts/bot/signed-agents/index.md · read
- s21 · Cloudflare: Web Bot Auth · CDN docs · identity · E4 · undated · 2026-11-29T23:52:21Z · https://developers.cloudflare.com/bots/reference/bot-verification/web-bot-auth/index.md · read
- s22 · W3C WebDriver (Working Draft 2026-11-26), navigator.webdriver · standard draft · automation · E4 · 2026-11-26 · 2026-11-29T23:52:21Z · https://www.w3.org/TR/webdriver2/ · read
- s23 · Browserbase pricing · price list · rendering · E4 · dated reference point · 2026-11-29T23:52:21Z · https://www.browserbase.com/pricing · read
- s24 · AWS EC2 on-demand pricing (data transfer within a region) · price list · cost · E4 · dated reference point · 2026-11-29T23:52:21Z · https://aws.amazon.com/ec2/pricing/on-demand/ · read
- s25 · Exa Contents quickstart · vendor docs · exa/contents · E2 · undated · 2026-11-29T23:54:00Z · https://exa.ai/docs/contents/quickstart.md · read (re-read of 18_C4 s35)
- s26 · Exa WebCode blog · vendor blog · exa/eval · E1 · 2026-03-23 · 2026-11-29T23:54:00Z · https://exa.ai/blog/webcode.md · read (re-read of 04_A4 row 27)
- s27 · Exa Search Crawler page · vendor docs · exa/acquisition · E2 · updated 2026-11-13 · 2026-11-29T23:54:00Z · https://crawler.exa.ai/ · read (re-read of 18_C4 s1)
- s28 · Tranco top-1M list (id PY4VJ) · dataset · sampling frame · E4 · rolling · 2026-11-29T23:54:39Z · https://tranco-list.eu/top-1m.csv.zip · read (sampling only)
- s29 · Local render measurement (headless Chrome 158 via CDP; 106 renders; 48-page request mix; memory batches) · our measurement · rendering · E5 · 2026-11-29/30 · 2026-11-30T00:04:15Z · (not committed) · run
- Fetched, not cited: Cloudflare AI Crawl Control `llms.txt` (navigation only); the DevTools protocol `tot` HTML pages (JavaScript shells).

### Claims (load-bearing)
- c1 · Rendered pages carry a median of 16–18% more words than raw HTML; ≈ 2% have a canonical only after rendering; 2% inject structured data by script · E4 · rendering · 2026-01 · VERIFIED · s13
- c2 · Google queues all 200 pages for rendering, renders statelessly with evergreen headless Chromium, ignores cache headers for subresources, does not interact, and skips rendering on noindex or blocked resources · E4 · rendering · 2025-12/2026-03 · VERIFIED · s8–s11
- c3 · Network-idle (0 connections ≥ 500 ms) is "DISCOURAGED" as a readiness signal · E4 · rendering · rolling · VERIFIED · s15
- c4 · Page execution depends on server state, client state, client characteristics and Date/Random/Performance APIs; JS is 44% of median page bytes (2020) · E4 · rendering · 2022 · VERIFIED · s17
- c5 · Separate profiles/StoragePartitions never share a renderer process; the Linux sandbox removes renderer network access · E4 · security · rolling · VERIFIED · s3, s4
- c6 · Containers are not a sandbox; microVM boot ≤ 125 ms, VMM overhead ≤ 5 MiB · E4 · security · rolling · VERIFIED · s5, s6
- c7 · Cloudflare challenge responses carry `cf-mitigated: challenge`; pay-per-crawl answers HTTP 402; verified bots identify via Web Bot Auth signatures · E4 · anti-bot · 2026 · VERIFIED · s18–s21
- c8 · Measured (small sample): settle mean 3.46 s under almost-idle + 10 s cap; 16% never network-idle; ≈ 0.6 GiB per context; ≈ 93 network requests per render after blocking, 41% third-party; rendered DOM 71 KB gzip mean · E5 · rendering · 2026-11-30 · VERIFIED (as measurement) · s29
- c9 · Managed browsers list at $0.10–0.12 per browser-hour; cross-zone transfer $0.01/GB each direction · E4 · cost · 2026-11 · VERIFIED · s23, s24
- c10 · Exa eval gold is rendered in a managed cloud browser and read with the DOM by a multimodal model (2026-03-23); Contents handles JS pages automatically · E1/E2 · exa · 2026 · VERIFIED · s25, s26

### Glossary
- **Render escalation:** the decision to run a browser on a URL after (or instead of) its static fetch.
- **Render-gain posterior:** the per-host-template Beta estimate of P(material gain from rendering).
- **Λ_render:** C2's shadow price per browser-second (16_C2 D3), used by C5's escalation test.
- **Render-direct:** rendering without a prior static fetch, committing the navigation response as the static observation.
- **fulfil_from_obs:** answering the browser's navigation from a committed static observation.
- **RenderGrant:** a token bundling `g`, epoch, identity and subresource limits for one render.
- **Settle point:** the moment capture begins (load + network-almost-idle, capped).
- **Paired record:** a static and a rendered observation of the same URL extracted by the same D1 version.
- **Interactive / bulk / eval pools:** live-fetch, background and evaluation render capacity, sharing no browsers.

### Contracts
- CT-C5-01 `RenderRequest` · C5 escalation, C1/C2, C6, K1, D3 → render queues · idempotent; deadline; owner and reason.
- CT-C5-02 `RenderGrant` · cell fetch controller → render agent → gateway · epoch-fenced; request and byte caps.
- CT-C5-03 `RenderOutcome` · C5 → E1 (CT-B3-10) · one observation per render; `render_mode = rendered`; `t_render`.
- CT-C5-04 Render policy per host template · C5 → C2 (`r_i`), C6, K2 · posterior, policy state, service time.
- CT-C5-05 Paired comparison record · C5/D1 → K1, C1 · gain metrics.
- CT-C5-06 Render budget ledger · C5 → C2, J1/C6, K4 · reserve then settle in browser-seconds.
- CT-C5-07 Render capacity/latency record · C5 → C6, C2, K2 · free slots, queue age, p50/p75.
- Changed: CT-C4-01 (`render_grant_id`); CT-C4-02/18_C4 §4 (store `cf-mitigated`; outcome classes `challenge(kind)` and `payment_required_402`); 16_C2 D3 (`r_i` source = CT-C5-04); 21_D1 §7.7 head rule (cf2).

### Invariants
- Proposed **INV-C5-a** (fail-closed renderer egress through the gateway), **INV-C5-b** (a render is an observation, not a derivation), **INV-C5-c** (renders reserved before start; volume controlled by Λ_render), **INV-C5-d** (script-visible identity = wire identity; no render to work around a challenge or payment demand).
- Confirmed: INV-1, INV-4, INV-6, INV-7, INV-8, INV-10, INV-11, INV-16; INV-C4-a/b/c extended to renderers.

### Conflicts
- cf1 · 18_C4 §1 and 13_B2 size the gateway for page attempts only; renders add 4.2–9.9×10⁵ subresource attempts/s (N17) · a new `subresource_attempts_per_s` row and C4 resizing · X2.
- cf2 · 21_D1 §7.7 ("the content head (rule W1) picks the newest admissible one") vs D2's policy-designated primary representation · B3/E1/X2.
- cf3 · 18_C4 §4 header allow-list lacks `cf-mitigated`; its outcome enum lacks 402 and challenge classes · C4 amendment.
- cf4 · 13_B2 `render_service_s` 6 s and `render_ctx_mem_gib` 0.5 vs measured 3.46 s and ≈ 0.6 GiB (E5, small sample) · worksheet update after K2 confirms.
- cf5 · 20_C6's live escalation threshold `render_p50` = 6 s vs D12's measured `p75_service(interactive)` (≈ 4 s) · C6 to adopt CT-C5-07.

### Open questions
- oq1 Gateway subresource sizing (cf1) · C4, K2, B2.
- oq2 Head rule across render modes (cf2) · B3, E1, D1.
- oq3 HTTP 402 / pay-per-crawl policy (q-candidate) · K3.
- oq4 Render transfer bytes above B2's assumption · K2, K4.
- oq5 C3 interface for subresource hosts (C3 absent) · X2.
- oq6 Layout sidecar size and use · D1, E1.
- oq7 Live render share · C6, K2.
- oq8 Representativeness of the local measurement · K2.

### Risks
- rk1 · Subresource load overwhelms the gateways when rendering is switched on · size first (cf1), cap per render, cache.
- rk2 · Render bytes per page are 2–3× B2's assumption, making renders the majority of inbound bandwidth · blocklist, cache, in-fleet measurement.
- rk3 · CDNs fingerprint headless browsers and challenge renders broadly · honest identity and signatures; per-CDN back-off; static fallback.
- rk4 · A browser zero-day in a fleet that runs hostile code at 10⁴ pages/s · layered sandboxing, no route, no secrets, fast patching.
- rk5 · The experimental DOMSnapshot API changes · versioned serialiser, canary gate.

### Design inputs (dispositions)
- A6-023 → D5 (separate navigation and subresource budgets; leased third-party budgets). A6-027 → §1 (re-based with measured service time and memory). A6-033 → D1, D6, D7, D9 (realised). A6-040 → D14. A6-107 → D10 (cost-unit admission in browser-seconds; maximum queue age). A6-011 → D10, §11. DI-B2-4 → D1 (render budget via Λ_render).
- DI for B2 (proposed worksheet changes): `render_service_s` 6 → 3.5 (planning; E5-measured) with provisioning held at 6 until K2; `render_ctx_mem_gib` 0.5 → 0.6 (E5-measured upper bound); `render_ctx_vcpu` keep 0.3 (measured 0.17 on a laptop); `render_extra_bytes` flag (measured median 1.4 MB before cache); new `render_net_requests` = 93 (E5-measured) and `subresource_attempts_per_s`; new `rendered_dom_bytes` = 71,400 (E5-measured gzip mean); new `render_screenshot_sample` = 0.001.
