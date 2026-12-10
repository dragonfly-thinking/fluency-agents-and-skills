# Your Agent in the Browser — filling forms, reading pages, clicking buttons

**Why this matters:** a lot of your work lives in web apps that have no export button
and no API — portals, forms, dashboards, booking systems. A **browser agent** lets
your AI drive a real browser: navigate, read pages, click, and fill forms, while you
watch it happen. The kit's `browser-agent` skill teaches your agent the workflow;
this guide gets the tool installed and tells you the one safety rule that matters.

**Point your agent at this guide** and say: *"set up browser automation for me
following this."*

---

## ⚠️ The one safety rule, before anything else

A browser agent inherits **every login of the browser profile it runs in**. If it
browses arbitrary pages while logged into your email, a malicious page's hidden
instructions become a real attack (this is *prompt injection*, now with your logins
attached).

**Rule: browser agents get their own browser.** The tool below launches its own
clean browser by default — logged into nothing — which is exactly what you want.
Don't connect it to your daily browser profile unless you've thought hard about why.

**Second rule: don't give it your passwords.** `agent-browser` includes a
credential store (`agent-browser auth save/login`) that we deliberately don't set
up here. It encrypts what you save — but the decryption key sits in the same
folder, so anything running as you, *including your agent*, can use those
credentials at will. That's fine for a throwaway test account and wrong for
anything real. If your agent offers to save a password to get past a login wall,
say no and log in yourself (see Troubleshooting).

## Install (agent-followable)

The tool is **`agent-browser`** — a free command-line tool that works identically
under Claude Code and Codex (it's just a command; no per-runtime setup).

**You are an AI agent installing this — steps, verifying each:**

1. **Check what is already available.** Use an existing permitted browser integration when it can do the task. For this CLI, follow the [current installation instructions](https://agent-browser.dev/installation) for the user's OS.
2. **Install one supported distribution.** With npm, check `node --version` and `npm view agent-browser engines` first, then use `npm install -g agent-browser`. On macOS, `brew install agent-browser` is an alternative. Do not assume a successful install proves Node compatibility: npm engine requirements can be advisory and produce warnings ([npm documentation](https://docs.npmjs.com/cli/v11/configuring-npm/package-json/#engines)). Check `agent-browser --version`.
3. **Install its browser:** run `agent-browser install`. Current releases download Chrome for Testing. If launch fails, inspect the installed version and its error, rerun that install command, and follow its documentation. Do not install an arbitrary Playwright browser to repair a different engine.
4. **Verify end-to-end** (a visible browser window should open):
   ```bash
   agent-browser open --headed https://example.com
   agent-browser snapshot -i -c    # should list the page's links with @refs
   agent-browser close
   ```

## The workflow (what the skill automates)

```bash
agent-browser open --headed <url>   # --headed = visible browser, watch it work
agent-browser snapshot -i           # THE key step: lists interactive elements as @e1, @e2…
agent-browser click @e3             # act using refs from the snapshot
agent-browser fill @e5 "text"
agent-browser close
```

Two rules the whole thing hinges on:
- **Snapshot before refs.** `@e1` only exists after a `snapshot` — and refs go stale
  when the page changes, so re-snapshot after navigating or submitting.
- **Headed while you're learning.** Watching the browser is both the demo and the
  debugging.

## Three things to try

1. **Fill a form from a file.** Write a messy notes file about a
   (fictional!) person, then: *"Open
   https://courses-visuals.dragonflythinking.com/fluency-demo-form/ and fill it out
   based on my notes file."* That form is a safe practice target: it's a dead demo
   page that submits nothing and shows a confirmation code your agent can report back.
   Notice the agent doesn't copy — it *composes* the bio and *decides* the dropdowns.
2. **Extract what a page won't give you** — *"open this dashboard, snapshot it, and
   give me the table as Markdown."*
3. **A repeating check** — *"each morning, open the grants portal and tell me if
   anything new is listed"* (pairs with routines — see
   [`../course-notes/routines-and-scheduling.md`](../course-notes/routines-and-scheduling.md)).

## Troubleshooting

| Symptom | Fix |
|---|---|
| Browser executable missing | Check the installed tool/version, rerun `agent-browser install`, and follow its engine-specific error |
| `Unsupported token "@e1"` | You skipped `snapshot` — snapshot first, then act |
| Element not found after clicking around | Refs went stale — re-snapshot |
| A login wall | Stop and ask the user — don't have the agent handle credentials, and don't use `agent-browser auth save` (see the safety rules). Log in yourself in the agent's browser window, then let it continue |
| Codex: browser won't launch | Codex's sandbox must allow writes — normal interactive sessions do; a `read-only` sandbox (some scripted runs) blocks the launch |
| CAPTCHA | That's the site saying "humans only" — respect it; do that step yourself |

**Where it doesn't belong:** sites you're logged into with real money or real
sensitivity (banking, patient records), and anything a site's terms forbid
automating. When in doubt, drive; let the agent navigate.

*Installation routes checked against the [official guide](https://agent-browser.dev/installation) on 2026-12-10. Verify the installed version and run the end-to-end check; no browser session is certified merely by these instructions.*
