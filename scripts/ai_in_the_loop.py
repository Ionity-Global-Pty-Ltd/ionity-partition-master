#!/usr/bin/env python3
"""
Format - Ionity Partition Master : AI in the loop (Neumathway)
================================================================
A tiny agent layer that sits between you and the disk tools.

What it does
------------
1. Reads the real disk list (Windows: PowerShell Get-Disk; Unix: lsblk).
2. Runs Neumathway (rule graph + weighted term scoring) to recommend a
   file system + cluster size for the disk you are about to wipe, or to
   answer any question about file systems, cluster sizes, GPT and safety.
3. Can expose the guidance over MCP (streamable HTTP) through the Ionity
   MCP hub, or answer directly in the CLI so it works offline.

This file never wipes or formats anything by itself. It only advises.
The operator still runs PartitionMaster.ps1 / format.sh as before.

Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | Policy 986 AED
(c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
"""
from __future__ import annotations

import argparse
import json
import platform
import shutil
import subprocess
import sys

VERSION = "2.0.0"

# ---------------------------------------------------------------- Neumathway rules
# Same corpus as the engines. Symbolic rules keyed by term lists.
RULES = [
    (["fat32", "compatible", "firmware", "camera", "media", "bios"],
     "FAT32 is the most compatible file system. It works on firmware, cameras, media players and BIOS updates. It cannot hold a single file larger than 4 GB and a volume cannot exceed 32 GB.",
     "FAT32", "32KB"),
    (["exfat", "usb", "macos", "linux", "large", "card", "share"],
     "exFAT is made for large USB drives and cards shared between Windows, macOS and Linux. No 4 GB file limit. No journaling, so always eject safely.",
     "exFAT", "128KB"),
    (["ntfs", "windows", "journal", "permission", "compress", "system"],
     "NTFS is the Windows file system: journaling, permissions, compression, encryption and large volumes. Pick it for Windows system and data disks.",
     "NTFS", "4KB"),
    (["which", "pick", "choose", "file", "system", "best", "recommend"],
     "For a Windows system or data disk use NTFS. For a USB drive shared with macOS or Linux use exFAT. For firmware, cameras or BIOS updates use FAT32.",
     "NTFS", "4KB"),
    (["wipe", "delete", "partition", "recovery", "efi", "gpt", "erase", "clean"],
     "Wipe deletes every partition on the chosen disk, including hidden EFI, System and Recovery blocks, then creates one clean GPT partition. Everything on the disk is lost.",
     "NTFS", "4KB"),
    (["safe", "backup", "undo", "risk", "danger", "protect", "boot"],
     "Wipe is destructive and impossible to undo. The tool refuses the boot, system and read-only disk. A backup on another disk is the only protection.",
     "NTFS", "4KB"),
    (["cluster", "unit", "block", "size", "allocation", "slack"],
     "Cluster size is the smallest block the file system writes. 4 KB suits NTFS. exFAT can use 128 KB or larger for big media files. Too small wastes space, too large wastes slack on small files.",
     "exFAT", "128KB"),
    (["boot", "system", "windows", "refuse", "blocked", "start"],
     "Clearing the Windows system disk would leave the machine unable to start. Format refuses the boot, system and read-only disk before any command runs.",
     "NTFS", "4KB"),
    (["eject", "usb", "remove", "unplug", "safe", "disk"],
     "Use Eject and pass the disk number or the drive letter. The tool asks Windows to remove the device safely and falls back to detaching the disk.",
     "exFAT", "128KB"),
    (["gpt", "mbr", "partition", "table", "style", "modern"],
     "GPT is the modern partition table. It supports large disks and many partitions. Format rebuilds the disk as GPT on wipe.",
     "NTFS", "4KB"),
]


def score(text: str, keys: list[str]) -> int:
    t = text.lower()
    return sum(3 if len(k) > 4 else 1 for k in keys if k in t)


def ask(question: str) -> dict:
    q = question.strip().lower()
    best, best_s = None, 0
    for keys, answer, fs, unit in RULES:
        s = score(q, keys)
        if s > best_s:
            best_s, best = s, (keys, answer, fs, unit)
    if best and best_s >= 2:
        keys, answer, fs, unit = best
        return {
            "question": question,
            "answer": answer,
            "suggest": {"fileSystem": fs, "unitSize": unit},
            "matched": [k for k in keys if k in q],
            "confidence": round(min(1.0, best_s / (3.0 * len(keys)) + 0.2), 2),
        }
    return {
        "question": question,
        "answer": "I do not have a rule for that yet. Ask about file systems, cluster size, wiping, GPT or ejecting a USB drive.",
        "suggest": None,
        "matched": [],
        "confidence": 0.0,
    }


# ---------------------------------------------------------------- disk facts
def list_disks() -> list[dict]:
    """Read-only disk inventory. Never writes."""
    if platform.system() == "Windows":
        try:
            ps = shutil.which("pwsh") or shutil.which("powershell")
            if not ps:
                return []
            script = (
                "Get-Disk | Sort-Object Number | ForEach-Object { "
                "$p = Get-Partition -DiskNumber $_.Number -ErrorAction SilentlyContinue; "
                "[pscustomobject]@{ disk=$_.Number; model=$_.FriendlyName; gb=[math]::Round($_.Size/1GB,1); "
                "style=$_.PartitionStyle; bus=$_.BusType; boot=$_.IsBoot; system=$_.IsSystem; parts=@($p).Count } "
                "} | ConvertTo-Json -Compress"
            )
            out = subprocess.run([ps, "-NoProfile", "-Command", script], capture_output=True, text=True, timeout=30)
            data = json.loads(out.stdout or "[]")
            if isinstance(data, dict):
                data = [data]
            return data
        except Exception:
            return []
    else:
        try:
            out = subprocess.run(["lsblk", "-J", "-o", "NAME,SIZE,TYPE,FSTYPE,LABEL"],
                                 capture_output=True, text=True, timeout=30)
            j = json.loads(out.stdout or "{}")
            rows = []
            for i, d in enumerate(j.get("blockdevices", [])):
                rows.append({"disk": i, "model": d.get("name"), "size": d.get("size"),
                             "type": d.get("type"), "bus": "usb" if "usb" in str(d).lower() else "sata"})
            return rows
        except Exception:
            return []


