<#
.SYNOPSIS
    Ionity Partition Master - Disk & Partition Manager
.DESCRIPTION
    IONITY GLOBAL (PTY) LTD - Partition Master (Windows / Microsoft).
    Manage disks and partitions: list, create, delete, format, resize, wipe, eject.

    Author: Johan Wilhelm van Antwerp | Ionity Global (Pty) Ltd | Policy 986 AED
    (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2
    Brand system: https://index.ionity.co.za  (ionity-tokens.json v1.1.0)
    Licence: Policy 986 AED | AED 900 / AED 990 HARDLOCKED | CC BY-NC-SA 4.0 where stated

.EXAMPLE
    .\PartitionMaster.ps1
.EXAMPLE
    .\PartitionMaster.ps1 -List
.EXAMPLE
    .\PartitionMaster.ps1 -Wipe 8 -Label "2ND 512" -FileSystem NTFS
#>
[CmdletBinding()]
param(
    [switch]$List,
    [string]$Wipe,
    [string]$Label = "IONITY DATA",
    [string]$FileSystem = "NTFS",
    [switch]$Eject,
    [int]$DiskNumber = -1,
    [switch]$NoBanner
)

$ErrorActionPreference = "Stop"
$script:AppName    = "Ionity Partition Master"
$script:Brand      = "Ionity Global (Pty) Ltd"
$script:Version    = "1.0.0"

# --- IONITY brand tokens (ionity-tokens.json v1.1.0) --------------------------------
$script:Tokens = @{
    Purple   = "#5746E3"
    Teal     = "#00D4B8"
    Cyan     = "#00D2FF"
    C6FF     = "#00C6FF"
    BG       = "#0B0D12"
    BG2      = "#151922"
    Border   = "#242B38"
    Ink      = "#06061E"
    Text     = "#E7EBF2"
    Muted    = "#8B93A4"
    Gradient = "linear-gradient(90deg,#5746E3 0%,#00D4B8 50%,#00D2FF 100%)"
}

function Write-Header {
    if ($NoBanner) { return }
    # ASCII-only banner (safe on any console code page).
    Write-Host "  +---------------------------------------------+" -ForegroundColor DarkCyan
    Write-Host "  |   IONITY  -  PARTITION MASTER               |" -ForegroundColor Cyan
    Write-Host "  |   Disk & Partition Manager for Windows      |" -ForegroundColor DarkGray
    Write-Host "  +---------------------------------------------+" -ForegroundColor DarkCyan
    Write-Host "  $($script:Brand)  |  Policy 986 AED  |  v$($script:Version)" -ForegroundColor DarkGray
    Write-Host ""
}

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
    Write-Host ""
    Write-Host "Partitions" -ForegroundColor Cyan
    foreach ($d in $disks) {
        $parts = Get-Partition -DiskNumber $d.Number -ErrorAction SilentlyContinue
        if (-not $parts) { continue }
        foreach ($p in ($parts | Sort-Object PartitionNumber)) {
            $vol = $null
            if ($p.DriveLetter) { $vol = Get-Volume -DriveLetter $p.DriveLetter -ErrorAction SilentlyContinue }
            $letter = if ($p.DriveLetter) { "$($p.DriveLetter):" } else { "-" }
            $lbl = if ($vol) { $vol.FileSystemLabel } else { "" }
            $fs = if ($vol) { $vol.FileSystem } else { "" }
            Write-Host ("  Disk {0}  Part {1}  {2,-4} {3,-22} {4,8:N1} GB  {5}  {6}" -f `
                $d.Number, $p.PartitionNumber, $letter, $lbl, ($p.Size / 1GB), $p.Type, $fs)
        }
    }
    Write-Host ""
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
    Write-Host ""
    Write-Host "  DISK $dn  -  $($s.Disk.FriendlyName)" -ForegroundColor Yellow
    Write-Host ("  Size: {0:N1} GB   Bus: {1}   Style: {2}" -f ($s.Disk.Size / 1GB), $s.Disk.BusType, $s.Disk.PartitionStyle)
    Write-Host "  Partitions that will be DESTROYED:" -ForegroundColor Red
    $s.Rows | Format-Table PartNumber, Letter, Type, SizeGB, Label, FileSystem -AutoSize
    Write-Host "  ALL DATA ON DISK $dn WILL BE ERASED." -ForegroundColor Red
    $ans = Read-Host "  Type  WIPE  to continue"
    if ($ans -ne "WIPE") { Write-Host "  Cancelled." -ForegroundColor DarkGray; return $false }
    return $true
}

function Invoke-WipeDisk([int]$dn, [string]$lbl, [string]$fs) {
    if (-not (Confirm-Wipe $dn)) { exit 0 }
    if (-not (Test-Admin)) {
        Write-Host "  Driving UAC elevation..." -ForegroundColor DarkGray
        $args = "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Wipe $dn -Label `"$lbl`" -FileSystem $fs -NoBanner"
        Invoke-Elevated $args
        return
    }
    $d = Get-Disk -Number $dn
    if ($d.IsBoot -or $d.IsSystem -or $d.IsReadOnly) { throw "ABORT: disk $dn is protected." }
    try {
        Clear-Disk -Number $dn -RemoveData -RemoveOEM -Confirm:$false -ErrorAction Stop
        Initialize-Disk -Number $dn -PartitionStyle GPT -Confirm:$false -ErrorAction Stop | Out-Null
        $p = New-Partition -DiskNumber $dn -UseMaximumSize -DriveLetter G -ErrorAction SilentlyContinue
        if (-not $p) { $p = New-Partition -DiskNumber $dn -UseMaximumSize -ErrorAction Stop }
        $target = if ($p.DriveLetter) { $p.DriveLetter } else { $null }
        if ($target) {
            Format-Volume -DriveLetter $target -FileSystem $fs -NewFileSystemLabel $lbl -Confirm:$false -Force -ErrorAction Stop | Out-Null
            Write-Host "  OK  Disk $dn  ->  $target`: '$lbl' ($fs)  $([math]::Round($p.Size/1GB,2)) GB" -ForegroundColor Green
        } else {
            Write-Host "  OK  Disk $dn partitioned. Drive letter not assigned." -ForegroundColor Green
        }
    } catch {
        Write-Host "  FAIL  $($_.Exception.Message)" -ForegroundColor Red
    }
}

function Invoke-EjectDisk([int]$dn) {
    if (-not (Test-Admin)) {
        Write-Host "  Driving UAC elevation..." -ForegroundColor DarkGray
        Invoke-Elevated "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`" -Eject -DiskNumber $dn -NoBanner"
        return
    }
    # Prefer safe removal of a removable (disk / USB) device.
    $disk = Get-Disk -Number $dn -ErrorAction Stop
    $phys = Get-CimInstance Win32_DiskDrive | Where-Object { $_.Index -eq $dn }
    $target = $phys
    if ($target -and $target.InterfaceType -ne "USB") {
        Write-Host "  Disk $dn is not a USB drive." -ForegroundColor Yellow
    }
    if ($disk.IsBoot -or $disk.IsSystem) { throw "ABORT: cannot eject the boot/system disk." }

    # 1) Try storage-removal ioctl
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
                Write-Host "  OK  Disk $dn safely removed." -ForegroundColor Green
                return
            }
        }
    } catch { }

    # 2) Fallback: disable/remove the PnP disk device (like the manual eject)
    try {
        $dev = Get-PnpDevice -Class DiskDrive |
               Where-Object { $_.FriendlyName -like "*$($disk.FriendlyName)*" } | Select-Object -First 1
        if ($dev) {
            Disable-PnpDevice -InstanceId $dev.InstanceId -Confirm:$false -ErrorAction Stop
            Write-Host "  OK  Disk $dn detached (device disabled). Reconnect to re-enable." -ForegroundColor Green
        } else {
            Write-Host "  FAIL  Could not locate the disk device." -ForegroundColor Red
        }
    } catch {
        Write-Host "  FAIL  $($_.Exception.Message)" -ForegroundColor Red
    }
}

