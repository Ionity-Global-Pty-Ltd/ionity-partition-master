<!--
========================================================================================
AEDI - IONITY GLOBAL (PTY) LTD - PARTITION MASTER
Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | AEDI | Policy 986 AED
(c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
Web: https://www.ionity.today | Ref: https://www.ionity.co.za | Index: https://index.ionity.co.za
========================================================================================
-->

# Ionity Partition Master

**Disk & partition manager for Microsoft Windows** — a product of **Ionity Global (Pty) Ltd**.

> *Building Tomorrow, Today.*
> Ionity Global (Pty) Ltd — AEDI (Antwerp Ecosystems Designs Ionity) — Antwerp Designs

---

## What it does

| Capability | Description |
|---|---|
| **Disk inventory** | Enumerate every disk, partition, drive letter, file system, health, bus type and boot/system flags. |
| **One-partition wipe** | Erase all partitions on a disk (including hidden/EFI/System/Recovery) and rebuild it as a single clean GPT partition. |
| **Format** | NTFS (default), exFAT or FAT32 with a custom volume label. |
| **Safe eject** | Remove a USB drive via the storage-removal ioctl, with a PnP-detach fallback. |
| **Guard rails** | Refuses to touch the boot / system / read-only disk and requires typed `WIPE` confirmation. |

Partition Master is **independent** of any third-party commercial partitioning product and is **not affiliated** with European EV-charging network IONITY GmbH (`ionity.com`).

## Brand

Governed by the Ionity Global design system — **`index.ionity.co.za`** (`ionity-tokens.json` v1.1.0).

| Token | Hex | Role |
|---|---|---|
| `--ionity-brand-purple` | `#5746E3` | Primary |
| `--ionity-brand-teal` | `#00D4B8` | Secondary |
| `--ionity-brand-cyan` | `#00D2FF` | Web accent |
| `--ionity-brand-c6ff` | `#00C6FF` | PWA theme colour |
| `--ionity-surface-bg` | `#0B0D12` | Canvas |
| `--ionity-surface-surface-1` | `#151922` | Cards / panels |
| `--ionity-surface-border` | `#242B38` | Hairlines |
| `--ionity-surface-ink` | `#06061E` | AEDI mark field |
| `--ionity-text-default` | `#E7EBF2` | Body text |
| `--ionity-text-muted` | `#8B93A4` | Secondary text |

**Brand gradient** `linear-gradient(90deg, #5746E3 0%, #00D4B8 50%, #00D2FF 100%)`.

### The mark

The Partition Master icon is an **Ionity node orb** (the brand orbit ring + a focal node) sitting above a **four-plate partition stack**, with the active partition highlighted in brand teal. It ships as a full icon pack (SVG → PNG → ICO → WebP).

![Icon pack preview](assets/icon-pack-preview.png)

## Icon pack

| Path | Contents |
|---|---|
| `icons/svg/` | Vector sources: `partition-master.svg` (512), `-1024`, `-256`, `-64`, `-mono` |
| `icons/png/` | Raster exports: 16, 24, 32, 48, 64, 128, 256, 512, 1024 px |
| `icons/ico/` | Windows icons: per-size `.ico` files + multi-resolution `partition-master.ico` (16→256) |
| `icons/web/` | PWA / web icons: `.webp` (64→512) + `favicon.ico` |
| `assets/partition-master-wordmark.svg` | Horizontal lockup: node mark + IONITY / PARTITION MASTER |
| `assets/icon-pack-preview.png` | Size-sheet preview (1280×720) |

Regenerate the whole pack at any time:

```console
python scripts/generate_icons.py
```

> Requires Python 3 with Pillow (`pip install pillow`). The SVGs are hand-authored and do not depend on the script.

## Install & run

```powershell
# Show every disk and partition (read-only)
.\PartitionMaster.ps1 -List

# Interactive menu
.\PartitionMaster.ps1

# Wipe a disk to ONE clean partition (types WIPE to confirm)
.\PartitionMaster.ps1 -Wipe 8 -Label "2ND 512" -FileSystem NTFS

# Safely eject a USB disk
.\PartitionMaster.ps1 -Eject -DiskNumber 8
```

Windows PowerShell 5.1+ or PowerShell 7+. Destructive operations self-elevate via UAC when needed.

## Repository layout

```text
partition-master/
├─ PartitionMaster.ps1          # The application (interactive + CLI)
├─ PartitionMaster.bat          # Double-click launcher (Windows)
├─ manifest.json                # Ionity brand-manifest
├─ LICENSE                      # Policy 986 AED / AED 900 / CC BY-NC-SA 4.0
├─ SECURITY.md                  # Security & responsible-use policy
├─ README.md
├─ assets/
│  ├─ partition-master-wordmark.svg
│  └─ icon-pack-preview.png
├─ icons/                       # SVG / PNG / ICO / WebP icon pack
├─ docs/
│  ├─ BRAND.md
│  └─ ICON-PACK.md
├─ scripts/
│  └─ generate_icons.py
└─ .github/workflows/
   └─ validate.yml              # Icon-pack + brand validation
```

## Licence

Governed by **Policy 986 AED** — see [`LICENSE`](LICENSE). Code and icons are released for open use under **CC BY-NC-SA 4.0** where stated, with attribution required. All Ionity marks, wordmarks and product identity remain property of Ionity Global (Pty) Ltd — TM2.

---

*(c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2 · Policy 986 AED · Building Tomorrow, Today.*
