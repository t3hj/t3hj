import datetime, json, pathlib, re, sys, unicodedata
root = pathlib.Path(__file__).resolve().parents[1]
s = json.loads((root / "status.json").read_text())

def esc(x):
    return (str(x).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;").replace(chr(34), "&quot;"))

def board_width(text):
    # Character count is not width: 28 wide glyphs run off a board
    # sized for 28 narrow ones, and a control character or bidi
    # override in a name breaks or reorders the SVG text.
    # Invisible marks count too: zero-width, LRM/RLM, the Arabic
    # letter mark, soft hyphen and BOM reorder or hide board text
    # without taking any width the check above would notice.
    if any(ord(c) < 32 or ord(c) == 127 or c in "\u00ad\u061c\u200b\u200c\u200d\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2060\u2066\u2067\u2068\u2069\ufeff" for c in text):
        return None
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else
               0 if unicodedata.combining(c) else 1 for c in text)

def fail(message):
    # A bad status file must stop the weekly refresh, not publish
    # a board nobody checked: a NaN score used to clamp to a full
    # 100/100 bar, and a string score crashed after the proof
    # board had already been rewritten.
    sys.exit(f"status.json: {message}")

# Validate everything before writing either board, so a refused
# update leaves the published pair exactly as it was.
if not isinstance(s, dict):
    fail("top level must be an object")
updated = s.get("updated")
if not isinstance(updated, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", updated):
    fail("updated must be a YYYY-MM-DD date")
try:
    updated_date = datetime.date.fromisoformat(updated)
except ValueError:
    # Shape is not a date: 2026-02-31 printed on the board as the
    # day the numbers were checked.
    fail("updated must be a real calendar date")
if updated_date > datetime.date.today():
    fail("updated cannot be in the future")
projects = s.get("projects")
if not isinstance(projects, list) or not projects:
    fail("projects must be a non-empty list")
for p in projects:
    if not isinstance(p, dict):
        fail("each project must be an object")
    # Fixed columns, no wrapping: a long name or proof line runs
    # off the 900-wide board or into the next column, silently.
    if not isinstance(p.get("name"), str) or not p["name"].strip() or board_width(p["name"]) is None or board_width(p["name"]) > 28:
        fail(f"project name must be 1-28 characters wide: {p.get('name')!r}")
    if not isinstance(p.get("proof"), str) or not p["proof"].strip() or board_width(p["proof"]) is None or board_width(p["proof"]) > 72:
        fail(f"proof for {p['name']} must be 1-72 characters wide")
names = [p["name"].strip().casefold() for p in projects]
if len(set(names)) != len(names):
    fail("project names must not repeat")
# The Sillage numbers live twice: as figures and inside the proof
# line. Editing one without the other published a board that
# disagreed with itself, so they must agree before anything draws.
sillage = s.get("sillage")
if sillage is not None:
    if not isinstance(sillage, dict):
        fail("sillage must be an object")
    for key in ("scents", "guides", "photos"):
        value = sillage.get(key)
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            fail(f"sillage {key} must be a whole number: {value!r}")
    proof = next((p["proof"] for p in projects if p["name"] == "Sillage"), "")
    for figure, label in ((sillage["scents"], "scents"), (sillage["guides"], "guides"),
                          (sillage["photos"], "verified bottle photos")):
        # A substring is not the figure: 97 "matched" the 2,097 in
        # the proof line, 87 the 587 and 34 the 134, so the board
        # could disagree with itself while passing this check.
        if not re.search(rf"(?<![\d,]){figure:,} {re.escape(label)}(?!\d)", proof):
            fail(f"Sillage proof line does not carry {figure:,} {label}")
shopfront = s.get("shopfront")
if not isinstance(shopfront, list) or not shopfront:
    fail("shopfront must be a non-empty list")
for r in shopfront:
    if not isinstance(r, dict):
        fail("each shopfront row must be an object")
    if not isinstance(r.get("repo"), str) or not r["repo"].strip() or board_width(r["repo"]) is None or board_width(r["repo"]) > 30:
        fail(f"shopfront repo must be 1-30 characters wide: {r.get('repo')!r}")
    score = r.get("score")
    if isinstance(score, bool) or not isinstance(score, int) or not 0 <= score <= 100:
        fail(f"score for {r['repo']} must be a whole number 0-100: {score!r}")
repos = [r["repo"].strip().casefold() for r in shopfront]
if len(set(repos)) != len(repos):
    fail("shopfront repos must not repeat")

rows = ""
board_h = max(410, 104 + len(projects) * 44 + 20)
for i, p in enumerate(projects):
    y = 104 + i * 44
    rows += (f'<circle cx="42" cy="{y-6}" r="6" fill="#c9a227"/>'
             f'<text x="62" y="{y}" fill="#f5efe0" font-size="19" font-weight="700">{esc(p["name"])}</text>'
             f'<text x="330" y="{y}" fill="#b8c4b0" font-size="15">{esc(p["proof"])}</text>')
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{board_h}" viewBox="0 0 900 {board_h}">'
       f'<rect width="900" height="{board_h}" rx="18" fill="#0b1510"/>'
       f'<text x="36" y="42" fill="#c9a227" font-size="15" letter-spacing="3">RECEIPTS, NOT CLAIMS</text>'
       f'<text x="36" y="68" fill="#f5efe0" font-size="13">Proof board · updated {esc(updated)} · dated rows keep their own dates</text>'
       f'{rows}</svg>')
bars = ""
for i, r in enumerate(shopfront):
    y = 70 + i * 52
    score = r["score"]
    w = int(score * 4.2)
    bars += (f'<text x="36" y="{y}" fill="#f5efe0" font-size="16">{esc(r["repo"])}</text>'
             f'<rect x="300" y="{y-16}" width="420" height="18" rx="9" fill="#223328"/>'
             f'<rect x="300" y="{y-16}" width="{w}" height="18" rx="9" fill="#c9a227"/>'
             f'<text x="735" y="{y}" fill="#c9a227" font-size="17" font-weight="700">{score}/100</text>')
shop_h = 70 + len(shopfront) * 52
svg2 = (f'<svg xmlns="http://www.w3.org/2000/svg" width="820" height="{shop_h}" viewBox="0 0 820 {shop_h}">'
        f'<rect width="820" height="{shop_h}" rx="18" fill="#0b1510"/>'
        f'<text x="36" y="40" fill="#c9a227" font-size="15" letter-spacing="3">SHOPFRONT SCORES — LINTED BY MY OWN TOOL</text>'
        f'{bars}</svg>')
(root / "assets/proof-board.svg").write_text(svg)
(root / "assets/shopfront.svg").write_text(svg2)
print("rendered")
