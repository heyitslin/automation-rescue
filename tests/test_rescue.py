import csv, json, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from rescue import run, clean_phone, parse_budget, map_fields

def test_sample(tmp_path):
    s, f = run(ROOT / "examples/sample_leads.csv", tmp_path)
    assert s == {"in": 12, "accepted": 7, "hot": 4, "rejected_or_duplicate": 5,
                 "crashed": 0, "hot_threshold": 50000}
    assert [x["reason"] for x in f].count("duplicate") == 2
    assert (tmp_path / "cleaned_leads.csv").exists()
    assert json.loads((tmp_path / "summary.json").read_text())["hot"] == 4

def test_aliases_and_budget(tmp_path):
    p = tmp_path / "in.csv"
    p.write_text("Full Name,Email Address,Mobile,Lead Source,Budget HKD\n"
                 "A,a@x.com,+852 9123 4567,web,\"HK$80,000\"\n")
    s, _ = run(p, tmp_path / "out")
    assert s["accepted"] == 1 and s["hot"] == 1

def test_units():
    assert clean_phone("+852 9123-4567") == "91234567"
    assert clean_phone("123") == ""
    assert parse_budget("HK$1,200") == 1200 and parse_budget("n/a") == 0
    assert map_fields(["Email Address"]) == {"email": "Email Address"}

def test_cli_json(tmp_path):
    r = subprocess.run([sys.executable, str(ROOT / "scripts/rescue.py"),
                        str(ROOT / "examples/sample_leads.csv"),
                        "--out", str(tmp_path), "--json"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and json.loads(r.stdout)["in"] == 12
