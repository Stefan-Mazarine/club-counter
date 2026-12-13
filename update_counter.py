import json, sys, datetime, urllib.request
from PIL import Image, ImageDraw, ImageFont

CLUB = "respect-to-stormtroopers"
GOALS = [5, 10, 15, 20, 30, 40, 50, 75, 100, 125, 150, 175, 200]

req = urllib.request.Request(
    f"https://api.chess.com/pub/club/{CLUB}",
    headers={"User-Agent": "club-counter (github.com/stefan-mazarine)"},
)
try:
    with urllib.request.urlopen(req, timeout=20) as r:
        count = int(json.load(r)["members_count"])
except Exception as e:
    print("API failed, keeping the old image:", e)
    sys.exit(1)

prev = max([g for g in GOALS if g <= count], default=0)
nxt = next((g for g in GOALS if g > count), None)
pct = 1.0 if nxt is None else (count - prev) / (nxt - prev)
goal_text = "ALL GOALS REACHED" if nxt is None else f"NEXT GOAL: {nxt}  ({nxt - count} to go)"
today = datetime.datetime.utcnow().strftime("%Y-%m-%d")

S = 2  # draw at 2x so it stays sharp
W, H = 280 * S, 110 * S
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default(size)

img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((1, 1, W - 2, H - 2), radius=20, fill=(0, 0, 0, 255),
                    outline=(34, 34, 34, 255), width=2)

def spaced(text, cx, cy, f, fill, sp):
    widths = [f.getlength(c) for c in text]
    x = cx - (sum(widths) + sp * (len(text) - 1)) / 2
    for c, w in zip(text, widths):
        d.text((x, cy), c, font=f, fill=fill, anchor="lm")
        x += w + sp

spaced("MEMBERS", W / 2, 24 * S, font(FB, 10 * S), (102, 102, 102, 255), 2 * S)
d.text((W / 2, 46 * S), str(count), font=font(FB, 36 * S), fill=(255, 255, 255, 255), anchor="mm")

x0, x1, y0, y1 = 20 * S, 260 * S, 72 * S, 78 * S
d.rounded_rectangle((x0, y0, x1, y1), radius=3 * S, fill=(26, 26, 26, 255))
fill_w = max(int((x1 - x0) * pct), 6 * S)
d.rounded_rectangle((x0, y0, x0 + fill_w, y1), radius=3 * S, fill=(46, 204, 113, 255))

spaced(goal_text, W / 2, 94 * S, font(FB, 9 * S), (52, 152, 219, 255), 1 * S)
d.text((W / 2, 105 * S), f"updated {today} UTC", font=font(FR, 8 * S),
       fill=(85, 85, 85, 255), anchor="mm")

img.save("counter.png")
print("Members:", count)