def suggest_for(disk: dict) -> dict:
    """Symbolic recommendation from disk facts (Never guesses about content)."""
    bus = str(disk.get("bus", "")).lower()
    gb = float(disk.get("gb") or 0)
    if disk.get("boot") or disk.get("system"):
        return {"fileSystem": None, "unitSize": None,
                "reason": "Boot/system disk. Format refuses this disk."}
    if "usb" in bus:
        if gb >= 64:
            return {"fileSystem": "exFAT", "unitSize": "128KB",
                    "reason": f"USB {gb:g} GB: exFAT for shared media, or NTFS if Windows-only."}
        return {"fileSystem": "exFAT", "unitSize": "128KB",
                "reason": f"USB {gb:g} GB: exFAT for shared use; FAT32 for firmware/cameras."}
    if gb >= 256:
        return {"fileSystem": "NTFS", "unitSize": "4KB",
                "reason": f"Internal {gb:g} GB: NTFS with 4 KB clusters is the usual choice."}
    return {"fileSystem": "NTFS", "unitSize": "4KB", "reason": "Small internal disk: NTFS."}


# ---------------------------------------------------------------- MCP server (optional)
def serve_mcp(port: int = 8000) -> None:
    """Tiny streamable-HTTP MCP endpoint for the Ionity MCP hub (mcp.ionity.co.za/format/mcp).

    Tool: format_guide -> runs Neumathway over a question.
    Routes to the same ask() the CLI uses. No disk changes.
    """
    from http.server import BaseHTTPRequestHandler, HTTPServer

    class H(BaseHTTPRequestHandler):
        def _send(self, code: int, obj: dict) -> None:
            body = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path in ("/", "/health"):
                self._send(200, {"ok": True, "service": "ionity-format", "version": VERSION,
                                 "tool": "format_guide"})
            else:
                self._send(404, {"ok": False})

        def do_POST(self) -> None:
            try:
                n = int(self.headers.get("Content-Length", "0"))
                req = json.loads(self.rfile.read(n) or b"{}")
            except Exception:
                self._send(400, {"error": "bad json"})
                return
            method = req.get("method")
            rid = req.get("id")
            if method == "initialize":
                self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {
                    "protocolVersion": "2025-10-17", "serverInfo": {"name": "ionity-format-guide",
                                                                     "version": VERSION},
                    "capabilities": {"tools": {}}}})
            elif method == "tools/list":
                self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {"tools": [{
                    "name": "format_guide",
                    "description": "Neumathway guide for Format: recommends a file system and cluster size for a disk, or answers questions about NTFS, exFAT, FAT32, wiping, GPT and eject.",
                    "inputSchema": {"type": "object", "properties": {
                        "question": {"type": "string"}}, "required": ["question"]}}]}})
            elif method == "tools/call":
                args = req.get("params", {}).get("arguments", {})
                result = ask(args.get("question", ""))
                self._send(200, {"jsonrpc": "2.0", "id": rid,
                                 "result": {"content": [{"type": "text", "text": json.dumps(result)}]}})
            else:
                self._send(200, {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "not found"}})

    print(f"Neumathway MCP listening on http://127.0.0.1:{port}/mcp")
    HTTPServer(("127.0.0.1", port), H).serve_forever()


# ---------------------------------------------------------------- CLI
def main() -> int:
    ap = argparse.ArgumentParser(prog="ai_in_the_loop", description="Format - Neumathway guide (AI in the loop)")
    ap.add_argument("--ask", "-q", help="ask Neumathway a question")
    ap.add_argument("--disk", type=int, help="ask for a recommendation for a disk number")
    ap.add_argument("--list", action="store_true", help="list disks")
    ap.add_argument("--mcp", action="store_true", help="serve the MCP tool on a local port")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.mcp:
        serve_mcp(a.port)
        return 0
    if a.list:
        rows = list_disks()
        print(json.dumps(rows, indent=2) if a.json else _table(rows))
        return 0
    if a.disk is not None:
        rows = list_disks()
        d = next((r for r in rows if r.get("disk") == a.disk), None)
        if not d:
            print(f"No disk {a.disk}. Use --list.")
            return 1
        s = suggest_for(d)
        print(json.dumps(s, indent=2) if a.json else f"Disk {a.disk} {d.get('model')}: {s['fileSystem']} {s['unitSize']} - {s['reason']}")
        return 0
    if a.ask:
        r = ask(a.ask)
        print(json.dumps(r, indent=2) if a.json else f"\n  NEUMATHWAY  {r['answer']}\n  suggest: {r['suggest']}")
        return 0

    ap.print_help()
    return 0


def _table(rows: list[dict]) -> str:
    if not rows:
        return "No disks found (or lsblk/Get-Disk unavailable)."
    out = []
    for r in rows:
        out.append("  disk {disk}  {model}  {gb} GB  {bus}".format(**{k: r.get(k, "") for k in ("disk", "model", "gb", "bus")}))
    return "\n".join(out)


if __name__ == "__main__":
    sys.exit(main())
