# Optional OpenRouter and connected search routes

Use only routes actually available and permitted. Built-in search is sufficient for ordinary research. Do not install or reconfigure a connection as a side effect of a research request.

### Step 1 — see what's available (takes a second)

```bash
# Premium + social lanes (one OpenRouter key powers both).
# Do NOT add 2>/dev/null here — the error text is how you tell "no key yet"
# apart from "key is fine but the network is blocked".
[ -f ~/.fluency/bin/openrouter.py ] && python3 ~/.fluency/bin/openrouter.py check \
  && echo "OpenRouter: available" || echo "OpenRouter: NOT USABLE — read the error above"
```

Also note whether **Paper Search** or **Data Commons** MCP tools are connected
(they appear in your available tools if installed). Inspect the actual tool inventory: built-in search can be disabled or absent. Use an available permitted route, or report that retrieval is blocked.

If Paper Search is connected: never call `download_scihub`, and pass
`use_scihub=False` if you use `download_with_fallback`. Searching and reading
abstracts are the point; the Sci-Hub fallback is off-limits unless the user has
explicitly told you otherwise for their own machine.

### Step 2 — route by query type

| Query type | Use |
|---|---|
| General fact / current state, want **citations** | OpenRouter `search` (Perplexity Sonar — cited) → fall back to built-in WebSearch |
| **"What are people saying" / live social / breaking** | OpenRouter `xsearch` (X via Grok) |
| **Academic / papers / research literature** | **Paper Search** MCP if connected, else OpenRouter `search` → built-in **WebSearch** + **WebFetch** over arXiv, PubMed and publisher pages. Two rules either way: **an empty result means *unknown*, not *nothing exists*** — a throttled search and a genuinely empty one look identical, so retry and say which sources answered. And **never cite a paper you have not opened**: confirm the DOI or arXiv link resolves and the title matches. Say plainly when you found nothing rather than reaching for a plausible-looking reference |
| **Public statistics / countries / economy / health / demographics** | **Data Commons** MCP |
| General query, no key set up | built-in **WebSearch** + **WebFetch** (works fine on its own) |

```bash
# Cited general search
python3 ~/.fluency/bin/openrouter.py search "your question" --max-results 4

# What people are saying on X (optionally restrict handles / dates)
python3 ~/.fluency/bin/openrouter.py xsearch "reaction to <thing>" --from 2026-05-01
```

### Step 3 — degrade gracefully

If OpenRouter isn't set up and the MCPs aren't connected, **just use the built-in
WebSearch + WebFetch** — that is the normal fallback when the tool is available and it
answers most queries well. Never refuse a query because a premium lane is
missing. The premium lanes are an upgrade, not a requirement.

**But degrade openly, not silently.** Add one short line to your answer — e.g.
*"(used built-in search — OpenRouter isn't reachable)"*. Someone who has paid for
a key needs to know it isn't being used; someone who hasn't loses nothing by
being told. A lane that quietly never runs is the failure this instruction exists
to prevent.

If Step 1 printed a **network** error rather than a missing-key error, say so
explicitly — that is a different problem from "not set up yet" and has a
different fix (on Codex it usually means the sandbox is blocking outbound
network). Don't send the user back to redo their key setup over it.
