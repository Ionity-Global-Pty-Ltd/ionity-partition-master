import json
import re
import sys

for f in sys.argv[1:]:
    c = open(f, encoding="utf-8").read()
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', c, re.S)
    parsed = []
    for b in blocks:
        try:
            parsed.append(json.loads(b))
        except Exception as e:
            print(f, "BAD JSON-LD:", e)
    print(f, "ld:", len(parsed), "| format section:", 'id="format"' in c,
          "| format ld:", any("Format" in str(x.get("name", "")) for x in parsed))
