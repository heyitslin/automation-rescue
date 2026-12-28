---
name: automation-rescue
description: Fixes broken lead-intake automations by validating, deduping and routing leads from a CSV, form, CRM, Zapier, Make or n8n export, logging every failure instead of crashing or silently dropping rows, and producing a handover pack. Use when leads are duplicated, missing, dropped, or a webhook/form/CRM flow silently fails, or when cleaning a lead list before import.
license: MIT
compatibility: Python 3.9+ stdlib only; no network, no API keys.
metadata:
  author: lin
  version: "1.1.0"
---

# Automation Rescue

The file isn't the product. A working intake that still runs on Monday is.

## Quick start

Resolve paths relative to this skill's directory (the folder containing this
SKILL.md), not the current working directory:

```bash
python3 <skill-dir>/scripts/rescue.py <skill-dir>/examples/sample_leads.csv --out /tmp/rescue-out
# in=12 accepted=7 hot=4 rejected_or_duplicate=5 crashed=0
python3 <skill-dir>/scripts/rescue.py client.csv --hot-threshold 50000 --out out/ --json
```

Outputs in `--out`: `cleaned_leads.csv`, `failures.csv` (row + reason),
`handover.md`, `summary.json`. Exit 0 = completed even if rows failed;
exit 2 = input unreadable or no email/phone column.

## Workflow

1. **Inspect first.** Read the CSV header. Canonical fields are
   `name,email,phone,source,budget`; common aliases (`Email Address`,
   `Mobile`, `Budget HKD`, `Lead Source`…) map automatically — see
   [references/field-mapping.md](references/field-mapping.md). If headers
   don't map, rename them in a copy; never edit the client's original.
2. **Ask the threshold.** Hot = `budget >= --hot-threshold` (default
   50000). Confirm currency and threshold with the user; don't guess.
3. **Run the script.** Bad rows never crash the run.
4. **Verify.** Check `summary.json` counts add up
   (`accepted + rejected_or_duplicate = in`), spot-check `failures.csv`
   reasons, and confirm duplicates are true duplicates (same email+phone).
5. **Hand over.** Report counts, top failure reasons, and the rerun command.
   Never claim a lead was contacted/alerted unless that step actually ran
   and was verified — this skill routes (`hot_alert_now`/`normal_queue`),
   it does not send alerts. For wiring alerts into n8n/Make/Zapier see
   [references/wiring.md](references/wiring.md).

## Rules

- Dedupe key is (email, phone); duplicates are logged, never silently dropped.
- Phone rule is 8-digit after stripping `--country-code` (default 852).
  For other countries, adjust or pre-normalise; say so in the handover.
- Synthetic/demo data only in examples; never put real client leads in the pack.
- Keep the dedupe + failure-log invariant when adapting per client.

## Examples

Input `examples/sample_leads.csv` (12 rows: 2 duplicates, 2 bad emails,
1 missing phone) → `in=12 accepted=7 hot=4 rejected_or_duplicate=5`.
Expected outputs are in `examples/expected/`.

## Troubleshooting

- `error: no email/phone column` → header names unrecognised; see field-mapping.
- Everything `invalid_or_missing_phone` → non-8-digit numbers; check country code.
- `hot=0` unexpectedly → budget column unmapped or threshold/currency wrong.
