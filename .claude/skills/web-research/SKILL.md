---
name: web-research
description: "Find and read web, academic and statistical sources and return a sourced answer or source list. Use for current information, literature searches and evidence gathering. Search directly by default; delegate large independent strands only when useful."
---

# Web research

Use the scope, dates, jurisdiction and requested depth already supplied. Ask a clarifying question only when ambiguity would materially change the research. Work in the main conversation for ordinary questions. For a full briefing use [research-brief](../research-brief/SKILL.md); for checking specific claims use [fact-check](../fact-check/SKILL.md).

## Choose available sources

Inspect the actual tools before choosing a route. Prefer sources appropriate to the question; a paid route is not inherently better evidence.

| Need | Available route |
|---|---|
| General/current facts | Built-in web search and page retrieval; connected search or OpenRouter cited search if useful and configured |
| Academic literature | Paper Search if connected, or web search over publisher/institutional repositories, arXiv or PubMed |
| Public statistics | Data Commons if connected, followed by the original dataset or statistical agency |
| Social reaction | Available social search, including configured OpenRouter X search; label reactions as reactions, not verified facts |

For the optional OpenRouter helper, read [search-routes.md](references/search-routes.md). Missing premium tools do not block an available built-in route. Distinguish a missing tool/key from network denial, authentication failure and an empty result. Report material coverage limits; never broaden permissions or expose credentials to make a route work. With Paper Search, do not use Sci-Hub downloads; disable that fallback when the tool supports it.

## Research method

1. Form queries around the question and plausible competing answers. Search broadly enough to avoid confirming only the initial framing.
2. Open promising sources. Verify titles, authors, dates and identifiers; never cite a paper you have not opened or invent a URL. A search result is a lead, not evidence that the full source was read.
3. Prefer primary evidence for factual claims; label analysis and secondary reporting. Assess whether the source actually supports the claim. Compare disagreements, dates and definitions.
4. Return an answer at the requested depth with citations beside substantive factual claims, or an annotated source list if requested. Distinguish findings, interpretation, inference and unknowns. Do not pad with unused references.

## Optional research workers

Delegate only when substantial, separable research strands can run in parallel or broad reading would crowd the main context. Use an available general research worker with this skill, a bounded question, source criteria and a requested return shape: findings, exact source locations, URLs, uncertainties and coverage limits. No named web-searcher agent is required. If already delegated, do the assigned work directly.

Keep synthesis and decisions with the main agent. Read the original sources supporting decisive claims; a worker's summary can omit qualifications. If delegation is unavailable, research directly within the available tools and report any resulting limit.
