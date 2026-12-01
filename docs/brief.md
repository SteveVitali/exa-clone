# Brief: Exa-clone canonical design & implementation spec (founding prompt, verbatim)

Public edition: some passages are redacted.

> **Mode:** frozen (BM-LAYOUT-01 `docs/brief.md`, S0). Captured verbatim from the operator's opening
> prompt of the design session on 2026-11-29 (session start ≈ 2026-11-29T18:40Z). Do not edit the verbatim
> section. Corrections and later operator rulings go in the meta-plan's §Q register
> ([research-ledger.md](research-ledger.md)), never here. In this public edition, redactions in the verbatim
> section are marked with square brackets.
>
> Working directory: `exa-clone` (GitHub `SteveVitali/exa-clone`, private during the program).
> Prior research corpus: a prior private research corpus (not redistributed).

---

## 1. Verbatim prompt

The goal of this session is to produce a comprehensive, rigorous, production-grade agent-ready canonical design and implementation spec for a clone of the end to end Exa product (crawl, ingestion, indexing, hybrid search & retrieval, research agents, etc.). For context and existing research we've already done on Exa, you can review [a prior private research corpus (not redistributed)], especially the 'research' sub-directory as well as [another sub-directory], and the other files/folders in [it]. I will leave it to your best judgement whether and to what extent you want to re-use existing research versus do fresh new research of your own, though I will note there is a tremendous wealth of information already stored and cited in 'research' sub-dir, as well as [other sub-directories]. Note, though, that to the extent we reuse existing research from prior private corpus, I want us to keep our own hand-curated dedicated research and synthesis store in our new exa-clone repo (which I'd like you to init as new git repo and push to SteveVitali GitHub as new PRIVATE repo). For inspiration and context, you should look at our [agent-skills repo (https://github.com/SteveVitali/agent-skills)], specifically orchestrate-build, synthesize-spec, implement-spec, and the other long-horizon agentic build orchestration skills, to understand who the eventual CONSUMER of our agent-ready canonical design and implementation spec is intended to be. And for recent examples of such specs and how they've been operationalized in practice, as well as how we approached meta-planning, research and synthesis, etc., and everything upstream of canonical spec generation -- you should review [the operator's earlier spec programs], perhaps others, but note that some of these projects such as [one program] predate the standardization in agent-skills, and others like [two programs] are still quite immature. The best examples are [three of those programs], especially when it comes to the approach to meta-planning. I.e., our first step in this process should be to generate a meta-plan that represents all of the research and synthesis work we need to coordinate and keep track of in a persisted meta-plan markdown 'ledger', of sorts, upstream of actually generating our final canonical design and implementation spec. Note that as part of meta-planning, we should also agree together on a very high-level design for our Exa-clone system. These initial planning phases are EXTREMELY important to get right because they have rippling consequences downstream that can be very, very costly. So at every stage, it's very important that you proactively raise questions, judgement calls, steering advice, preferences, solicit ideas, etc., with me, INTERACTIVELY, as you go. Once you're done generating the initial meta-plan, you'll open the markdown in zed for me to review, and we will iterate on it together until we are happy with the result. Note, again, for context, that the goal of this session is to work together to draft a design and implementation spec for a complete exa clone, [redacted] the crawl, ingestion, knowledge representation, indexing, retrieval, etc. backend, i.e., most of Exa's stack is [in scope], hence the ambition to create a system design for the end to end system. So keep that in mind as we work. [redacted] So, as a first pass, let's persist this prompt and its key points in a persistent ledger markdown doc, which will become our meta-plan, and then I want you to come back to me with the first pass on the meta-plan -- again, raising questions, judgement calls, steering notes, ideas, etc., proactively to me, interactively, as you see fit, as you go, and opening the final initial meta-plan in zed for me to review when ready

---

## 2. Key points extracted (agent reading; not verbatim)

`⚑` = operator-fixed constraint (researched *within*, not relitigated without a §Q ruling).

| # | Key point | Kind |
|---|---|---|
| K1 | **Terminal deliverable:** one comprehensive, rigorous, production-grade, **agent-ready canonical design + implementation spec** for a clone of the **end-to-end Exa product**: crawl, ingestion, indexing, hybrid search & retrieval, research agents, "etc." | ⚑ |
| K2 | **Consumer of the spec:** the [agent-skills](https://github.com/SteveVitali/agent-skills) long-horizon pipeline (`synthesize-spec` → `decompose-spec` → `orchestrate-build` → `implement-spec`, plus `build-memory`, `reconcile-build`). The spec must be decomposable into fresh-context tickets. | ⚑ |
| K3 | **Exemplars:** the operator's earlier spec programs. Three of them are the best models, especially for meta-planning; one predates agent-skills standardization and two are immature. | context |
| K4 | **First step is a meta-plan**, a persisted markdown ledger of all research + synthesis work upstream of the spec. Building the spec itself is downstream. | ⚑ |
| K5 | **Meta-planning includes agreeing a very high-level design together** (operator + agent) before deep research. | ⚑ |
| K6 | **Interactive by default:** proactively raise questions, judgement calls, steering advice, preferences and ideas at every stage. Early planning errors are very costly downstream. | ⚑ |
| K7 | **Review loop:** open the meta-plan in **Zed** for operator review, then iterate until both are satisfied. | ⚑ |
| K8 | **Reuse vs fresh research is agent judgement.** A prior private research corpus (not redistributed) is "a tremendous wealth" of cited material. | judgement |
| K9 | **Own research store:** whatever is reused must be hand-curated into a **dedicated research & synthesis store inside `exa-clone`**, not left only as links into `prior private corpus`. | ⚑ |
| K10 | **Repo:** `exa-clone` is a new git repo pushed to **`SteveVitali/exa-clone`**, private during the program. | ⚑ |
| K11 | **Technical emphasis:** the crawl, ingestion, knowledge-representation, indexing and retrieval backend (the Knowledge Engine and web crawl); most of Exa's stack is in scope, hence the end-to-end scope. | ⚑ |
| K12 | *(omitted from the public edition)* | — |
| K13 | **This turn's deliverable:** persist the prompt + key points into a ledger that becomes the meta-plan, then return a first-pass meta-plan with questions/judgement calls and open it in Zed. | ⚑ |

## 3. Facts observed at brief capture that bear on the brief

- *(omitted from the public edition)*
