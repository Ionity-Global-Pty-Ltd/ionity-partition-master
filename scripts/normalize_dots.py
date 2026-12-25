import io
import sys

for f in sys.argv[1:]:
    s = io.open(f, encoding="utf-8").read()
    s = s.replace("11 \ufffd Format", "11 \u00b7 Format").replace("11 | Format", "11 \u00b7 Format")
    s = s.replace("Free \ufffd Open source", "Free \u00b7 Open source").replace("Free | Open source", "Free \u00b7 Open source")
    s = s.replace("PowerShell \ufffd bash \ufffd exe", "PowerShell \u00b7 bash \u00b7 exe").replace("PowerShell + bash + exe", "PowerShell \u00b7 bash \u00b7 exe")
    s = s.replace("Free to use \ufffd Policy 986 AED \ufffd Ionity Global (Pty) Ltd \ufffd format.ionity.co.za",
                  "Free to use \u00b7 Policy 986 AED \u00b7 Ionity Global (Pty) Ltd \u00b7 format.ionity.co.za")
    io.open(f, "w", encoding="utf-8").write(s)
    print(f, "ok", "11 \u00b7 Format" in s)
