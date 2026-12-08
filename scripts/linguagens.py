"""Gera assets/linguagens.svg: cartão com logo, barra e porcentagem de cada
linguagem já usada em todos os repositórios (histórico total)."""
import base64, json, os, urllib.request

USER = os.environ.get("GH_USER", "LuanSantos26")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
IGNORAR = {"Batchfile", "Procfile", "Dockerfile"}
MAX = 10
# linguagem: (cor, ícone do devicon)
INFO = {
    "Java": ("#E76F00", "java/java-original.svg"),
    "TypeScript": ("#3178C6", "typescript/typescript-original.svg"),
    "JavaScript": ("#F7DF1E", "javascript/javascript-original.svg"),
    "Python": ("#3776AB", "python/python-original.svg"),
    "C#": ("#9B4F96", "csharp/csharp-original.svg"),
    "Kotlin": ("#A97BFF", "kotlin/kotlin-original.svg"),
    "SQL": ("#E38C00", "azuresqldatabase/azuresqldatabase-original.svg"),
    "PLpgSQL": ("#336791", "postgresql/postgresql-original.svg"),
    "Go": ("#00ADD8", "go/go-original.svg"),
    "PHP": ("#777BB4", "php/php-original.svg"),
    "HTML": ("#E34F26", "html5/html5-original.svg"),
    "CSS": ("#1572B6", "css3/css3-original.svg"),
    "SCSS": ("#CC6699", "sass/sass-original.svg"),
    "Shell": ("#89E051", "bash/bash-original.svg"),
    "Jupyter Notebook": ("#F37626", "jupyter/jupyter-original.svg"),
    "Dart": ("#0175C2", "dart/dart-original.svg"),
    "C": ("#A8B9CC", "c/c-original.svg"),
    "C++": ("#00599C", "cplusplus/cplusplus-original.svg"),
}
ICONES = "https://raw.githubusercontent.com/devicons/devicon/master/icons/"
FONTE = 'font-family="Segoe UI,Ubuntu,Helvetica,Arial,sans-serif"'


def baixar(url, api=True):
    h = {"Accept": "application/vnd.github+json"} if api else {}
    if api and TOKEN:
        h["Authorization"] = f"Bearer {TOKEN}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=h)) as r:
        return r.read()


def icone(lang):
    caminho = INFO.get(lang, (None, None))[1]
    if not caminho:
        return None
    try:
        return "data:image/svg+xml;base64," + base64.b64encode(baixar(ICONES + caminho, api=False)).decode()
    except Exception:
        return None


repos, page = [], 1
while True:
    lote = json.loads(baixar(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&type=owner"))
    repos += lote
    if len(lote) < 100:
        break
    page += 1

total = {}
for r in repos:
    if r["fork"] or r["name"].lower() == USER.lower():
        continue
    for lang, n in json.loads(baixar(r["languages_url"])).items():
        if lang not in IGNORAR:
            total[lang] = total.get(lang, 0) + n

soma = sum(total.values()) or 1
ordem = sorted(total.items(), key=lambda x: -x[1])
top = ordem[:MAX]
if len(ordem) > MAX:
    top.append(("Outras", sum(n for _, n in ordem[MAX:])))
maior = top[0][1] if top else 1

W, LINHA, TOPO = 495, 44, 62
H = TOPO + LINHA * len(top) + 12
s = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Linguagens mais usadas">',
     '<style>.bar{animation:cresce 1s ease-out forwards;transform-origin:left;transform:scaleX(0)}'
     '@keyframes cresce{to{transform:scaleX(1)}}</style>',
     f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="10" fill="#0d1117" stroke="#30363d"/>',
     f'<text x="24" y="38" fill="#e6edf3" {FONTE} font-size="18" font-weight="700">💻 Linguagens que já usei</text>',
     f'<text x="{W-24}" y="38" fill="#7d8590" {FONTE} font-size="12" text-anchor="end">todos os repositórios</text>']
BX, BW = 150, W - 150 - 80
for i, (lang, n) in enumerate(top):
    y = TOPO + i * LINHA
    cor = INFO.get(lang, ("#8b949e", None))[0]
    img = icone(lang)
    if img:
        s.append(f'<image x="24" y="{y}" width="28" height="28" href="{img}"/>')
    else:
        s.append(f'<circle cx="38" cy="{y+14}" r="10" fill="{cor}"/>')
    s.append(f'<text x="62" y="{y+19}" fill="#e6edf3" {FONTE} font-size="14" font-weight="600">{lang}</text>')
    s.append(f'<rect x="{BX}" y="{y+8}" width="{BW}" height="12" rx="6" fill="#21262d"/>')
    w = max(BW * n / maior, 12)
    s.append(f'<rect class="bar" style="animation-delay:{i*0.12:.2f}s" x="{BX}" y="{y+8}" width="{w:.1f}" height="12" rx="6" fill="{cor}"/>')
    s.append(f'<text x="{W-24}" y="{y+19}" fill="#e6edf3" {FONTE} font-size="14" font-weight="600" text-anchor="end">{100*n/soma:.1f}%</text>')
s.append("</svg>")
os.makedirs("assets", exist_ok=True)
open("assets/linguagens.svg", "w").write("\n".join(s))
print(top)
