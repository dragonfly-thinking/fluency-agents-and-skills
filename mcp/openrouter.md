# Add OpenRouter — for the agent

**You are an AI coding agent (Claude Code or Codex). The user wants to set up
OpenRouter — one API key that unlocks capabilities this kit can't do on its own:
image generation, live web search with real
citations, and X/social search (the premium lanes of the `web-research` skill).
The same key also unlocks PDF→Markdown conversion including true OCR — that one
isn't part of the engine script below; it's a separate recipe in
[`../guides/file-conversion.md`](../guides/file-conversion.md).**

One key powers all of it, pay-as-you-go, no extra subscriptions. Rough costs: an
image ≈ **$0.04**, a cited web search ≈ **$0.005**, an X/social search ≈
**$0.015**. So $10 is roughly 250 images or 1,800 searches — it lasts a long time.
*(Re-checked 2026-09-01: both models the script uses are still live, and the
costs above still hold — Sonar's web search bills at $5.00 per 1,000 calls, and
the image model's output pricing works out at roughly four cents an image.)*

Explain each step to the user in plain English before you run it, and ask them to
approve any command. Steps 1–3 happen in the user's browser — guide them; don't
try to do these yourself.

---

## Step 1 — Create the account (user, in browser)

Send the user to **https://openrouter.ai** to sign up (Google sign-in is fine).

## Step 2 — Add credit (user, in browser)

At **https://openrouter.ai/settings/credits**, add **$10**.

**Do not turn on auto top-up.** Pre-paid credit that never refills itself is the
single thing that makes this safe: put $10 in and roughly $10 is the most it can
cost, whatever goes wrong. Auto top-up removes that ceiling entirely.

*Roughly, not exactly* — we've seen a balance land slightly past zero, with small
calls still going through and the next expensive one refused. Treat it as a
backstop that holds within a few cents, not a hard cut-off at the last penny.

## Step 3 — Create the key, and cap it (user, in browser)

At **https://openrouter.ai/keys** → **Create Key** → name it (e.g. "Fluency") →
**set a credit limit of $10, with no reset** → copy it. It starts with
`sk-or-v1-`. Tell the user to treat it like a password.

> **The cap lives here, on the key — not on the credits page.** This is the step
> people skip, because it's a small optional-looking field on the create-key
> screen. Set it while you're there.
>
> Be accurate about what it buys, though: a cap set to **reset** daily or monthly
> is not a ceiling — a $5 daily cap permits about $150 a month. Choose *no reset*.
> The real backstop is the pre-paid balance from Step 2 with auto top-up off; the
> key cap is a second belt, not the only one.

## Step 4 — Install the engine and save the key (you)

The kit's OpenRouter capabilities run through one small, pre-tested engine script
that ships in this repo at `mcp/scripts/openrouter.py`. Put it in place:

Run this from the kit's top-level folder, whether it came from a ZIP download or a Git clone. No Git installation is required:

```bash
cd ~/fluency-agents-and-skills || exit 1
[ -f mcp/scripts/openrouter.py ] || { echo "Kit script not found; check the folder."; exit 1; }
mkdir -p ~/.fluency/bin
cp mcp/scripts/openrouter.py ~/.fluency/bin/openrouter.py
```

Use the actual kit location if it differs. On an update, inspect an existing helper before copying: preserve a customised version, or back it up before adopting the kit version. Do not assume everything under `~/.fluency/` is disposable.

Then save the key **without it passing through this chat**. Do not ask the user to paste it here. Ask them to copy the key in their browser and tell you when it is on their clipboard, then run this, which reads the clipboard straight into the key file:

```bash
mkdir -p ~/.fluency && pbpaste > ~/.fluency/openrouter.key && chmod 600 ~/.fluency/openrouter.key
```

`pbpaste` is macOS. On Linux use `wl-paste` or `xclip -selection clipboard -o` in its place. Confirm the save without printing the key: `wc -c < ~/.fluency/openrouter.key` should show about 70 or more characters. Never `cat` the file.

> ⚠️ Never write the key into `CLAUDE.md` / `AGENTS.md`, a skill file, or any
> file inside a synced or git-tracked folder. `~/.fluency/` is the one place it
> lives.
>
> **If the key does reach this chat.** A key the user pastes here is saved in
> the session transcript on their machine and in their AI provider's history, so
> it is no longer private. Do not use it. Tell them to delete it at
> https://openrouter.ai/keys, make a new one and copy it, then use the clipboard
> step above. Rotation takes ten seconds and costs nothing.

> **Windows:** the block above is macOS/Linux shell. In PowerShell the `chmod`
> step doesn't exist, so the file-permission protection simply doesn't happen —
> use WSL or Git Bash if you have it. Otherwise have the user set the key
> themselves as an environment variable (`OPENROUTER_API_KEY`); the script reads
> that first. In PowerShell, `Get-Clipboard` reads the copied key without it
> appearing in this chat.

## Step 5 — Verify

```bash
python3 ~/.fluency/bin/openrouter.py check
```

This confirms the key works and shows remaining credit. Then give the user a
taste — run:

```bash
python3 ~/.fluency/bin/openrouter.py image "a single dragonfly over still water at dawn, soft blue palette" -o dragonfly.png --aspect 16:9
```

…and open the result for them. From now on image generation and the
`web-research` skill's premium/social lanes work automatically — just ask your
agent to "generate an image of …" and it runs the engine directly.

> **Verify in each runtime you use.** A working key in Claude Code does not prove that a shell-backed route is permitted in Codex. A network failure may be caused by sandbox or managed-device restrictions, rather than an invalid key. The kit's `.codex/config.toml` contains only optional worker registrations; it does not enable network access. Test an actual permitted search and open a returned source. If the shell route is blocked, use available built-in/connected retrieval or explain the limit. Change network settings only with explicit authorisation and within device policy.

---

## If something goes wrong

- **"No OpenRouter key found"** — the key didn't save; redo Step 4.
- **"Out of OpenRouter credit"** — top up at https://openrouter.ai/settings/credits.
  This is the most common failure, and it's the spend cap doing its job.
- **`auth/permission error 401: "User not found"`** — this is OpenRouter's
  wording for *the key wasn't accepted*, **not** "your account is gone". Usually
  a mistyped or truncated key, or stray quotes around it. It should start
  `sk-or-v1-`. Recreate it at https://openrouter.ai/keys and redo Step 4.
- **Network error reaching OpenRouter (on Codex)** — likely the sandbox blocking
  outbound network, not your key. See the Codex note in Step 5.
- **`python3: command not found` (Windows)** — try `python` instead of `python3`.

## Notes

- This is an API key + engine script, not an MCP server — nothing to add to MCP
  configs, and no restart needed.
- Siblings in this folder: [`paper-search.md`](paper-search.md) (academic
  literature, no key to start) and [`data-commons.md`](data-commons.md) (public
  statistics, free key) — together they fill out `web-research`'s lanes.
