# Security Policy — Ionity Partition Master

Ionity Global (Pty) Ltd · Policy 986 AED (v7.3.1) · Sensor/endpoint security boundary.

## Scope

`PartitionMaster.ps1` performs privileged, **destructive** disk operations. Treat it as
a security-sensitive tool.

## Built-in guard rails

- Refuses to operate on the **boot**, **system** or **read-only** disk.
- Every wipe requires the operator to type `WIPE` before anything happens.
- Destructive operations run under UAC elevation only.
- No network calls, no telemetry, no credentials, no third-party binaries.

## Reporting

Report issues to **security@ionity.co.za** (PGP/scoped disclosure on request) or open a
private security advisory on this repository. Do not open public issues for exploitable
defects. Acknowledgement within 72 hours.

## Operational hygiene

- Verify the **disk number** in `-List` before running `-Wipe N`.
- Keep offline backups; a wipe is irreversible.
- Never run the script from an untrusted copy.

*(c) 2018-2026 Antwerp Designs | Ionity Global (Pty) Ltd - All Rights Reserved - TM2*
