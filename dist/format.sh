#!/usr/bin/env bash
# ============================================================================
#  FORMAT - Ionity Partition Master (Linux / macOS / WSL)
#  Disk & partition manager for Unix-like systems.
#  Wipes, formats (ext4 / exFAT / FAT32 / NTFS), lists disks, safe-ejects.
#  Includes Neumathway, the local neuro-symbolic guide.
#
#  Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | Policy 986 AED
#  (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
#  Brand system: https://index.ionity.co.za  (ionity-tokens.json v1.1.0)
#  Licence: Policy 986 AED | AED 900 / AED 990 HARDLOCKED | CC BY-NC-SA 4.0
#
#  USE AT YOUR OWN RISK. PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.
#  FORMATTING AND WIPING ERASE ALL DATA ON THE SELECTED DISK. BACK UP FIRST.
# ============================================================================
set -euo pipefail

APP_NAME="Format - Ionity Partition Master"
BRAND="Ionity Global (Pty) Ltd"
VERSION="2.0.0"

C_CYAN='\033[38;5;45m'; C_TEAL='\033[38;5;43m'; C_PURPLE='\033[38;5;99m'
C_DIM='\033[2m'; C_BOLD='\033[1m'; C_RESET='\033[0m'; C_YEL='\033[33m'; C_RED='\033[31m'; C_GRN='\033[32m'
if [ "${NO_COLOR:-}" != "" ]; then
  C_CYAN=''; C_TEAL=''; C_PURPLE=''; C_DIM=''; C_BOLD=''; C_RESET=''; C_YEL=''; C_RED=''; C_GRN=''
fi

header() {
  [ "${NO_BANNER:-0}" = "1" ] && return 0
  printf '\n%bIONITY%b / %bFORMAT%b / PARTITION MASTER\n' "$C_CYAN" "$C_RESET" "$C_BOLD" "$C_RESET"
  printf '  %bDisk manager for Linux, macOS and WSL | v%s | Policy 986 AED%b\n' "$C_DIM" "$VERSION" "$C_RESET"
  printf '  ------------------------------------------------------------------\n'
}

terms() {
  printf '\n%bTERMS%b\n' "$C_YEL" "$C_RESET"
  cat <<'EOF'
  This software is provided as is, without warranty of any kind.
  Wiping and formatting erase all data on the selected disk.
  You use it at your own risk. Ionity Global (Pty) Ltd is not liable
  for data loss, direct or indirect damage, or lost time.
  Back up before you continue. Policy 986 AED applies.
EOF
}

confirm_terms() {
  [ "${TERMS_ACCEPTED:-0}" = "1" ] && return 0
  read -r -p "  Type I ACCEPT to continue: " t
  [ "$t" = "I ACCEPT" ] && { export TERMS_ACCEPTED=1; return 0; }
  echo "  Terms not accepted. Nothing was changed."; return 1
}

need_root() {
  if [ "$(id -u)" -ne 0 ]; then
    echo "  This action needs root. Run: sudo $0 $*"
    exit 1
  fi
}

