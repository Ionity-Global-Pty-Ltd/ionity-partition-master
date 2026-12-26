#!/usr/bin/env python3
"""
Format - Ionity Partition Master : AI in the loop (Neumathway)
================================================================
A tiny agent layer between you and the disk tools.

Uses the shared Neumathway core (neumathway/core.py + neumathway/rules.json),
so the same rules answer in PowerShell, bash, this script and the MCP server.

  --ask "..."       ask Neumathway
  --disk N          recommend file system + cluster size from real disk facts
  --list [--json]   read-only disk inventory
  --mcp [--port]    streamable-HTTP MCP endpoint (tool: format_guide)
  --mcp-http URL    forward the question to a remote MCP hub (e.g. mcp.ionity.co.za)

It never wipes or formats. It only advises.

Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | Policy 986 AED
(c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
"""
from __future__ import annotations

import argparse
import json
import platform
import shutil
import sys
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "neumathway"))
import core as nm  # noqa: E402

VERSION = "2.1.0"


def ask(question: str) -> dict:
    return nm.ask(question)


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
            return [data] if isinstance(data, dict) else data
        except Exception:
            return []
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
    return nm.suggest_for(disk)


def _mcp_call(url: str, method: str, params: dict | None = None, rid: int = 1) -> dict:
    body = json.dumps({"jsonrpc": "2.0", "id": rid, "method": method, "params": params or {}}).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                           "Accept": "application/json, text/event-stream"})
    with urllib.request.urlopen(req, timeout=20) as r:
        raw = r.read().decode()
    # streamable HTTP may prefix data lines
    raw = "\n".join(line[5:].strip() for line in raw.splitlines() if line.startswith("data:")) or raw
    return json.loads(raw)


def serve_mcp(port: int = 8000) -> None:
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
            method, rid = req.get("method"), req.get("id")
            if method == "initialize":
                self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {
                    "protocolVersion": "2025-10-17",
                    "serverInfo": {"name": "ionity-format-guide", "version": VERSION},
                    "capabilities": {"tools": {}}}})
            elif method == "tools/list":
                self._send(200, {"jsonrpc": "2.0", "id": rid, "result": {"tools": [{
                    "name": "format_guide",
                    "description": "Neumathway guide for Format: recommends a file system and cluster size for a disk, or answers questions about NTFS, exFAT, FAT32, wiping, GPT, errors and eject.",
                    "inputSchema": {"type": "object", "properties": {"question": {"type": "string"}},
                                    "required": ["question"]}}]}})
            elif method == "tools/call":
                args = req.get("params", {}).get("arguments", {})
                result = ask(args.get("question", ""))
                self._send(200, {"jsonrpc": "2.0", "id": rid,
                                 "result": {"content": [{"type": "text", "text": json.dumps(result)}]}})
            else:
                self._send(200, {"jsonrpc": "2.0", "id": rid, "error": {"code": -32601, "message": "not found"}})

    print(f"Neumathway MCP listening on http://127.0.0.1:{port}/mcp")
    HTTPServer(("127.0.0.1", port), H).serve_forever()


def _table(rows: list[dict]) -> str:
    if not rows:
        return "No disks found (or lsblk/Get-Disk unavailable)."
    return "\n".join("  disk {disk}  {model}  {gb} GB  {bus}".format(
        **{k: r.get(k, "") for k in ("disk", "model", "gb", "bus")}) for r in rows)


def main() -> int:
    ap = argparse.ArgumentParser(prog="ai_in_the_loop", description="Format - Neumathway guide (AI in the loop)")
    ap.add_argument("--ask", "-q", help="ask Neumathway a question")
    ap.add_argument("--disk", type=int, help="recommendation for a disk number")
    ap.add_argument("--list", action="store_true", help="list disks")
    ap.add_argument("--mcp", action="store_true", help="serve the MCP tool locally")
    ap.add_argument("--mcp-http", metavar="URL", help="call a remote MCP hub tool instead of local rules")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.mcp:
        serve_mcp(a.port)
        return 0
    if a.mcp_http and a.ask:
        try:
            r = _mcp_call(a.mcp_http, "tools/call", {"name": "format_guide", "arguments": {"question": a.ask}})
            print(json.dumps(r, indent=2) if a.json else r["result"]["content"][0]["text"])
            return 0
        except Exception as e:
            print(f"MCP hub call failed: {e}", file=sys.stderr)
            return 5
    if a.list:
        rows = list_disks()
        print(json.dumps(rows, indent=2) if a.json else _table(rows))
        return 0
    if a.disk is not None:
        d = next((r for r in list_disks() if r.get("disk") == a.disk), None)
        if not d:
            print(f"No disk {a.disk}. Use --list.")
            return 1
        s = suggest_for(d)
        print(json.dumps(s, indent=2) if a.json else
              f"Disk {a.disk} {d.get('model')}: {s['fileSystem']} {s['unitSize']} - {s['reason']}")
        return 0
    if a.ask:
        r = ask(a.ask)
        print(json.dumps(r, indent=2) if a.json else nm.format_answer(r, color=sys.stdout.isatty()))
        return 0 if r["rule"] else 2

    ap.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
