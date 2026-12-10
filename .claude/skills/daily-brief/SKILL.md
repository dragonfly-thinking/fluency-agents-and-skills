---
name: daily-brief
description: >-
  Morning rundown — today's calendar, top emails, and one research item the user
  cares about. Use when the user says "what's on for today?", "give me my morning
  brief", "brief me before I start", or wants to start the day oriented instead of
  reactive. Runs when requested and stops — it briefs, it doesn't act or schedule itself.
version: 1.1.0
---

# Daily Brief

The user's morning rundown. Produce it when requested; refresh it later if asked. This skill does not create a recurring schedule.

**When to use this skill:**
- "What's on for today?"
- "Give me my morning brief"
- "Brief me before I start"
- First thing in the morning, before opening email

---

## What to produce

A short, scannable summary with three sections:

1. **Today's calendar** — meetings, conflicts, where the user needs to be
2. **Top inbox items** — only what needs the user (not a digest of everything)
3. **One thing worth knowing** — a research item from a topic the user tracks (news, market, a person, an industry)

Keep it to one screen. Less is the point. Never auto-send, auto-archive, or take any action — brief and stop.

---

## How to assemble it

Use [find-notes](../find-notes/SKILL.md) to locate relevant local context and [web-research](../web-research/SKILL.md) for the one research item. Use configured topics directly when already available. Search in the main conversation by default; broad file exploration or substantial independent research may be delegated under those skills' criteria. Compose the brief yourself from verified results.

Read the calendar through an available connected calendar tool for the user's local day; include the time zone and report if calendar access is unavailable. For the inbox, use an available connected email tool and surface messages needing the user's response, decision or timely attention. State the search window and material coverage limits; include source links or message identifiers for action items. Do not assume these integrations use MCP or invent either section when access is missing.

---

## First-run setup

The brief needs a little context to be useful. Read existing user/workspace preferences first. If configuration is missing, ask only for what is needed, using the runtime's question tool when available or ordinary chat otherwise. Keep configuration in user-owned persistent data, not the installed skill package:

1. **Time zone** — so "today" resolves correctly
2. **Tracked topics** — for the "one thing worth knowing" item
3. **Calendar source** — Google Calendar, Outlook, or paste-in
4. **Email source** — Gmail, Outlook, or skip

Save as `daily-brief/config.json` under a user-approved data directory (for example `~/.fluency/data/`). For a Claude plugin, `${CLAUDE_PLUGIN_DATA}` is available only in plugin context. Read an existing skill-local config for migration, retain the original, and report the new path:

```json
{
  "timezone": "Europe/Madrid",
  "topics": ["trade policy", "AI regulation", "EV market"],
  "calendar_source": "google",
  "email_source": "gmail"
}
```

On every subsequent run, read `config.json` first and skip the questions — the user just says "daily brief" and goes. If they ask to change a tracked topic or a source, update the file.

---

## Example

### "Daily brief"

```
Today — Tuesday 21 May (Europe/Madrid; illustrative example)

Calendar:
  09:00  Team standup (15 min)
  11:00  Client call — ACME (1 hr, prep doc attached)
  14:30  1:1 with Jordan (30 min, no agenda yet)

Inbox (3 need you):
  · Sarah — quote signoff, waiting since Friday
  · Legal — contract revision, asks for reply today
  · Conference organiser — speaker bio still missing

Worth knowing:
  · Bloomberg reports new tariff signals on EV imports — relevant to
    your "trade policy" topic. One paragraph summary attached.
```

### "Brief me, but skip the news today"

Run without the research item — just calendar + inbox.

---

## Gotchas

- **Don't invent inbox items.** If no authorised email source is available, omit the section and say why. A source can be a connected tool or user-supplied material; it need not be an MCP server. A fabricated "3 emails need you" is worse than no inbox section.
- **One research item, not a digest.** Link the source and give its date. If nothing relevant is found, say so within the search coverage; if research was blocked, report that instead of claiming there was no news.
- **Respect the time zone.** Resolve the user's local day from their explicit request, current preferences or saved config; include the zone. Ask only if it remains unknown. A missing config does not block a brief when the needed context is already available.
- **Brief, don't act.** No replying, archiving, accepting invites, or sending. This skill surfaces; the user decides.

---

## Pairs well with

- **Research Brief** — go deeper on the one "worth knowing" item the brief surfaces