function Show-Menu {
    Write-Header
    while ($true) {
        Write-Host "  1  List disks & partitions (read-only)" -ForegroundColor White
        Write-Host "  2  Wipe a disk to one clean partition      (DESTRUCTIVE)" -ForegroundColor DarkYellow
        Write-Host "  3  Eject a USB drive" -ForegroundColor White
        Write-Host "  4  About / branding" -ForegroundColor DarkGray
        Write-Host "  0  Exit" -ForegroundColor DarkGray
        Write-Host ""
        $c = Read-Host "  Select"
        switch ($c) {
            "1" { Write-Host ""; Show-Disks }
            "2" {
                $n = Read-Host "  Disk number"
                if ($n -match '^\d+$') {
                    $l = Read-Host "  New label [IONITY DATA]"
                    if (-not $l) { $l = "IONITY DATA" }
                    Invoke-WipeDisk ([int]$n) $l "NTFS"
                } else { Write-Host "  Invalid disk number." -ForegroundColor Red }
            }
            "3" {
                $n = Read-Host "  Disk number to eject"
                if ($n -match '^\d+$') { Invoke-EjectDisk ([int]$n) }
                else { Write-Host "  Invalid disk number." -ForegroundColor Red }
            }
            "4" { Write-About }
            "0" { return }
            default { Write-Host "  Unknown option." -ForegroundColor DarkGray }
        }
        Write-Host ""
    }
}

function Write-About {
    Write-Host ""
    Write-Host "  $($script:AppName) v$($script:Version)" -ForegroundColor White
    Write-Host "  $($script:Brand)" -ForegroundColor Cyan
    Write-Host "  Author: Johan Wilhelm van Antwerp" -ForegroundColor DarkGray
    Write-Host "  Governance: Policy 986 AED  |  Licence AED 900 / AED 990" -ForegroundColor DarkGray
    Write-Host "  Brand: index.ionity.co.za  (ionity-tokens.json v1.1.0)" -ForegroundColor DarkGray
    Write-Host "  (c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2" -ForegroundColor DarkGray
    Write-Host "  Partition Master is a product of Ionity Global (Pty) Ltd - independent of all third parties." -ForegroundColor DarkGray
    Write-Host ""
}

# --- Entry point -----------------------------------------------------------------------
Write-Header

if ($List) {
    Show-Disks
    exit 0
}
if ($Wipe -ne "") {
    if ($Wipe -match '^\d+$') {
        Invoke-WipeDisk ([int]$Wipe) $Label $FileSystem
    } else {
        Write-Host "  -Wipe expects a disk number, e.g. -Wipe 8" -ForegroundColor Red
    }
    exit 0
}
if ($Eject) {
    if ($DiskNumber -ge 0) { Invoke-EjectDisk $DiskNumber }
    else { Write-Host "  -Eject needs -DiskNumber N" -ForegroundColor Red }
    exit 0
}
Show-Menu
