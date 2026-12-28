# automation-rescue

An [Agent Skill](https://agentskills.io) that fixes broken lead intake:
validate → dedupe → route hot leads → log every failure → handover pack.
Bad rows never crash the run and nothing is silently dropped.

Demo: 12 leads in → 7 accepted, 4 hot, 5 rejected/duplicate with reasons, 0 crashes.


## Who is this for / 用來做咩

You run ads or a form (Meta Lead Ads, Google Forms, Typeform, WhatsApp enquiry)
and leads land in a sheet/CRM via Zapier/Make/n8n. Then: duplicates,
missing phones, hot leads buried, rows silently dropped when one field is bad.
Sales calls the same person twice and misses the ready-to-buy one.

This skill cleans one export in seconds and tells you exactly what happened
to every row. It does **not** send alerts or contact leads — it routes
(`hot_alert_now` / `normal_queue`) so your n8n/Make/Zapier step can.

**Good fit:** small agencies, clinics, tuition centres, renovation/property
teams, automation freelancers cleaning a client list before CRM import.
**Not for:** real-time webhook hosting, email sending, or CRM replacement.

## Before → After (demo, real output)

Before: `examples/sample_leads.csv` — 12 rows, 2 duplicates, 2 bad emails,
1 missing phone, mixed header names.

```text
$ python3 scripts/rescue.py examples/sample_leads.csv --out /tmp/rescue-out
in=12 accepted=7 hot=4 rejected_or_duplicate=5 crashed=0
  row 2: duplicate
  row 4: invalid_or_missing_email
  row 5: invalid_or_missing_email
  row 6: invalid_or_missing_phone
  row 12: duplicate
```

After: `cleaned_leads.csv` (7, with route), `failures.csv` (5, row+reason),
`handover.md`, `summary.json`. Expected files in `examples/expected/`.

> Demo visual to record (30s, no face): terminal run above → open
> failures.csv → open handover.md. Caption EN/ZH. Hook first 2s:
> "12 leads in, 5 were junk — here's where each one went."

## FAQ

- **My headers are different?** Common aliases map automatically; see
  `references/field-mapping.md`.
- **Non-HK numbers?** Default strips +852 and expects 8 digits; adjust
  `--country-code` or pre-normalise, and note it in the handover.
- **Does it alert sales?** No. Wire `hot_alert_now` to Slack/WhatsApp in
  n8n/Make/Zapier — see `references/wiring.md`.

## Install (copy the folder, that's it)

```bash
# Claude Code (personal, all projects)
mkdir -p ~/.claude/skills && cp -R automation-rescue ~/.claude/skills/
# Codex / Gemini CLI / Cursor
mkdir -p ~/.agents/skills && cp -R automation-rescue ~/.agents/skills/
# Project-scoped: commit it under .claude/skills/ or .agents/skills/ in the repo
```

Then just ask your agent: *"my Zapier leads are duplicating, clean this CSV"*
— the skill triggers from its description. In Claude Code you can also invoke
`/automation-rescue`; in Codex mention `$automation-rescue`.

## Use without an agent

```bash
python3 scripts/rescue.py examples/sample_leads.csv --out /tmp/rescue-out
python3 scripts/rescue.py client.csv --hot-threshold 50000 --out out/ --json
python3 -m pytest tests/ -q   # or: python3 tests/test_rescue.py via pytest
```

Python 3.9+, stdlib only, no network, no API keys.

## Layout

```
automation-rescue/
├── SKILL.md            # metadata (trigger) + instructions
├── scripts/rescue.py   # executable core
├── references/         # field mapping, n8n/Make/Zapier wiring (loaded on demand)
├── assets/             # blank lead template CSV
├── examples/           # sample input + expected outputs
└── tests/              # pytest suite
```

## Paid setup

Free: this skill. Paid setup (US$29–49): install on your n8n/Make/Zapier,
field mapping, alert-channel wiring, failure-log review, 14-day bug-fix window.