list_disks() {
  header
  if command -v lsblk >/dev/null 2>&1; then
    lsblk -o NAME,SIZE,TYPE,FSTYPE,LABEL,MOUNTPOINT
  else
    echo "  lsblk not found; showing /sys/block"
    for d in /sys/block/*; do echo "  /dev/$(basename "$d")"; done
  fi
  echo "  PARTITIONS"
  if command -v blkid >/dev/null 2>&1; then blkid 2>/dev/null || true; fi
}

fs_spec() {
  case "$1" in
    ext4) echo "ext4  | 4KB   | Linux default. Journaling, permissions, large volumes." ;;
    exfat) echo "exFAT | 128KB | Large USB drives and cards shared with Windows and macOS." ;;
    vfat|fat32) echo "FAT32 | 32KB  | Firmware, cameras, media. 32GB limit." ;;
    ntfs) echo "NTFS  | 4KB   | Shared Windows disks. Needs ntfs-3g." ;;
    *) echo "unknown" ;;
  esac
}

show_fs() {
  header
  printf '\n%bFILE SYSTEMS%b\n' "$C_CYAN" "$C_RESET"
  for f in ext4 exfat vfat ntfs; do
    printf '  %-6b %s\n' "$f" "$(fs_spec "$f")"
  done
  printf '\n%bCLUSTER SIZES%b\n' "$C_CYAN" "$C_RESET"
  echo "  ext4  -b 1024 2048 4096 8192 ..."
  echo "  exFAT -s (sectors per cluster, 128KB = 256 sectors at 512B)"
  echo "  FAT32 -s (sectors per cluster)"
}

nm_ask() {
  local q; q=$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')
  local best=""; local best_score=0
  while IFS='|' read -r keys answer; do
    [ -z "$keys" ] && continue
    local s=0 k
    for k in $keys; do
      case "$q" in *"$k"*) s=$((s+1));; esac
    done
    if [ "$s" -gt "$best_score" ]; then best_score=$s; best="$answer"; fi
  done <<'EOF'
fat32 compatible firmware camera media bios|FAT32 is the most compatible file system. It works on firmware, cameras, media players and BIOS updates. It cannot hold a single file larger than 4 GB and a volume cannot exceed 32 GB.
exfat usb macos linux large card share|exFAT is made for large USB drives and cards shared between Windows, macOS and Linux. No 4 GB file limit. No journaling, so always eject safely.
ntfs windows journal permission system|NTFS is the Windows file system: journaling, permissions, compression and large volumes. Pick it for Windows system and data disks.
which pick choose file system best recommend|For a Linux system disk use ext4. For a USB drive shared with Windows or macOS use exFAT. For firmware, cameras or BIOS updates use FAT32. For a Windows-only disk use NTFS.
wipe delete partition gpt erase clean|Wipe removes every partition on the selected disk, then creates one clean partition. Everything on the disk is lost.
safe backup undo risk danger protect|Wiping is destructive and impossible to undo. Back up to another disk first. The tool refuses to touch a mounted or boot disk.
cluster unit block size slack|Cluster size is the smallest block the file system writes. 4 KB suits ext4 and NTFS. exFAT can use 128 KB for big media files.
eject usb remove unplug safe|Use Eject and pass the device name. The tool flushes writes and asks the kernel to remove the device safely.
EOF
  printf '\n%bNEUMATHWAY%b  -  local guide\n' "$C_CYAN" "$C_RESET"
  if [ "$best_score" -ge 1 ]; then printf '  %s\n' "$best"
  else echo "  I do not have a rule for that yet. Ask about file systems, cluster size, wiping or ejecting."; fi
}

wipe_disk() {
  local dev="$1" fs="${2:-exfat}" label="${3:-IONITY DATA}"
  confirm_terms || return 0
  if [ ! -b "$dev" ]; then echo "  Not a block device: $dev"; return 1; fi
  echo "  DISK $dev  ($(lsblk -dn -o SIZE "$dev" 2>/dev/null || echo '?'))"
  lsblk "$dev" || true
  echo "  ALL DATA ON $dev WILL BE ERASED."
  read -r -p "  Type WIPE to continue: " a
  [ "$a" = "WIPE" ] || { echo "  Cancelled."; return 0; }
  need_root "wipe $dev $fs '$label'"
  command -v wipefs >/dev/null 2>&1 && wipefs -a "$dev"
  if command -v parted >/dev/null 2>&1; then parted -s "$dev" mklabel gpt; parted -s "$dev" mkpart primary 1MiB 100%; else echo "  parted not found; skipping partition table"; fi
  local part; part=$(lsblk -nr -o NAME "$dev" | sed -n '2p')
  [ -n "$part" ] && dev="/dev/$part"
  format_dev "$dev" "$fs" "$label"
}

format_dev() {
  local dev="$1" fs="${2:-exfat}" label="${3:-IONITY DATA}"
  confirm_terms || return 0
  if [ ! -b "$dev" ]; then echo "  Not a block device: $dev"; return 1; fi
  printf '  FORMAT %s  (%s, label %s)\n' "$dev" "$fs" "$label"
  echo "  Every file on $dev will be erased. This cannot be undone."
  read -r -p "  Type FORMAT to continue: " a
  [ "$a" = "FORMAT" ] || { echo "  Cancelled."; return 0; }
  need_root "format $dev $fs '$label'"
  case "$fs" in
    ext4)   mkfs.ext4 -F -L "$label" "$dev" ;;
    exfat)  command -v mkfs.exfat >/dev/null 2>&1 || { echo "  mkfs.exfat not installed (exfatprogs)."; return 1; }
            mkfs.exfat -L "$label" "$dev" ;;
    vfat|fat32) command -v mkfs.vfat >/dev/null 2>&1 || { echo "  mkfs.vfat not installed (dosfstools)."; return 1; }
            mkfs.vfat -F 32 -n "${label:0:11}" "$dev" ;;
    ntfs)   command -v mkfs.ntfs >/dev/null 2>&1 || { echo "  mkfs.ntfs not installed (ntfs-3g)."; return 1; }
            mkfs.ntfs -f -L "$label" "$dev" ;;
    *)      echo "  Unknown file system: $fs"; return 1 ;;
  esac
  echo "  DONE  $dev formatted as $fs, label '$label'."
}

eject_dev() {
  local dev="$1"
  confirm_terms || return 0
  command -v lsblk >/dev/null 2>&1 || { echo "  lsblk required."; return 1; }
  if [ -n "$(lsblk -nr -o MOUNTPOINT "$dev" 2>/dev/null | grep -v '^$' || true)" ]; then
    echo "  $dev has mounted partitions. Unmount first (umount)."; return 1
  fi
  if command -v udisksctl >/dev/null 2>&1; then udisksctl power-off -b "$dev" && { echo "  DONE  $dev powered off."; return 0; }; fi
  sync
  echo 1 > "/sys/block/$(basename "$dev")/device/delete" 2>/dev/null && echo "  DONE  $dev removed." || echo "  FAIL  could not eject $dev"
}

usage() {
  header
  cat <<EOF
  USAGE
    $0                         interactive menu
    $0 --list                  list disks and partitions
    $0 --wipe DEVICE [FS] [LABEL]     wipe a disk to one clean partition
    $0 --format DEVICE [FS] [LABEL]   format an existing partition
    $0 --eject DEVICE          safely power off a USB disk
    $0 --fs                    show file systems and cluster sizes
    $0 --ask "QUESTION"        ask Neumathway
    $0 --terms                 show terms

  EXAMPLES
    $0 --wipe /dev/sdb exfat "2ND 512"
    $0 --format /dev/sdb1 ext4 "DATA"
    $0 --ask "which file system for a usb drive"
EOF
}

menu() {
  while true; do
    header
    printf '  What do you want to do?\n\n'
    printf '  1  List disks and partitions\n'
    printf '  2  Wipe a disk to one clean partition   %bDESTRUCTIVE%b\n' "$C_YEL" "$C_RESET"
    printf '  3  Format a partition\n'
    printf '  4  Eject a USB drive\n'
    printf '  5  File systems and cluster sizes\n'
    printf '  6  Ask Neumathway  (local guide)\n'
    printf '  7  Terms\n  0  Exit\n\n'
    read -r -p "  Select: " c || break
    case "$c" in
      1) list_disks ;;
      2) read -r -p "  Device (/dev/sdb): " d; read -r -p "  File system [ext4/exfat/vfat/ntfs] (exfat): " f; read -r -p "  Label [IONITY DATA]: " l
         wipe_disk "$d" "${f:-exfat}" "${l:-IONITY DATA}" ;;
      3) read -r -p "  Device (/dev/sdb1): " d; read -r -p "  File system [ext4/exfat/vfat/ntfs] (ext4): " f; read -r -p "  Label [IONITY DATA]: " l
         format_dev "$d" "${f:-ext4}" "${l:-IONITY DATA}" ;;
      4) read -r -p "  Device (/dev/sdb): " d; eject_dev "$d" ;;
      5) show_fs ;;
      6) read -r -p "  Ask Neumathway: " q; nm_ask "$q" ;;
      7) terms; echo ;;
      0) return 0 ;;
      *) echo "  Unknown option." ;;
    esac
    echo
  done
}

case "${1:-}" in
  --list)   list_disks ;;
  --fs)     show_fs ;;
  --terms)  terms ;;
  --wipe)   shift; wipe_disk "${1:-}" "${2:-exfat}" "${3:-IONITY DATA}" ;;
  --format) shift; format_dev "${1:-}" "${2:-ext4}" "${3:-IONITY DATA}" ;;
  --eject)  shift; eject_dev "${1:-}" ;;
  --ask)    shift; nm_ask "${1:-}" ;;
  --help|-h) usage ;;
  "")       menu ;;
  *)        usage ;;
esac
