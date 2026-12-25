<#
.SYNOPSIS
    Format - Ionity Partition Master (Windows)
.DESCRIPTION
    IONITY GLOBAL (PTY) LTD - Partition Master, published as "Format".
    List disks, wipe a disk to one clean partition, format it (NTFS / exFAT / FAT32 /
    custom cluster size), safe-eject USB drives - with Neumathway, the local
    neuro-symbolic guide that asks, explains and helps you choose.

    Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | Policy 986 AED
    (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
    Brand system: https://index.ionity.co.za  (ionity-tokens.json v1.1.0)
    Licence: Policy 986 AED | AED 900 / AED 990 HARDLOCKED | CC BY-NC-SA 4.0 where stated

    USE AT YOUR OWN RISK. THIS SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND.
    FORMATTING AND WIPING ERASE ALL DATA ON THE SELECTED DISK. BACK UP FIRST.

.EXAMPLE
    .\PartitionMaster.ps1
.EXAMPLE
    .\PartitionMaster.ps1 -List
.EXAMPLE
    .\PartitionMaster.ps1 -Wipe 8 -Label "2ND 512" -FileSystem exFAT -UnitSize 128KB
.EXAMPLE
    .\PartitionMaster.ps1 -Format G -FileSystem FAT32 -Label "DATA"
.EXAMPLE
    .\PartitionMaster.ps1 -Ask "what is the difference between exFAT and NTFS?"
#>
[CmdletBinding()]
param(
    [switch]$List,
    [string]$Wipe,
    [string]$Format,
    [string]$Label = "IONITY DATA",
    [string]$FileSystem = "NTFS",
    [string]$UnitSize = "",
    [switch]$Force,
    [switch]$Eject,
    [string]$EjectDrive = "",
    [int]$DiskNumber = -1,
    [string]$Ask = "",
    [switch]$NoBanner,
    [switch]$Yes,
    [switch]$TermsAccepted
)

$ErrorActionPreference = "Stop"
$script:AppName    = "Format - Ionity Partition Master"
$script:Brand      = "Ionity Global (Pty) Ltd"
$script:Version    = "2.0.0"

# --- IONITY brand tokens (ionity-tokens.json v1.1.0 + ionity.co.za v19.2 dark) ------
$script:Tokens = @{
    Purple   = "#5746E3"
    Teal     = "#00D4B8"
    Cyan     = "#00D2FF"
    C6FF     = "#00C6FF"
    BG       = "#07080D"
    BG2      = "#0E1018"
    Border   = "#242B38"
    Ink      = "#06061E"
    Text     = "#EEF2FB"
    Muted    = "#9AA6BF"
    Ice      = "#9FD8FF"
    Violet   = "#7A5CFF"
    Good     = "#2BE5A0"
    Gradient = "linear-gradient(90deg,#5746E3 0%,#00D4B8 50%,#00D2FF 100%)"
}

$script:FsSpec = @{
    NTFS  = @{ Cluster = "4KB";  Max = 2TB;  Desc = "Windows system and data disks; journaling, permissions, compression." }
    exFAT = @{ Cluster = "128KB"; Max = 512TB; Desc = "Large USB drives and cards shared between Windows, macOS and Linux." }
    FAT32 = @{ Cluster = "32KB"; Max = 32GB;  Desc = "Firmware, media players, cameras, BIOS updates. 32 GB limit, no journaling." }
}

$script:UnitSizes = @{
    NTFS  = @("512", "1KB", "2KB", "4KB", "8KB", "16KB", "32KB", "64KB")
    exFAT = @("512", "1KB", "2KB", "4KB", "8KB", "16KB", "32KB", "64KB", "128KB", "256KB", "512KB", "1MB")
    FAT32 = @("512", "1KB", "2KB", "4KB", "8KB", "16KB", "32KB")
}

# --- brand output --------------------------------------------------------------------
function Write-Line { param([string]$Text = "", [string]$Color = "Gray") Write-Host $Text -ForegroundColor $Color }
function Write-Rule { Write-Host ("  " + ("-" * 62)) -ForegroundColor DarkGray }

function Write-Header {
    if ($NoBanner) { return }
    Write-Line ""
    Write-Host "  IONITY" -ForegroundColor Cyan -NoNewline
    Write-Host "  /  " -ForegroundColor DarkGray -NoNewline
    Write-Host "FORMAT" -ForegroundColor White -NoNewline
    Write-Host "  /  PARTITION MASTER" -ForegroundColor White
    Write-Line "  Disk manager for Windows  |  v$($script:Version)  |  Policy 986 AED" DarkGray
    Write-Rule
}

function Write-Terms {
    Write-Line ""
    Write-Line "  TERMS" Yellow
    Write-Line "  This software is provided as is, without warranty of any kind." White
    Write-Line "  Wiping and formatting erase all data on the selected disk." White
    Write-Line "  You use it at your own risk. Ionity Global (Pty) Ltd is not liable" White
    Write-Line "  for data loss, direct or indirect damage, or lost time." White
    Write-Line "  Back up before you continue. Policy 986 AED applies." DarkGray
}

function Confirm-Terms {
    if ($script:TermsAccepted) { return $true }
    $t = Read-Host "  Type I ACCEPT to continue"
    if ($t -ne "I ACCEPT") { Write-Line "  Terms not accepted. Nothing was changed." DarkGray; return $false }
    $script:TermsAccepted = $true
    return $true
}

# --- Neumathway: local neuro-symbolic guide -----------------------------------------------
# Symbolic: a small, explicit rule graph over the facts read from the disk stack.
# Neural-style scoring: weighted term overlap over a small local corpus. No network,
# no model files, no data leaves the machine.
$script:NmCorpus = @(
    @{ Q = "what is fat32"; A = "FAT32 is the most compatible file system. It works on firmware, cameras, media players and BIOS updates. It cannot hold a single file larger than 4 GB and a volume cannot exceed 32 GB."; K = @("fat32", "compatible", "firmware", "camera", "media", "bios", "32gb") }
    @{ Q = "what is exfat"; A = "exFAT is made for large USB drives and cards shared between Windows, macOS and Linux. No 4 GB file limit. No journaling, so always eject safely."; K = @("exfat", "usb", "macos", "linux", "large", "card", "share") }
    @{ Q = "what is ntfs"; A = "NTFS is the Windows file system: journaling, permissions, compression, encryption and large volumes. Pick it for Windows system and data disks."; K = @("ntfs", "windows", "journal", "permission", "compress", "system") }
    @{ Q = "which file system should i pick"; A = "For a Windows system or data disk use NTFS. For a USB drive shared with macOS or Linux use exFAT. For firmware, cameras or BIOS updates use FAT32."; K = @("which", "pick", "choose", "file", "system", "best", "recommend") }
    @{ Q = "what does wipe do"; A = "Wipe deletes every partition on the chosen disk, including hidden EFI, System and Recovery blocks, then creates one clean GPT partition. Everything on the disk is lost."; K = @("wipe", "delete", "partition", "recovery", "efi", "gpt", "erase", "clean") }
    @{ Q = "is it safe"; A = "Wipe is destructive and impossible to undo. The tool refuses the boot, system and read-only disk. A backup on another disk is the only protection."; K = @("safe", "backup", "undo", "risk", "danger", "protect", "boot") }
    @{ Q = "what is a cluster size"; A = "Cluster size is the smallest block the file system writes. 4 KB suits NTFS. exFAT can use 128 KB or larger for big media files. Too small wastes space, too large wastes slack on small files."; K = @("cluster", "unit", "block", "size", "allocation", "slack") }
    @{ Q = "why refuse the boot disk"; A = "Clearing the Windows system disk would leave the machine unable to start. Format refuses the boot, system and read-only disk before any command runs."; K = @("boot", "system", "windows", "refuse", "blocked", "c", "start") }
    @{ Q = "how do i eject a usb drive"; A = "Use Eject and pass the disk number or the drive letter. The tool asks Windows to remove the device safely and falls back to detaching the disk."; K = @("eject", "usb", "remove", "unplug", "safe", "disk") }
    @{ Q = "what is gpt"; A = "GPT is the modern partition table. It supports large disks and many partitions. Format rebuilds the disk as GPT on wipe."; K = @("gpt", "mbr", "partition", "table", "style", "modern") }
)

function Get-NmScore([string]$Text, [string[]]$Keys) {
    $t = $Text.ToLower()
    $s = 0
    foreach ($k in $Keys) { if ($t.Contains($k)) { $s += if ($k.Length -gt 4) { 3 } else { 1 } } }
    return $s
}

function Invoke-Neumathway {
    param([string]$Question)
    if (-not $Question) { return }
    if (-not $Question.Trim()) { return }
    $q = $Question.Trim().ToLower()

    # symbolic quick intents
    if ($q -match '^(help|what can you do|commands)$') {
        Write-Line ""
        Write-Line "  NEUMATHWAY  -  local guide" Cyan
        Write-Line "  Ask about file systems, cluster sizes, wiping, ejecting or safety."
        Write-Line "  Try:  'which file system for a usb drive'"
        Write-Line "  Try:  'is it safe to wipe disk 8'"
        return
    }
    if ($q -match '^\s*(hi|hello|hey)\b') {
        Write-Line ""
        Write-Line "  NEUMATHWAY  -  local guide" Cyan
        Write-Line "  Hello. Ask me which file system fits a disk, or what a wipe will do."
        return
    }

    $best = $null; $bestScore = 0
    foreach ($c in $script:NmCorpus) {
        $s = Get-NmScore $q $c.K
        if ($s -gt $bestScore) { $bestScore = $s; $best = $c }
    }
    if ($best -and $bestScore -ge 2) {
        Write-Line ""
        Write-Line "  NEUMATHWAY  -  local guide" Cyan
        Write-Line ("  " + $best.A) White
        Write-Line ("  matched: " + (($best.K | Where-Object { $q.Contains($_) }) -join ", ")) DarkGray
        return
    }
    Write-Line ""
    Write-Line "  NEUMATHWAY  -  local guide" Cyan
    Write-Line "  I do not have a rule for that yet. Ask about file systems, cluster" White
    Write-Line "  size, wiping, GPT or ejecting a USB drive." White
}

function Show-NmHint([string]$topic) {
    $hit = $script:NmCorpus | Where-Object { $_.K -contains $topic } | Select-Object -First 1
    if ($hit) { Write-Line "  NEUMATHWAY  $($hit.A)" DarkCyan }
}

# --- guidance: read the disk and suggest --------------------------------------------------
function Get-Guidance([int]$dn) {
    $s = Get-DiskSummary $dn
    $size = [math]::Round($s.Disk.Size / 1GB, 1)
    $bus = $s.Disk.BusType
    $tips = New-Object System.Collections.Generic.List[string]
    if ($s.Boot -or $s.System) { $tips.Add("This is the boot or system disk. Format refuses it.") }
    if ($bus -eq "USB") {
        if ($size -ge 64) {
            $tips.Add("USB disk, $size GB. exFAT fits large media shared with macOS and Linux.")
            $tips.Add("NTFS if this disk stays on Windows only.")
        } else {
            $tips.Add("USB disk, $size GB. exFAT for shared use; FAT32 for firmware, cameras or BIOS updates.")
        }
    } elseif ($bus -in @("NVMe", "SATA")) {
        if ($size -ge 256) { $tips.Add("Internal disk, $size GB. NTFS for Windows, 4 KB clusters.") }
        else { $tips.Add("Small internal disk. NTFS is the usual choice.") }
    }
    if ($s.Parts) {
        $types = ($s.Parts | ForEach-Object { $_.Type } | Sort-Object -Unique) -join ", "
        $tips.Add("Partitions found: $types. Wipe removes all of them.")
    }
    return [pscustomobject]@{ Disk = $s; Tips = $tips; SizeGB = $size; Bus = $bus }
}

# --- helpers ---------------------------------------------------------------------------
function Test-Admin {
    $id = [Security.Principal.WindowsIdentity]::GetCurrent()
    return ([Security.Principal.WindowsPrincipal]::new($id)).IsInRole(
        [Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Invoke-Elevated([string]$Arguments) {
    $exe = (Get-Process -Id $PID).Path
    Start-Process -FilePath $exe -Verb RunAs -ArgumentList $Arguments -Wait
}

function Show-Disks {
    $disks = Get-Disk | Sort-Object Number
    $rows = foreach ($d in $disks) {
        [pscustomobject]@{
            Disk   = $d.Number
            Model  = ($d.FriendlyName -replace '\s+', ' ').Trim()
            GB     = [math]::Round($d.Size / 1GB, 1)
            Style  = $d.PartitionStyle
            Bus    = $d.BusType
            Boot   = $d.IsBoot
            System = $d.IsSystem
            Status = $d.OperationalStatus
        }
    }
    $rows | Format-Table -AutoSize
    Write-Line ""
    Write-Line "  PARTITIONS" Cyan
    foreach ($d in $disks) {
        $parts = Get-Partition -DiskNumber $d.Number -ErrorAction SilentlyContinue
        if (-not $parts) { continue }
        foreach ($p in ($parts | Sort-Object PartitionNumber)) {
            $vol = $null
            if ($p.DriveLetter) { $vol = Get-Volume -DriveLetter $p.DriveLetter -ErrorAction SilentlyContinue }
            $letter = if ($p.DriveLetter) { "$($p.DriveLetter):" } else { "-" }
            $lbl = if ($vol) { $vol.FileSystemLabel } else { "" }
            $fs = if ($vol) { $vol.FileSystem } else { "" }
            Write-Line ("  Disk {0}  Part {1}  {2,-4} {3,-22} {4,8:N1} GB  {5}  {6}" -f `
                $d.Number, $p.PartitionNumber, $letter, $lbl, ($p.Size / 1GB), $p.Type, $fs) Gray
        }
    }
    Write-Line ""
}

function Get-DiskSummary([int]$dn) {
    $d = Get-Disk -Number $dn -ErrorAction Stop
    $parts = Get-Partition -DiskNumber $dn -ErrorAction SilentlyContinue
    return [pscustomobject]@{
        Disk   = $d
        Parts  = $parts
        Boot   = $d.IsBoot
        System = $d.IsSystem
        Rows   = @($parts | ForEach-Object {
            $vol = if ($_.DriveLetter) { Get-Volume -DriveLetter $_.DriveLetter -ErrorAction SilentlyContinue }
            [pscustomobject]@{
                PartNumber = $_.PartitionNumber
                Letter     = if ($_.DriveLetter) { "$($_.DriveLetter):" } else { "-" }
                Type       = $_.Type
                SizeGB     = [math]::Round($_.Size / 1GB, 2)
                Label      = if ($vol) { $vol.FileSystemLabel } else { "" }
                FileSystem = if ($vol) { $vol.FileSystem } else { "" }
                Health     = if ($vol) { $vol.HealthStatus } else { "" }
            }
        })
    }
}

function Confirm-Wipe([int]$dn) {
    $s = Get-DiskSummary $dn
    if ($s.Boot -or $s.System) { throw "ABORT: Disk $dn is the boot/system disk and cannot be wiped." }
    if ($s.Disk.IsReadOnly) { throw "ABORT: Disk $dn is read-only." }
    Write-Line ""
    Write-Line "  DISK $dn  -  $($s.Disk.FriendlyName)" Yellow
    Write-Line ("  Size: {0:N1} GB   Bus: {1}   Style: {2}" -f ($s.Disk.Size / 1GB), $s.Disk.BusType, $s.Disk.PartitionStyle)
    Write-Line "  Partitions that will be DESTROYED:" Red
    $s.Rows | Format-Table PartNumber, Letter, Type, SizeGB, Label, FileSystem -AutoSize
    Write-Line "  ALL DATA ON DISK $dn WILL BE ERASED." Red
    if ($script:Yes) { return $true }
    $ans = Read-Host "  Type  WIPE  to continue"
    if ($ans -ne "WIPE") { Write-Line "  Cancelled." DarkGray; return $false }
    return $true
}

function Resolve-UnitSize([string]$fs, [string]$unit) {
    if (-not $unit) { return $script:FsSpec[$fs].Cluster }
    $u = $unit.Trim().ToUpper()
    if ($u -match '^\d+$') { return "$u`B" }
    if ($u -match '^\d+(KB|MB)$') { return $u }
    return $script:FsSpec[$fs].Cluster
}

function Invoke-WipeDisk([int]$dn, [string]$lbl, [string]$fs, [string]$unit = "") {
    if (-not (Confirm-Terms)) { return }
    if (-not (Confirm-Wipe $dn)) { return }
    $fs = $fs.ToUpper()
    if (-not $script:FsSpec.ContainsKey($fs)) { $fs = "NTFS" }
    if (-not $unit) { $unit = $script:FsSpec[$fs].Cluster }
    $unit = Resolve-UnitSize $fs $unit

    if (-not (Test-Admin)) {
        Write-Line "  Requesting UAC elevation..." DarkGray
        $args = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Wipe $dn -Label `"$lbl`" -FileSystem $fs -UnitSize `"$unit`" -NoBanner -Yes -TermsAccepted"
        Start-Process -FilePath (Get-Process -Id $PID).Path -Verb RunAs -ArgumentList $args -Wait
        return
    }
    $d = Get-Disk -Number $dn
    if ($d.IsBoot -or $d.IsSystem -or $d.IsReadOnly) { throw "ABORT: disk $dn is protected." }
    try {
        Write-Line "  Wiping disk $dn..." Cyan
        Clear-Disk -Number $dn -RemoveData -RemoveOEM -Confirm:$false -ErrorAction Stop
        Initialize-Disk -Number $dn -PartitionStyle GPT -Confirm:$false -ErrorAction Stop | Out-Null
        $p = New-Partition -DiskNumber $dn -UseMaximumSize -DriveLetter G -ErrorAction SilentlyContinue
        if (-not $p) { $p = New-Partition -DiskNumber $dn -UseMaximumSize -ErrorAction Stop }
        $target = if ($p.DriveLetter) { $p.DriveLetter } else { $null }
        if ($target) {
            Format-Volume -DriveLetter $target -FileSystem $fs -NewFileSystemLabel $lbl `
                -AllocationUnitSize ([int]($unit -replace '[A-Z]', '')) -Confirm:$false -Force -ErrorAction Stop | Out-Null
            Write-Line "  DONE  Disk $dn -> $target`: '$lbl' ($fs, $unit)  $([math]::Round($p.Size/1GB,2)) GB" Green
        } else {
            Write-Line "  DONE  Disk $dn partitioned. Drive letter not assigned." Green
        }
    } catch {
        Write-Line "  FAIL  $($_.Exception.Message)" Red
    }
}

function Invoke-FormatVolume([string]$drive, [string]$lbl, [string]$fs, [string]$unit = "") {
    if (-not (Confirm-Terms)) { return }
    $fs = $fs.ToUpper()
    if (-not $script:FsSpec.ContainsKey($fs)) { $fs = "NTFS" }
    if (-not $unit) { $unit = $script:FsSpec[$fs].Cluster }
    $unit = Resolve-UnitSize $fs $unit
    $letter = $drive.TrimEnd(':').ToUpper()
    $vol = Get-Volume -DriveLetter $letter -ErrorAction SilentlyContinue
    if (-not $vol) { Write-Line "  No volume at $letter`:." Red; return }
    if (-not $script:Yes) {
        Write-Line ""
        Write-Line "  FORMAT $letter`:  ($($vol.FileSystemLabel), $($vol.FileSystem), $([math]::Round($vol.Size/1GB,1)) GB)" Yellow
        Write-Line "  Every file on $letter`: will be erased. This cannot be undone." Red
        $ans = Read-Host "  Type  FORMAT  to continue"
        if ($ans -ne "FORMAT") { Write-Line "  Cancelled." DarkGray; return }
    }
    if (-not (Test-Admin)) {
        $a = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Format `"$letter`" -Label `"$lbl`" -FileSystem $fs -UnitSize `"$unit`" -NoBanner -Yes -TermsAccepted"
        Start-Process -FilePath (Get-Process -Id $PID).Path -Verb RunAs -ArgumentList $a -Wait
        return
    }
    try {
        Format-Volume -DriveLetter $letter -FileSystem $fs -NewFileSystemLabel $lbl `
            -AllocationUnitSize ([int]($unit -replace '[A-Z]', '')) -Confirm:$false -Force -ErrorAction Stop | Out-Null
        Write-Line "  DONE  $letter`: formatted as $fs, cluster $unit, label '$lbl'." Green
    } catch {
        Write-Line "  FAIL  $($_.Exception.Message)" Red
    }
}

function Invoke-EjectDisk([int]$dn) {
    $disk = Get-Disk -Number $dn -ErrorAction Stop
    if ($disk.IsBoot -or $disk.IsSystem) { throw "ABORT: cannot eject the boot/system disk." }
    if (-not (Test-Admin)) {
        Write-Line "  Requesting UAC elevation..." DarkGray
        Start-Process -FilePath (Get-Process -Id $PID).Path -Verb RunAs `
            -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Eject -DiskNumber $dn -NoBanner -Yes -TermsAccepted" -Wait
        return
    }
    $sig = @"
using System; using System.Runtime.InteropServices;
public static class PM_Eject {
    [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)]
    public static extern IntPtr CreateFile(string name, uint access, uint share, IntPtr sec, uint disp, uint flags, IntPtr tmpl);
    [DllImport("kernel32.dll", SetLastError=true)]
    public static extern bool DeviceIoControl(IntPtr h, uint code, IntPtr inbuf, uint insz, IntPtr outbuf, uint outsz, out uint ret, IntPtr ov);
    [DllImport("kernel32.dll", SetLastError=true)]
    public static extern bool CloseHandle(IntPtr h);
    public static string Run(int dn) {
        IntPtr h = CreateFile("\\\\.\\PhysicalDrive" + dn, 0x80000000u, 3u, IntPtr.Zero, 3u, 0u, IntPtr.Zero);
        if (h.ToInt64() == -1) return "open-fail";
        uint ret = 0;
        bool ok = DeviceIoControl(h, 0x2D4808u, IntPtr.Zero, 0, IntPtr.Zero, 0, out ret, IntPtr.Zero);
        int err = Marshal.GetLastWin32Error();
        CloseHandle(h);
        return ok ? "eject-ok" : ("eject-fail:" + err);
    }
}
"@
    try {
        Add-Type -TypeDefinition $sig -ErrorAction Stop
        $r = [PM_Eject]::Run($dn)
        if ($r -eq "eject-ok") {
            Start-Sleep -Milliseconds 1500
            if (-not (Get-Disk -Number $dn -ErrorAction SilentlyContinue)) {
                Write-Line "  DONE  Disk $dn safely removed." Green
                return
            }
        }
    } catch { }
    try {
        $dev = Get-PnpDevice -Class DiskDrive |
               Where-Object { $_.FriendlyName -like "*$($disk.FriendlyName)*" } | Select-Object -First 1
        if ($dev) {
            Disable-PnpDevice -InstanceId $dev.InstanceId -Confirm:$false -ErrorAction Stop
            Write-Line "  DONE  Disk $dn detached. Reconnect to re-enable." Green
        } else {
            Write-Line "  FAIL  Could not locate the disk device." Red
        }
    } catch {
        Write-Line "  FAIL  $($_.Exception.Message)" Red
    }
}

function Show-FileSystems {
    Write-Line ""
    Write-Line "  FILE SYSTEMS" Cyan
    foreach ($k in @("NTFS", "exFAT", "FAT32")) {
        $v = $script:FsSpec[$k]
        Write-Line ("  {0,-6} cluster {1,-6}  max {2,-6}  {3}" -f $k, $v.Cluster, $v.Max, $v.Desc) Gray
    }
    Write-Line ""
    Write-Line "  CLUSTER SIZES" Cyan
    foreach ($k in @("NTFS", "exFAT", "FAT32")) {
        Write-Line ("  {0,-6} {1}" -f $k, ($script:UnitSizes[$k] -join "  ")) Gray
    }
    Write-Line ""
}

function Show-Menu {
    Write-Header
    Write-Line "  What do you want to do?" DarkGray
    Write-Line ""
    Write-Line "  1  List disks and partitions" White
    Write-Line "  2  Wipe a disk to one clean partition      DESTRUCTIVE" Yellow
    Write-Line "  3  Format an existing volume" White
    Write-Line "  4  Eject a USB drive" White
    Write-Line "  5  File systems and cluster sizes" White
    Write-Line "  6  Ask Neumathway  (local guide)" Cyan
    Write-Line "  7  Terms and brand" DarkGray
    Write-Line "  0  Exit" DarkGray
    Write-Line ""
    $c = Read-Host "  Select"
    switch ($c) {
        "1" { Write-Line ""; Show-Disks }
        "2" {
            $n = Read-Host "  Disk number"
            if ($n -notmatch '^\d+$') { Write-Line "  Invalid disk number." Red; break }
            $g = Get-Guidance ([int]$n)
            Write-Line ""; Write-Line "  DISK $n  $($g.Disk.Disk.FriendlyName)  $($g.SizeGB) GB  $($g.Bus)" Cyan
            foreach ($t in $g.Tips) { Write-Line "  NEUMATHWAY  $t" DarkCyan }
            $fs = Read-Host "  File system [NTFS/exFAT/FAT32] (default $($g.Disk.Disk.PartitionStyle -eq 'GPT' -and 'NTFS' -or 'NTFS'))"
            if (-not $fs) { $fs = "NTFS" }
            $fs = $fs.ToUpper()
            if (-not $script:FsSpec.ContainsKey($fs)) { $fs = "NTFS" }
            Write-Line ("  Cluster sizes for {0}: {1}" -f $fs, ($script:UnitSizes[$fs] -join " ")) DarkGray
            $u = Read-Host "  Cluster size (default $($script:FsSpec[$fs].Cluster))"
            $l = Read-Host "  New label [IONITY DATA]"
            if (-not $l) { $l = "IONITY DATA" }
            Invoke-WipeDisk ([int]$n) $l $fs $u
        }
        "3" {
            $dv = Read-Host "  Drive letter (e.g. G)"
            if (-not $dv) { break }
            $fs = Read-Host "  File system [NTFS/exFAT/FAT32]"
            if (-not $fs) { $fs = "NTFS" }
            $fs = $fs.ToUpper()
            if (-not $script:FsSpec.ContainsKey($fs)) { $fs = "NTFS" }
            Write-Line ("  Cluster sizes for {0}: {1}" -f $fs, ($script:UnitSizes[$fs] -join " ")) DarkGray
            $u = Read-Host "  Cluster size (default $($script:FsSpec[$fs].Cluster))"
            $l = Read-Host "  Label [IONITY DATA]"
            if (-not $l) { $l = "IONITY DATA" }
            Invoke-FormatVolume $dv $l $fs $u
        }
        "4" {
            $n = Read-Host "  Disk number to eject"
            if ($n -match '^\d+$') { Invoke-EjectDisk ([int]$n) } else { Write-Line "  Invalid disk number." Red }
        }
        "5" { Show-FileSystems }
        "6" {
            $q = Read-Host "  Ask Neumathway"
            Invoke-Neumathway $q
        }
        "7" { Write-Terms; Write-About }
        "0" { return }
        default { Write-Line "  Unknown option." DarkGray }
    }
    Write-Line ""
    return
}

function Write-About {
    Write-Line ""
    Write-Line "  $($script:AppName) v$($script:Version)" White
    Write-Line "  $($script:Brand)" Cyan
    Write-Line "  Author: Johan Wilhelm van Antwerp" DarkGray
    Write-Line "  Governance: Policy 986 AED  |  Licence AED 900 / AED 990" DarkGray
    Write-Line "  Brand: index.ionity.co.za  (ionity-tokens.json v1.1.0)" DarkGray
    Write-Line "  (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2" DarkGray
    Write-Line "  Independent of all third parties. Building Tomorrow, Today." DarkGray
    Write-Line ""
}

# --- entry point -----------------------------------------------------------------------
$script:TermsAccepted = $false
if ($TermsAccepted) { $script:TermsAccepted = $true }

if ($Ask) { Write-Header; Invoke-Neumathway $Ask; exit 0 }
Write-Header

if ($List) { Show-Disks; exit 0 }
if ($Wipe -ne "") {
    if ($Wipe -match '^\d+$') { Invoke-WipeDisk ([int]$Wipe) $Label $FileSystem $UnitSize }
    else { Write-Line "  -Wipe expects a disk number, e.g. -Wipe 8" Red }
    exit 0
}
if ($Format -ne "") {
    Invoke-FormatVolume $Format $Label $FileSystem $UnitSize
    exit 0
}
if ($Eject -or $EjectDrive -ne "") {
    if ($EjectDrive -ne "") {
        $vol = Get-Volume -DriveLetter ($EjectDrive.TrimEnd(':').ToUpper()) -ErrorAction SilentlyContinue
        if ($vol) { $dn = ($vol | Get-Partition).DiskNumber; Invoke-EjectDisk $dn }
        else { Write-Line "  No volume at $EjectDrive." Red }
    } elseif ($DiskNumber -ge 0) { Invoke-EjectDisk $DiskNumber }
    else { Write-Line "  -Eject needs -DiskNumber N or -EjectDrive G" Red }
    exit 0
}

if (-not $Yes) { Write-Terms; if (-not (Confirm-Terms)) { exit 0 } }
Show-Menu

