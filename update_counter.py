import json, os, sys, datetime, urllib.request
from PIL import Image, ImageDraw, ImageFont

CLUB = "respect-to-stormtroopers"
GRID_GOALS = [5, 10, 15, 20, 30, 40, 50, 75, 100, 125, 150, 175]
FINAL_GOAL = 200
ALL_GOALS = GRID_GOALS + [FINAL_GOAL]

# --- get the member count (PREVIEW_COUNT is only for testing) ---
if os.environ.get("PREVIEW_COUNT"):
    count = int(os.environ["PREVIEW_COUNT"])
else:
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

prev = max([g for g in ALL_GOALS if g <= count], default=0)
nxt = next((g for g in ALL_GOALS if g > count), None)
pct = 1.0 if nxt is None else (count - prev) / (nxt - prev)
goal_text = "ALL GOALS REACHED" if nxt is None else f"NEXT GOAL  {nxt}   \u00b7   {nxt - count} TO GO"
today = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

# --- colors (match the sidebar theme) ---
BG = (0, 0, 0, 255)
BORDER = (34, 34, 34, 255)
WHITE = (255, 255, 255, 255)
GRAY = (102, 102, 102, 255)
DIM = (68, 68, 68, 255)
GREEN = (46, 204, 113, 255)
GREEN_BG = (12, 36, 22, 255)
BLUE = (52, 152, 219, 255)
GOLD = (241, 196, 15, 255)
GOLD_BG = (40, 32, 4, 255)
CHIP_BG = (14, 14, 14, 255)

S = 2  # draw at 2x so it stays sharp
W, H = 280 * S, 352 * S
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default(size)


img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rounded_rectangle((1, 1, W - 2, H - 2), radius=12 * S, fill=BG, outline=BORDER, width=2)


def spaced(text, cx, cy, f, fill, sp):
    widths = [f.getlength(c) for c in text]
    x = cx - (sum(widths) + sp * (len(text) - 1)) / 2
    for c, w in zip(text, widths):
        d.text((x, cy), c, font=f, fill=fill, anchor="lm")
        x += w + sp


def check(cx, cy, size, color):
    # a small check mark drawn with lines (no emoji font needed)
    pts = [(cx - size * 0.5, cy), (cx - size * 0.1, cy + size * 0.4), (cx + size * 0.55, cy - size * 0.4)]
    d.line(pts, fill=color, width=int(1.6 * S), joint="curve")


# --- header: count + progress ---
spaced("MEMBERS", W / 2, 22 * S, font(FB, 9 * S), GRAY, 3 * S)
d.text((W / 2, 56 * S), str(count), font=font(FB, 40 * S), fill=WHITE, anchor="mm")

bx0, bx1, by0, by1 = 20 * S, 260 * S, 84 * S, 90 * S
d.rounded_rectangle((bx0, by0, bx1, by1), radius=3 * S, fill=(26, 26, 26, 255))
fw = max(int((bx1 - bx0) * pct), 6 * S)
d.rounded_rectangle((bx0, by0, bx0 + fw, by1), radius=3 * S, fill=GREEN)
spaced(goal_text, W / 2, 104 * S, font(FB, 8 * S), BLUE, 1 * S)

# --- divider ---
d.line((20 * S, 122 * S, 260 * S, 122 * S), fill=BORDER, width=2)

# --- goals grid ---
spaced("MEMBER GOALS", W / 2, 140 * S, font(FB, 9 * S), BLUE, 3 * S)

chip_w, chip_h, gap_x, gap_y = 74 * S, 26 * S, 9 * S, 8 * S
gx0, gy0 = 20 * S, 158 * S
num_font = font(FB, 11 * S)

for i, g in enumerate(GRID_GOALS):
    col, row = i % 3, i // 3
    x0 = gx0 + col * (chip_w + gap_x)
    y0 = gy0 + row * (chip_h + gap_y)
    x1, y1 = x0 + chip_w, y0 + chip_h
    cy = (y0 + y1) / 2
    if g <= count:  # achieved
        d.rounded_rectangle((x0, y0, x1, y1), radius=6 * S, fill=GREEN_BG, outline=GREEN, width=2)
        tw = num_font.getlength(str(g))
        total = tw + 6 * S + 9 * S
        sx = (x0 + x1) / 2 - total / 2
        d.text((sx, cy), str(g), font=num_font, fill=GREEN, anchor="lm")
        check(sx + tw + 6 * S + 4.5 * S, cy, 9 * S, GREEN)
    elif g == nxt:  # the goal we are working on
        d.rounded_rectangle((x0, y0, x1, y1), radius=6 * S, fill=CHIP_BG, outline=WHITE, width=2)
        d.text(((x0 + x1) / 2, cy), str(g), font=num_font, fill=WHITE, anchor="mm")
    else:  # future
        d.rounded_rectangle((x0, y0, x1, y1), radius=6 * S, fill=CHIP_BG, outline=(40, 40, 40, 255), width=2)
        d.text(((x0 + x1) / 2, cy), str(g), font=num_font, fill=DIM, anchor="mm")

# --- final goal ---
fy0 = gy0 + 4 * (chip_h + gap_y) + 2 * S
fy1 = fy0 + 30 * S
reached = count >= FINAL_GOAL
d.rounded_rectangle((20 * S, fy0, 260 * S, fy1), radius=6 * S,
                    fill=GOLD_BG if reached else CHIP_BG, outline=GOLD, width=2)
d.text((W / 2, (fy0 + fy1) / 2), f"{FINAL_GOAL}!", font=font(FB, 14 * S), fill=GOLD, anchor="mm")

# --- footer ---
d.text((W / 2, 340 * S), f"updated {today} UTC", font=font(FR, 7 * S), fill=DIM, anchor="mm")

out = os.environ.get("OUT", "counter.png")
img.save(out)
print("Members:", count, "->", out)
