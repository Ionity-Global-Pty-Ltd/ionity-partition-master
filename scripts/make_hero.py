"""Build the 1200x630 hero card for ionity.co.za/software - Format section."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 630
img = Image.new("RGB", (W, H), (7, 8, 13))
d = ImageDraw.Draw(img)

# glow behind the icon
for i in range(320, 0, -2):
    a = int(70 * (i / 320) ** 2)
    d.ellipse([770 - i // 2, 315 - i // 2, 770 + i // 2, 315 + i // 2],
              fill=(7 + a // 5, 8 + a // 3, 13 + a))

# brand gradient bar
for x in range(W):
    t = x / (W - 1)
    if t <= 0.5:
        c = (int(87 + (0 - 87) * t * 2), int(70 + (212 - 70) * t * 2), int(227 + (184 - 227) * t * 2))
    else:
        c = (0, int(212 + (210 - 212) * (t - .5) * 2), int(184 + (255 - 184) * (t - .5) * 2))
    d.line([x, H - 10, x, H], fill=c)

icon = Image.open("icons/uniform/icon-1024.png").resize((330, 330), Image.LANCZOS).convert("RGBA")
img.paste(icon, (820, 150), icon)

try:
    f1 = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 86)
    f2 = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 34)
    f3 = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 24)
except Exception:
    f1 = f2 = f3 = ImageFont.load_default()

d.text((80, 180), "Format", font=f1, fill=(255, 255, 255))
d.text((80, 290), "Partition Master for Windows", font=f2, fill=(159, 216, 255))
d.text((80, 350), "Wipe  |  Format  |  Eject  |  Neumathway guide", font=f3, fill=(154, 166, 191))
d.text((80, 520), "IONITY GLOBAL (PTY) LTD  |  POLICY 986 AED  |  format.ionity.co.za", font=f3, fill=(154, 166, 191))
out = "assets/format-hero-1200x630.png"
img.save(out)
print("saved", out)
