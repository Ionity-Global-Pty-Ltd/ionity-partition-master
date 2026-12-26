"""Smoke tests for the Neumathway core (shared across engines)."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "neumathway"))
import core  # noqa: E402

RULES = core.load_rules()


def test_rules_load():
    ids = [r["id"] for r in RULES["rules"]]
    assert "exfat" in ids and "error-locked" in ids and "linux" in ids


def test_exfat():
    r = core.ask("what is exfat", RULES)
    assert r["rule"] == "exfat"
    assert r["suggest"] == {"fileSystem": "exFAT", "unitSize": "128KB"}


def test_unknown():
    r = core.ask("zzz qqq nonsense", RULES)
    assert r["rule"] is None


def test_error_locked():
    r = core.ask("access denied when formatting", RULES)
    assert r["rule"] == "error-locked"


def test_suggest_for_usb():
    s = core.suggest_for({"bus": "USB", "gb": 512, "boot": False, "system": False})
    assert s["fileSystem"] == "exFAT"


def test_suggest_for_boot_refuses():
    s = core.suggest_for({"bus": "NVMe", "gb": 931, "boot": True, "system": True})
    assert s["fileSystem"] is None


def test_cli_json():
    import subprocess
    out = subprocess.run([sys.executable, str(ROOT / "neumathway" / "core.py"), "--ask", "what is gpt", "--json"],
                         capture_output=True, text=True)
    assert json.loads(out.stdout)["rule"] == "gpt"
