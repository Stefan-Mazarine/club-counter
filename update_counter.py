import json, sys, datetime, urllib.request 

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
    sys.exit(1)  # never overwrite a good image with a broken one

prev = max([g for g in GOALS if g <= count], default=0)
nxt = next((g for g in GOALS if g > count), None)
pct = 1.0 if nxt is None else (count - prev) / (nxt - prev)
goal_text = "ALL GOALS REACHED" if nxt is None else f"NEXT GOAL: {nxt}  ({nxt - count} to go)"
today = datetime.datetime.utcnow().strftime("%Y-%m-%d")
bar_w = round(240 * pct)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="280" height="110" viewBox="0 0 280 110">
  <rect x="0.5" y="0.5" width="279" height="109" rx="10" fill="#000" stroke="#222"/>
  <text x="140" y="24" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif"
        font-size="10" letter-spacing="2" fill="#666" font-weight="700">MEMBERS</text>
  <text x="140" y="62" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif"
        font-size="38" font-weight="800" fill="#fff">{count}</text>
  <rect x="20" y="72" width="240" height="6" rx="3" fill="#1a1a1a"/>
  <rect x="20" y="72" width="{bar_w}" height="6" rx="3" fill="#2ecc71"/>
  <text x="140" y="94" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif"
        font-size="10" letter-spacing="1" fill="#3498db" font-weight="600">{goal_text}</text>
  <text x="140" y="105" text-anchor="middle" font-family="Segoe UI,Arial,sans-serif"
        font-size="7" fill="#444">updated {today} UTC</text>
</svg>'''

open("counter.svg", "w", encoding="utf-8").write(svg)
print("Members:", count)
