"""Gera assets/linguagens.svg com as linguagens mais usadas nos repositórios
atualizados nos últimos 12 meses (bytes de código por linguagem)."""
import json, os, urllib.request
from datetime import datetime, timedelta, timezone

USER = os.environ.get("GH_USER", "LuanSantos26")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
IGNORAR = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "Batchfile", "Shell", "Dockerfile"}
CORES = {"Java": "#b07219", "TypeScript": "#3178c6", "JavaScript": "#f1e05a", "Python": "#3572A5",
         "C#": "#178600", "Kotlin": "#A97BFF", "SQL": "#e38c00", "PLpgSQL": "#336790"}

def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req) as r:
        return json.load(r)

limite = datetime.now(timezone.utc) - timedelta(days=365)
repos, page = [], 1
while True:
    lote = get(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner")
    repos += lote
    if len(lote) < 100:
        break
    page += 1

total = {}
for r in repos:
    if r["fork"] or r["name"] == USER:
        continue
    if datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")) < limite:
        continue
    for lang, n in get(r["languages_url"]).items():
        if lang not in IGNORAR:
            total[lang] = total.get(lang, 0) + n

soma = sum(total.values()) or 1
top = sorted(total.items(), key=lambda x: -x[1])[:6]
W = 420
linhas = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{70 + 22 * ((len(top) + 1) // 2)}" role="img" aria-label="Linguagens mais usadas">',
          '<rect width="100%" height="100%" rx="8" fill="#1a1b27"/>',
          '<text x="20" y="30" fill="#70a5fd" font-family="Segoe UI,Ubuntu,sans-serif" font-size="16" font-weight="600">Linguagens mais usadas (último ano)</text>',
          f'<clipPath id="c"><rect x="20" y="42" width="{W-40}" height="10" rx="5"/></clipPath><g clip-path="url(#c)">']
x = 20.0
for lang, n in top:
    w = (W - 40) * n / sum(v for _, v in top)
    linhas.append(f'<rect x="{x:.1f}" y="42" width="{w + 0.5:.1f}" height="10" fill="{CORES.get(lang, "#8b949e")}"/>')
    x += w
linhas.append("</g>")
for i, (lang, n) in enumerate(top):
    cx, cy = 20 + (i % 2) * 200, 78 + (i // 2) * 22
    linhas.append(f'<circle cx="{cx + 5}" cy="{cy - 4}" r="5" fill="{CORES.get(lang, "#8b949e")}"/>')
    linhas.append(f'<text x="{cx + 16}" y="{cy}" fill="#c9d1d9" font-family="Segoe UI,Ubuntu,sans-serif" font-size="13">{lang} {100 * n / soma:.1f}%</text>')
linhas.append("</svg>")
os.makedirs("assets", exist_ok=True)
open("assets/linguagens.svg", "w").write("\n".join(linhas))
print(top)
