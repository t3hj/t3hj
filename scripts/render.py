import json, pathlib
root=pathlib.Path(__file__).resolve().parents[1]
s=json.loads((root/"status.json").read_text())
def esc(x): return str(x).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;").replace(chr(34),"&quot;")
rows=""
board_h=max(410,104+len(s["projects"])*44+20)
for i,p in enumerate(s["projects"]):
    y=104+i*44
    rows+=f'<circle cx="42" cy="{y-6}" r="6" fill="#c9a227"/><text x="62" y="{y}" fill="#f5efe0" font-size="19" font-weight="700">{esc(p["name"])}</text><text x="330" y="{y}" fill="#b8c4b0" font-size="15">{esc(p["proof"])}</text>'
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{board_h}" viewBox="0 0 900 {board_h}"><rect width="900" height="{board_h}" rx="18" fill="#0b1510"/><text x="36" y="42" fill="#c9a227" font-size="15" letter-spacing="3">RECEIPTS, NOT CLAIMS</text><text x="36" y="68" fill="#f5efe0" font-size="13">Proof board · updated {esc(s["updated"])} · dated rows keep their own dates</text>{rows}</svg>'''
(root/"assets/proof-board.svg").write_text(svg)
bars=""
for i,r in enumerate(s["shopfront"]):
    y=70+i*52; score=max(0,min(100,r["score"])); w=int(score*4.2)
    bars+=f'<text x="36" y="{y}" fill="#f5efe0" font-size="16">{esc(r["repo"])}</text><rect x="300" y="{y-16}" width="420" height="18" rx="9" fill="#223328"/><rect x="300" y="{y-16}" width="{w}" height="18" rx="9" fill="#c9a227"/><text x="735" y="{y}" fill="#c9a227" font-size="17" font-weight="700">{esc(score)}/100</text>'
svg2=f'''<svg xmlns="http://www.w3.org/2000/svg" width="820" height="{70+len(s["shopfront"])*52}" viewBox="0 0 820 {70+len(s["shopfront"])*52}"><rect width="820" height="{70+len(s["shopfront"])*52}" rx="18" fill="#0b1510"/><text x="36" y="40" fill="#c9a227" font-size="15" letter-spacing="3">SHOPFRONT SCORES — LINTED BY MY OWN TOOL</text>{bars}</svg>'''
(root/"assets/shopfront.svg").write_text(svg2)
print("rendered")
