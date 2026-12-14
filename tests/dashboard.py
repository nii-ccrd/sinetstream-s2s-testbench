"""Run from this checkout. Only the synthetic examples below are used."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
config = json.loads((root / "s2s/subscribers/tracker-dashboard/v1/dashboard.json").read_text())
panels = config["audiences"]
assert panels["spectator"]["default"] and config["presentation"]=="dashboard"
assert all(not panels[k]["default"] for k in ("athlete","coach"))
assert set(panels["spectator"]["panels"]) <= {"track", "video", "players"}
assert "players" in panels["coach"]["panels"]
import hashlib
assert hashlib.sha256((root / "s2s/subscribers/tracker-dashboard/v1/analysis.js").read_bytes()).hexdigest()==config["sha256"]
values = {}
for d in config["inputs"]:
    assert d["message_types"] == ["periodic"]
    folder = root / "s4s" / d["profile"].split("/", 1)[1] / "examples"
    fixes = set()
    for example in folder.glob("*.json"):
        sample = json.loads(example.read_text())
        assert sample["topic"].startswith("s4s/v1/" + d["profile"] + "/")
        for record in sample["payload"]:
            if record["n"] == "gps/fix":
                fixes.add(record["v"])
            values[record["n"]] = record.get("u")
    assert fixes == {0, 1}
for signal in config["signals"]:
    assert len(signal["axes"]) == 3
    assert all(values[key] == signal["unit"] for key in signal["axes"])
print("testbench dashboards and S4S fixtures OK")
