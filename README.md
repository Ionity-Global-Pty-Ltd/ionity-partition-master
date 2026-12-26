<!--
========================================================================================
AEDI - IONITY GLOBAL (PTY) LTD - FORMAT / PARTITION MASTER
Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | AEDI | Policy 986 AED
(c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
Web: https://www.ionity.co.za | Live: https://format.ionity.co.za | Brand: https://index.ionity.co.za
========================================================================================
-->

# Format — Ionity Partition Master

**Disk & partition manager for Windows, Linux, macOS and WSL** — a product of **Ionity Global (Pty) Ltd**.

> *Building Tomorrow, Today. Proudly South African.*

**Live site:** https://format.ionity.co.za

---

## What it does

| Capability | Description |
|---|---|
| **Disk inventory** | Lists every disk, partition, drive letter, file system, health state, bus type and boot/system flag. |
| **One-partition wipe** | Erases all partitions (including hidden EFI, System, Recovery blocks) and rebuilds the disk as one clean GPT partition. |
| **Format** | NTFS (default), exFAT or FAT32 with a custom volume label **and a custom cluster size**. |
| **Safe eject** | Removes a USB drive via the storage-removal ioctl, with a PnP-detach fallback. |
| **Guard rails** | Refuses the boot / system / read-only disk; requires a typed `WIPE` or `FORMAT` confirmation. |
| **Neumathway guide** | A local neuro-symbolic guide that answers questions about file systems, cluster sizes, wiping, GPT and safety — and recommends the right choice for the disk it is looking at. |
| **Three engines** | `PartitionMaster.ps1` (Windows), `format.sh` (Linux / macOS / WSL), `Format.exe` (Windows console front-end) — one engine, one truth. |

## File systems & cluster sizes

| File system | Default cluster | Range | Best for |
|---|---|---|---|
| **NTFS** | 4 KB | 512 B → 64 KB | Windows system and data disks; journaling, permissions, compression |
| **exFAT** | 128 KB | 512 B → 1 MB | Large USB drives and cards shared with macOS / Linux |
| **FAT32** | 32 KB | 512 B → 32 KB | Firmware, cameras, media players, BIOS updates (32 GB / 4 GB limits) |

FAT32 caps a volume at 32 GB and a file at 4 GB. exFAT has no 4 GB file limit and no journal — eject safely. NTFS is the right pick when the disk stays on Windows.

## Neumathway — the local guide

Ask from the CLI:

```powershell
.\PartitionMaster.ps1 -Ask "which file system for a usb drive"
.\PartitionMaster.ps1 -Ask "what is a cluster size"
.\PartitionMaster.ps1 -Ask "is it safe to wipe disk 8"
```

The guide is a small **neuro-symbolic** engine: an explicit rule graph over the facts read from the disk stack, with weighted term scoring over a local corpus. It runs entirely on the machine — no network, no model download, no data leaves the device. It also runs inside the menu and before a wipe, where it suggests a file system from the disk's bus and size.

## Icon pack

The complete Ionity icon set ships in the repo:

| Path | Contents |
|---|---|
| `icons/svg/` | Vector masters: 512, 1024, 256, 64, monochrome |
| `icons/uniform/` | Canonical square set: 16 → 1024 px (site, PWA, store) |
| `icons/png/` | Full PNG set |
| `icons/ico/` | Windows `.ico` (16→256 multi-res + per-size) |
| `icons/web/` | WebP + favicon |
| `icons/ios/` | iOS home-screen set (`AppIcon-*.png` + `Contents.json`) |
| `icons/android/` | Adaptive layers + mipmaps (mdpi → xxxhdpi) |
| `icons/spec.json` | Size → file → usage map |

Regenerate: `python scripts/generate_icons.py` (Python 3 + Pillow). Also published in `ionity-assets` under `brand/product-marks/format/`.

## Install & run

```powershell
# Windows (PowerShell)
.\PartitionMaster.ps1 -List
.\PartitionMaster.ps1 -Wipe 8 -Label "2ND 512" -FileSystem exFAT -UnitSize 128KB
.\PartitionMaster.ps1 -Format G -Label "DATA" -FileSystem FAT32 -UnitSize 32KB
.\PartitionMaster.ps1 -Eject -DiskNumber 8
.\PartitionMaster.ps1 -Ask "what is exfat"
```

```powershell
# Windows console front-end (dist\Format.exe beside PartitionMaster.ps1)
dist\Format.exe -List
dist\Format.exe -Wipe 8 -Label "2ND 512" -FileSystem NTFS
dist\Format.exe --terms
```

```bash
# Linux / macOS / WSL
./format.sh --list
./format.sh --wipe /dev/sdb exfat "2ND 512"
./format.sh --format /dev/sdb1 ext4 "DATA"
./format.sh --ask "which file system for a usb drive"
```

Windows PowerShell 5.1+ or PowerShell 7+. Destructive operations self-elevate through UAC.

## Terms (short)

- **As is.** No warranty of any kind, express or implied. Use at your own risk.
- **Data loss.** Wiping and formatting erase all data on the selected disk — permanently, without recovery. Back up to a different disk first.
- **Your responsibility.** You choose the disk, the file system, the cluster size and the label.
- **No liability.** Ionity Global (Pty) Ltd, Antwerp Designs and the author are not liable for direct or indirect damage, data loss, lost profit or lost time, to the extent permitted by law.

Full terms: the website's **Terms and conditions** section, and `LICENSE`.

## Repository layout

```text
partition-master/
├─ PartitionMaster.ps1          # Windows engine + Neumathway
├─ format.sh                    # Linux / macOS / WSL engine
├─ Format.bat                   # double-click launcher
├─ dist/                        # Format.exe + engine + bash copy
├─ src/Format.cs                # .exe console front-end (compiled with csc)
├─ site/                        # format.ionity.co.za (Firebase Hosting)
├─ assets/                      # wordmark, preview, hero card
├─ icons/                       # SVG / PNG / ICO / WebP / iOS / Android
├─ docs/                        # BRAND.md, ICON-PACK.md
├─ scripts/                     # generators + helpers
├─ manifest.json
├─ LICENSE · SECURITY.md · README.md
└─ .github/workflows/validate.yml
```

## Licence

Governed by **Policy 986 AED** — see [`LICENSE`](LICENSE). Code and icons are released under **CC BY-NC-SA 4.0** where stated, with attribution required. All Ionity marks, wordmarks and product identity remain property of Ionity Global (Pty) Ltd — TM2.

---

*(c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2 · Policy 986 AED · Building Tomorrow, Today.*

## AI in the loop — Neumathway

\scripts/ai_in_the_loop.py\ is the agent layer. It reads the disk list, asks the
same rule graph the engines use, and can expose it as an MCP tool
(\python scripts/ai_in_the_loop.py --mcp --port 8000\, then POST JSON-RPC to
\/mcp\). It never wipes or formats — it only advises.

\\\ash
python scripts/ai_in_the_loop.py --ask "what is a cluster size"
python scripts/ai_in_the_loop.py --disk 3
python scripts/ai_in_the_loop.py --list --json
\\\

\mcp.json\ describes the tool for the Ionity MCP hub. The hub at mcp.ionity.co.za is
a Cloudflare Worker with its own deploy pipeline; this repo only declares the endpoint.


## Neumathway is cross-platform

One brain, every engine:

```
neumathway/rules.json   the rule graph (file systems, cluster sizes, wipe, GPT, errors: locked/dirty, linux, macos)
neumathway/core.py      the neuro-symbolic core (rule scoring + confidence + JSON output)
```

| Engine | How it calls the guide |
|---|---|
| PowerShell (PartitionMaster.ps1) | `python neumathway/core.py --ask "..."`; falls back to rules.json |
| bash (format.sh) | `python3 neumathway/core.py --ask "..."` |
| Format.exe | forwards to the PowerShell engine |
| MCP (scripts/ai_in_the_loop.py) | imports `neumathway.core` |
| Any agent | `python neumathway/core.py --ask "..." --json` |

Windows, Linux, macOS and WSL all read the same `rules.json`. No network, no model files.

```bash
python neumathway/core.py --ask "access denied when formatting" --json
python3 -m pytest tests/test_neumathway.py -q
```
