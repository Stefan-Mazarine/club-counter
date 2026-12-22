import json, math, os, sys, datetime, urllib.request
from PIL import Image, ImageDraw, ImageFont

# =====================  EDIT THIS PART  =====================
# One entry per club.
#   club  = the last part of the club's chess.com link
#           (chess.com/club/THIS-PART)
#   file  = the image file name this club gets (must end in .png)
#   goals = member goals; the LAST one is the big gold final goal
CLUBS = [
    {
        "club": "respect-to-stormtroopers",
        "file": "counter.png",  # keep whatever name your sidebar uses now
        "goals": [5, 10, 15, 20, 30, 40, 50, 75, 100, 125, 150, 175, 200],
    },
    {
        "club": "star-wars-meme-club",
        "file": "star-wars-meme-club.png",
        "goals": [5, 10, 15, 20, 25, 30, 40, 50, 75, 100],
    },
    {
        "club": "the-endgame-guild",
        "file": "endgame-guild.png",
        "goals": [5, 10, 15, 20, 30, 40, 50, 75, 100],
    },
]
# =============================================================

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
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
TODAY = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default(size)


def get_count(club):
    if os.environ.get("PREVIEW_COUNT"):
        return int(os.environ["PREVIEW_COUNT"])
    req = urllib.request.Request(
        f"https://api.chess.com/pub/club/{club}",
        headers={"User-Agent": "club-counter (github.com/stefan-mazarine)"},
    )
    with urllib.request.urlopen(req, timeout=20) as r:
        return int(json.load(r)["members_count"])


def render(count, goals, out):
    grid_goals, final_goal = goals[:-1], goals[-1]
    prev = max([g for g in goals if g <= count], default=0)
    nxt = next((g for g in goals if g > count), None)
    pct = 1.0 if nxt is None else (count - prev) / (nxt - prev)
    goal_text = ("ALL GOALS REACHED" if nxt is None
                 else f"NEXT GOAL  {nxt}   \u00b7   {nxt - count} TO GO")

    rows = max(1, math.ceil(len(grid_goals) / 3))
    gy0 = 158
    grid_h = rows * 26 + (rows - 1) * 8
    fy0 = gy0 + grid_h + 10
    fy1 = fy0 + 30
    H_units = fy1 + 26
    W, H = 280 * S, H_units * S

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
        pts = [(cx - size * 0.5, cy), (cx - size * 0.1, cy + size * 0.4), (cx + size * 0.55, cy - size * 0.4)]
        d.line(pts, fill=color, width=int(1.6 * S), joint="curve")

    # header
    spaced("MEMBERS", W / 2, 22 * S, font(FB, 9 * S), GRAY, 3 * S)
    d.text((W / 2, 56 * S), str(count), font=font(FB, 40 * S), fill=WHITE, anchor="mm")
    bx0, bx1, by0, by1 = 20 * S, 260 * S, 84 * S, 90 * S
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=3 * S, fill=(26, 26, 26, 255))
    fw = max(int((bx1 - bx0) * pct), 6 * S)
    d.rounded_rectangle((bx0, by0, bx0 + fw, by1), radius=3 * S, fill=GREEN)
    spaced(goal_text, W / 2, 104 * S, font(FB, 8 * S), BLUE, 1 * S)
    d.line((20 * S, 122 * S, 260 * S, 122 * S), fill=BORDER, width=2)

    # goals grid
    spaced("MEMBER GOALS", W / 2, 140 * S, font(FB, 9 * S), BLUE, 3 * S)
    chip_w, chip_h, gap_x, gap_y = 74 * S, 26 * S, 9 * S, 8 * S
    gx0, gy0s = 20 * S, gy0 * S
    num_font = font(FB, 11 * S)
    for i, g in enumerate(grid_goals):
        col, row = i % 3, i // 3
        x0 = gx0 + col * (chip_w + gap_x)
        y0 = gy0s + row * (chip_h + gap_y)
        x1, y1 = x0 + chip_w, y0 + chip_h
        cy = (y0 + y1) / 2
        if g <= count:
            d.rounded_rectangle((x0, y0, x1, y1), radius=6 * S, fill=GREEN_BG, outline=GREEN, width=2)
            tw = num_font.getlength(str(g))
            sx = (x0 + x1) / 2 - (tw + 6 * S + 9 * S) / 2
            d.text((sx, cy), str(g), font=num_font, fill=GREEN, anchor="lm")
            check(sx + tw + 6 * S + 4.5 * S, cy, 9 * S, GREEN)
        elif g == nxt:
            d.rounded_rectangle((x0, y0, x1, y1), radius=6 * S, fill=CHIP_BG, outline=WHITE, width=2)
            d.text(((x0 + x1) / 2, cy), str(g), font=num_font, fill=WHITE, anchor="mm")
        else:
            d.rounded_rectangle((x0, y0, x1, y1), radius=6 * S, fill=CHIP_BG, outline=(40, 40, 40, 255), width=2)
            d.text(((x0 + x1) / 2, cy), str(g), font=num_font, fill=DIM, anchor="mm")

    # final goal
    reached = count >= final_goal
    d.rounded_rectangle((20 * S, fy0 * S, 260 * S, fy1 * S), radius=6 * S,
                        fill=GOLD_BG if reached else CHIP_BG, outline=GOLD, width=2)
    d.text((W / 2, (fy0 + fy1) / 2 * S), f"{final_goal}!", font=font(FB, 14 * S), fill=GOLD, anchor="mm")

    # footer
    d.text((W / 2, (fy1 + 14) * S), f"updated {TODAY} UTC", font=font(FR, 7 * S), fill=DIM, anchor="mm")

    img.save(out)


out_dir = os.environ.get("OUT_DIR", ".")
ok = 0
for c in CLUBS:
    try:
        count = get_count(c["club"])
        render(count, sorted(c["goals"]), os.path.join(out_dir, c["file"]))
        print(f"OK   {c['club']}: {count} members -> {c['file']}")
        ok += 1
    except Exception as e:
        print(f"FAIL {c['club']}: {e} (old image kept)")

if ok == 0:
    sys.exit(1)
