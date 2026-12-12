"""Recalculate setup electricity with matched device intervals and continuous loads."""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

here = Path(__file__).resolve().parent
paper = here.parent
root = paper.parent
sys.path.insert(0, str(paper))
from tariff import tariff

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--output", type=Path, default=paper / "results/node_energy")
output = parser.parse_args().output
output.mkdir(parents=True, exist_ok=True)

def read(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def write(name, rows):
    with (output / name).open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def elapsed(stamp):
    day, clock = stamp.split()
    h, m = map(int, clock.split(":"))
    return (int(day[1:]) - 1) * 1440 + h * 60 + m - 480

inventory = json.loads((paper / "inputs/power.json").read_text())
power = {d["instrument"]: sum(d["components_kw"]) + d["daily_kwh"] / 24 for d in inventory}
registry = {(r["base"], r["sequence"]): r
            for r in read(root / "benchmark/setup_harness/registry.csv")}
orders = read(here / "setup_work_orders.csv")
assignments = {(r["plan"], r["batch"], r["sequence"]): r
               for r in read(here / "node_mapping.csv")}
background = ["Four-door refrigerator", "Six-door refrigerator", "Ultra-low-temperature freezer"]
scenarios = {
    "matched_nodes_only": [],
    "matched_plus_refrigeration": background,
    "matched_plus_refrigeration_and_one_chamber_proxy": background + ["Temperature and humidity chamber"],
}
matched = defaultdict(Counter)
windows = {}
checked_assignments = set()
instances = Counter()
for r in orders:
    plan = r["plan"]
    instances[plan] += 1
    base = {"A": "BASE-01", "B": "BASE-02", "C": "BASE-03"}[r["batch"][0]]
    reg = registry[base, r["sequence"]]
    assert r["unit"] == reg["unitID"]
    minutes = int(reg["equipment_min"])
    start, end = elapsed(r["start"]), elapsed(r["end"])
    windows[plan] = max(windows.get(plan, 0), end)
    assert minutes <= end - start
    key = plan, r["batch"], r["sequence"]
    instrument = ""
    if key in assignments:
        entry = assignments[key]
        checked_assignments.add(key)
        assert entry["task_id"] == reg["taskID"]
        assert int(entry["equipment_min"]) == minutes
        assert all(entry[k] == r[k] for k in ("unit", "start", "end"))
        instrument = entry["instrument"]
        if instrument:
            assert minutes > 0
            assert float(entry["power_kw"]) == power[instrument]
    if instrument:
        for minute in range(start, start + minutes):
            matched[plan][minute] += power[instrument]

assert windows == {"Reference": 10380, "SATO": 6220}
assert instances == {"Reference": 241, "SATO": 241}
assert abs(sum(matched["Reference"].values()) - sum(matched["SATO"].values())) < 1e-8
assert checked_assignments == assignments.keys()
detail, summary = [], []
anchor = datetime(2026, 12, 7, 8)
for city in ("Beijing", "Shanghai", "Guangzhou", "Shenzhen"):
    for scenario, assets in scenarios.items():
        base_kw = sum(power[a] for a in assets)
        for scope in (("setup_window", "common_173h") if assets else ("setup_window",)):
            totals = {}
            for plan in ("Reference", "SATO"):
                n = windows[plan] if scope == "setup_window" else max(windows.values())
                bins = defaultdict(lambda: [0, 0.0, 0.0])
                for m in range(n):
                    band, rate = tariff(city, anchor + timedelta(minutes=m))
                    bucket = bins[band, rate]
                    bucket[0] += 1
                    bucket[1] += matched[plan][m] / 60
                    bucket[2] += base_kw / 60
                for (band, rate), (mins, active, background_kwh) in sorted(bins.items()):
                    detail.append(dict(city=city, scenario=scenario, scope=scope, plan=plan,
                                       band=band, rate=rate, minutes=mins, node_kwh=active,
                                       continuous_kwh=background_kwh,
                                       CNY=(active + background_kwh) * rate))
                totals[plan] = (sum(a+b for _,a,b in bins.values()),
                                sum((a+b)*rate for (_,rate),(_,a,b) in bins.items()))
            e0,c0 = totals["Reference"]
            e1,c1 = totals["SATO"]
            summary.append(dict(city=city, scenario=scenario, scope=scope, continuous_kw=base_kw,
                                Reference_kwh=e0, SATO_kwh=e1, delta_kwh=e0-e1,
                                Reference_CNY=c0, SATO_CNY=c1, delta_CNY=c0-c1))
write("tariff_breakdown.csv", detail)
write("comparison.csv", summary)
