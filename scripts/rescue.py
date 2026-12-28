#!/usr/bin/env python3
"""Automation Rescue: validate -> dedupe -> route -> log failures.

Bad rows never crash the run; every rejected row is logged with a reason.
Stdlib only, Python 3.9+. Exit 0 = run completed (even with failures logged),
exit 2 = input unreadable / no recognisable columns.
"""
import argparse, csv, json, re, sys
from pathlib import Path

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ALIASES = {
    "name": ["name", "full_name", "fullname", "contact_name", "lead_name"],
    "email": ["email", "email_address", "e_mail", "mail"],
    "phone": ["phone", "phone_number", "mobile", "tel", "telephone", "whatsapp"],
    "source": ["source", "lead_source", "channel", "utm_source"],
    "budget": ["budget", "budget_hkd", "budget_usd", "amount", "value", "deal_value"],
}

def map_fields(fieldnames):
    norm = {(f or "").strip().lower().replace(" ", "_"): f for f in fieldnames or []}
    out = {}
    for canon, names in ALIASES.items():
        for n in names:
            if n in norm:
                out[canon] = norm[n]; break
    return out

def clean_phone(raw, country="852"):
    d = re.sub(r"\D", "", raw or "")
    if country and d.startswith(country) and len(d) == len(country) + 8:
        d = d[len(country):]
    return d if len(d) == 8 else ""

def parse_budget(raw):
    try:
        return int(float(re.sub(r"[,$\s]|HK\$|US\$", "", str(raw or "0")) or 0))
    except ValueError:
        return 0

def run(input_path, out_dir, hot_threshold=50000, country="852"):
    with open(input_path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fields = map_fields(reader.fieldnames)
        if "email" not in fields and "phone" not in fields:
            raise ValueError(f"no email/phone column found in {reader.fieldnames}")
        rows = list(reader)
    seen, accepted, failures = set(), [], []
    for i, r in enumerate(rows, 1):
        get = lambda k: (r.get(fields[k]) or "").strip() if k in fields else ""
        email, phone = get("email").lower(), clean_phone(get("phone"), country)
        base = {"row": i, "name": get("name"), "email": email,
                "phone": get("phone"), "source": get("source"), "budget": get("budget")}
        if not EMAIL.match(email):
            failures.append({**base, "reason": "invalid_or_missing_email"}); continue
        if not phone:
            failures.append({**base, "reason": "invalid_or_missing_phone"}); continue
        if (email, phone) in seen:
            failures.append({**base, "reason": "duplicate"}); continue
        seen.add((email, phone))
        budget = parse_budget(get("budget"))
        accepted.append({"name": get("name"), "email": email, "phone": phone,
                         "source": get("source"), "budget": budget,
                         "route": "hot_alert_now" if budget >= hot_threshold else "normal_queue"})
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    for fname, data, cols in [
        ("cleaned_leads.csv", accepted, ["name", "email", "phone", "source", "budget", "route"]),
        ("failures.csv", failures, ["row", "reason", "name", "email", "phone", "source", "budget"])]:
        with open(out / fname, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
            w.writeheader(); w.writerows(data)
    hot = sum(1 for x in accepted if x["route"] == "hot_alert_now")
    summary = {"in": len(rows), "accepted": len(accepted), "hot": hot,
               "rejected_or_duplicate": len(failures), "crashed": 0,
               "hot_threshold": hot_threshold}
    (out / "handover.md").write_text(
        "# Handover\n\n"
        f"in={summary['in']} accepted={summary['accepted']} hot={hot} "
        f"rejected_or_duplicate={len(failures)} crashed=0\n\n"
        f"Hot threshold: {hot_threshold} (budget >= threshold -> hot_alert_now)\n"
        "Failures are in failures.csv with row + reason; no silent loss.\n"
        "Rerun: python3 scripts/rescue.py <csv> --out out/\n"
        "Watch: duplicate rate and invalid-phone rate week over week; a spike "
        "usually means a form or webhook change upstream.\n", encoding="utf-8")
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary, failures

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("input", help="leads CSV (name,email,phone,source,budget or aliases)")
    ap.add_argument("--out", default="out")
    ap.add_argument("--hot-threshold", type=int, default=50000)
    ap.add_argument("--country-code", default="852")
    ap.add_argument("--json", action="store_true", help="print summary as JSON only")
    a = ap.parse_args(argv)
    try:
        summary, failures = run(a.input, a.out, a.hot_threshold, a.country_code)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr); return 2
    if a.json:
        print(json.dumps(summary))
    else:
        print(f"in={summary['in']} accepted={summary['accepted']} hot={summary['hot']} "
              f"rejected_or_duplicate={summary['rejected_or_duplicate']} crashed=0")
        for f in failures:
            print(f"  row {f['row']}: {f['reason']}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
