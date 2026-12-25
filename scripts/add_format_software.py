"""Insert the Format product section into ionity.co.za software.html (and /software/index.html)
following the existing Iam section pattern.

Run from a clone of Ionity-Global/Ionity-offical-website-2026-remaster-Q3-plus:
    python add_format_software.py <repo-dir>
"""
import json
import sys
from pathlib import Path

repo = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
files = [repo / "software.html", repo / "software" / "index.html"]

JSONLD = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    "name": "Format - Ionity Partition Master",
    "alternateName": "Format",
    "softwareVersion": "2.0.0",
    "datePublished": "2026-12-25",
    "description": "Windows partition manager from Ionity Global. List disks, wipe a drive to one clean partition, format NTFS, exFAT or FAT32, safely eject USB drives and ask Neumathway, the local guide. Free, open source, Policy 986 AED.",
    "applicationCategory": "UtilitiesApplication",
    "operatingSystem": "Windows 10, Windows 11",
    "url": "https://format.ionity.co.za/",
    "downloadUrl": "https://github.com/Ionity-Global-Pty-Ltd/ionity-partition-master",
    "sameAs": ["https://format.ionity.co.za/"],
    "image": "https://ionity.co.za/assets/img/software/format-hero-1200x630.png",
    "isAccessibleForFree": True,
    "offers": {"@type": "Offer", "price": "0", "priceCurrency": "ZAR"},
    "publisher": {"@id": "https://ionity.co.za/#organization"},
    "author": {"@id": "https://ionity.co.za/#founder"},
    "featureList": [
        "Read-only disk and partition inventory",
        "Wipe a disk to one clean GPT partition",
        "NTFS, exFAT and FAT32 with custom cluster size",
        "Safe USB eject with PnP fallback",
        "Boot, system and read-only disk protection",
        "Neumathway local guide",
        "PowerShell engine, bash engine and Windows exe",
    ],
}

SECTION = """
<section class="wrap" id="format" data-act="Format - Ionity Partition Master">
  <div class="product-hero">
    <div class="reveal">
      <span class="kicker">11 | Format - Ionity Partition Master</span>
      <h2 class="mt-1">Format. <span class="grad-text">One disk. One partition. Done.</span></h2>
      <p class="lead mt-1">A free Windows partition manager from Ionity Global. Wipe a drive to one clean partition, format <strong>NTFS, exFAT or FAT32</strong> with your own cluster size, and safely eject USB disks. Ships with <strong>Neumathway</strong>, a local guide that answers questions and recommends the right file system.</p>
      <div class="meta-row">
        <span class="pill"><span class="dot"></span> Free | Open source</span>
        <span class="pill" style="display:inline-flex;align-items:center;gap:6px">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="currentColor" aria-label="Windows"><path d="M3 5.5 10.5 4.4v7.1H3zM11.5 4.3 21 3v8.5h-9.5zM3 12.5h7.5v7.1L3 18.5zM11.5 12.5H21V21l-9.5-1.3z"/></svg> Windows 10 / 11
        </span>
        <span class="pill">PowerShell + bash + exe</span>
        <span class="pill">v2.0.0</span>
      </div>
      <div class="cta-row" style="align-items:center;gap:.65rem;flex-wrap:wrap;margin-top:1rem">
        <a class="btn btn-primary" href="https://format.ionity.co.za/" target="_blank" rel="noopener">Open format.ionity.co.za</a>
        <a class="btn btn-ghost" href="https://github.com/Ionity-Global-Pty-Ltd/ionity-partition-master" target="_blank" rel="noopener">GitHub repository</a>
        <a class="btn btn-ghost" href="#iam">Iam - Offline Bible + AI</a>
      </div>
      <p class="note mt-1" style="font-size:.78rem">Free to use | Policy 986 AED | Ionity Global (Pty) Ltd | format.ionity.co.za</p>
    </div>
    <div class="reveal d2">
      <a class="browser" style="border-radius:16px;overflow:hidden;display:block" href="https://format.ionity.co.za/" target="_blank" rel="noopener" aria-label="Format - Ionity Partition Master">
        <div class="browser-bar"><i></i><i></i><i></i><span class="url">format.ionity.co.za - One disk. One partition. Done.</span></div>
        <img src="assets/img/software/format-hero-1200x630.png" alt="Format - Ionity Partition Master" width="1200" height="630" loading="lazy" decoding="async">
      </a>
      <p class="device-cap">Format - Ionity Partition Master - format.ionity.co.za</p>
    </div>
  </div>
</section>
"""


def patch(p: Path) -> None:
    if not p.exists():
        print("skip (missing):", p)
        return
    c = p.read_text(encoding="utf-8")
    if 'id="format"' in c:
        print("already present:", p)
        return
    # 1) JSON-LD after the Iam one
    marker = "</script>\n"
    anchor = 'Iam - Offline Bible + AI'
    i = c.find(anchor)
    if i == -1:
        print("Iam anchor missing in", p)
        return
    end = c.find("</script>", i)
    if end == -1:
        print("script end missing in", p)
        return
    end += len("</script>")
    insert_json = "\n<script type=\"application/ld+json\">" + json.dumps(JSONLD, ensure_ascii=False) + "</script>"
    c = c[:end] + insert_json + c[end:]

    # 2) jump-link chip
    jm = '<a class="btn btn-ghost" href="#iam">Iam - Offline Bible + AI <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 5v14M5 12l7 7 7-7"/></svg></a>'
    if jm in c:
        chip = '<a class="btn btn-ghost" href="#format">Format - Partition Master <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 5v14M5 12l7 7 7-7"/></svg></a>'
        c = c.replace(jm, jm + "\n        " + chip, 1)
    else:
        print("jump-link anchor not found in", p)

    # 3) the section itself, after Iam </section>
    k = c.find('id="iam"')
    j = c.find("</section>", k)
    if j == -1:
        print("Iam section end missing in", p)
        return
    j += len("</section>")
    c = c[:j] + "\n" + SECTION.strip() + c[j:]
    p.write_text(c, encoding="utf-8")
    print("patched:", p)


for f in files:
    patch(f)
