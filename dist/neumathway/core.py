#!/usr/bin/env python3
"""
Neumathway - the shared, cross-platform guide for Format (Ionity Partition Master)
==================================================================================
One rule graph, one code path, every engine on every platform:

  PowerShell engine -> calls  python neumathway/core.py --ask "..."
  bash engine       -> calls  python3 neumathway/core.py --ask "..."
  Format.exe        -> forwards to the PowerShell engine (Windows)
  MCP server        -> scripts/ai_in_the_loop.py imports ask() from here
  Site              -> copies the same rules as JSON for reference

Rules live in rules.json beside this file. The engine is neuro-symbolic:
  * symbolic  - an explicit rule graph over file-system facts
  * neural-ish - weighted term overlap over each rule's key list, so natural
                 questions match the right rule with no network and no model files.

Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | Policy 986 AED
(c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2

Exit codes: 0 ok, 2 no rule matched, 3 bad usage, 4 rules file missing.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RULES_FILE = HERE / "rules.json"
VERSION = "2.1.0"


def load_rules(path: Path = RULES_FILE) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _score(text: str, keys: list[str]) -> int:
    t = text.lower()
    return sum(3 if len(k) > 4 else 1 for k in keys if k in t)


# A single unambiguous key (e.g. "gpt", "exfat", "ext4") is a strong signal on its own.
STRONG_KEYS = {"gpt", "mbr", "exfat", "ntfs", "fat32", "ext4", "apfs", "hfs"}


def ask(question: str, rules: dict | None = None) -> dict:
    """Return a structured answer: text, matched rule, suggested FS + unit, confidence."""
    rules = rules or load_rules()
    q = (question or "").strip().lower()
    if not q:
        return {"question": question, "answer": "", "rule": None, "suggest": None,
                "matched": [], "confidence": 0.0}

    for intent in rules.get("intents", []):
        if re.search(intent["pattern"], q, re.I):
            return {"question": question, "answer": intent["answer"], "rule": intent["id"],
                    "suggest": None, "matched": [], "confidence": 1.0}

    best, best_score = None, 0
    for rule in rules.get("rules", []):
        s = _score(q, rule["keys"])
        if s > best_score:
            best_score, best = s, rule

    strong = best is not None and any(k in q for k in best.get("keys", []) if k in STRONG_KEYS)
    if best is None or (best_score < 2 and not strong):
        return {"question": question,
                "answer": "I do not have a rule for that yet. Ask about file systems, cluster size, wiping, GPT, errors or ejecting a USB drive.",
                "rule": None, "suggest": None, "matched": [], "confidence": 0.0}

    matched = [k for k in best["keys"] if k in q]
    conf = min(1.0, best_score / (3.0 * max(1, len(matched))) + 0.15) if matched else 0.0
    suggest = None
    if best.get("fileSystem"):
        suggest = {"fileSystem": best["fileSystem"], "unitSize": best.get("unitSize")}
    return {"question": question, "answer": best["answer"], "rule": best["id"],
            "suggest": suggest, "matched": matched, "confidence": round(conf, 2)}


def suggest_for(disk: dict) -> dict:
    """Symbolic recommendation from disk facts only. Never guesses disk contents."""
    bus = str(disk.get("bus", "")).lower()
    gb = float(disk.get("gb") or 0)
    if disk.get("boot") or disk.get("system"):
        return {"fileSystem": None, "unitSize": None,
                "reason": "Boot or system disk. Format refuses this disk."}
    if "usb" in bus:
        if gb >= 64:
            return {"fileSystem": "exFAT", "unitSize": "128KB",
                    "reason": f"USB disk, {gb:g} GB: exFAT for shared media, or NTFS if Windows-only."}
        return {"fileSystem": "FAT32", "unitSize": "32KB",
                "reason": f"USB disk, {gb:g} GB: FAT32 for firmware and cameras, exFAT for shared files."}
    if gb >= 256:
        return {"fileSystem": "NTFS", "unitSize": "4KB",
                "reason": f"Internal disk, {gb:g} GB: NTFS with 4 KB clusters is the usual choice."}
    return {"fileSystem": "NTFS", "unitSize": "4KB", "reason": "Small internal disk: NTFS."}


def format_answer(result: dict, color: bool = True) -> str:
    cyan = "\033[38;5;45m" if color else ""
    dim = "\033[2m" if color else ""
    reset = "\033[0m" if color else ""
    lines = ["", f"{cyan}NEUMATHWAY{reset}  -  local guide", f"  {result['answer']}"]
    if result.get("suggest"):
        s = result["suggest"]
        lines.append(f"  {dim}suggest: {s['fileSystem']}  {s['unitSize']}{reset}")
    if result.get("matched"):
        lines.append(f"  {dim}matched: {', '.join(result['matched'])}{reset}")
    return "\n".join(lines)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="neumathway", description="Neumathway guide for Format (Ionity Partition Master)")
    ap.add_argument("--ask", "-q", help="ask a question")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--list-rules", action="store_true", help="print the rule ids")
    ap.add_argument("--version", action="store_true")
    a = ap.parse_args(argv)

    if a.version:
        print(f"Neumathway {VERSION}")
        return 0
    try:
        rules = load_rules()
    except FileNotFoundError:
        print("Neumathway: rules.json not found beside core.py", file=sys.stderr)
        return 4
    if a.list_rules:
        print("\n".join(r["id"] for r in rules.get("rules", [])))
        return 0
    if not a.ask:
        ap.print_help()
        return 3
    r = ask(a.ask, rules)
    if a.json:
        print(json.dumps(r, ensure_ascii=False))
    else:
        print(format_answer(r, color=sys.stdout.isatty()))
    return 0 if r["rule"] else 2


if __name__ == "__main__":
    sys.exit(main())
