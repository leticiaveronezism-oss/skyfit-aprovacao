#!/usr/bin/env python3
"""Páginas de aprovação de artes SkyFit.

Uso:
  python3 gerar.py spec.json REPO      cria/atualiza uma página e refaz os índices
  python3 gerar.py --indices REPO      só refaz o painel e as páginas das unidades
  python3 gerar.py --remover UNIDADE/SLUG REPO

spec.json:
{
  "unidade": "ibitinga" | "serrana" | "vicente",
  "slug": "em-apenas-1-hora",                 # vira o link: /<unidade>/<slug>/
  "titulo": "Artes para aprovação",           # opcional (título do topo)
  "data": "15 de dezembro",                   # opcional (padrão: hoje)
  "whatsapp": "5516999999999",                # opcional; vazio = cliente escolhe o contato
  "posts": [
    {"titulo": "Em apenas 1 hora", "tipo": "feed" | "story", "sub": "opcional",
     "pasta": "/caminho" ou "imagens": [...], "arquivo": "/caminho/legenda.txt" ou "legenda": "texto"}
  ]
}
"""
import json, os, re, sys, datetime
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = "https://leticiaveronezism-oss.github.io/skyfit-aprovacao/"
UNIDADES = {
    "ibitinga": "SkyFit Ibitinga",
    "serrana": "SkyFit Serrana",
    "vicente": "SkyFit Vicente de Carvalho",
}
MESES = "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro".split()


def h(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def natural(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def hoje():
    d = datetime.date.today()
    return f"{d.day} de {MESES[d.month - 1]}"


def reg_path(repo):
    return os.path.join(repo, "_dados", "paginas.json")


def load_reg(repo):
    try:
        return json.load(open(reg_path(repo), encoding="utf-8"))
    except FileNotFoundError:
        return []


def save_reg(repo, reg):
    os.makedirs(os.path.dirname(reg_path(repo)), exist_ok=True)
    json.dump(reg, open(reg_path(repo), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def gerar(spec, repo):
    un = spec["unidade"]
    assert un in UNIDADES, f"unidade deve ser uma de {list(UNIDADES)}"
    slug = spec["slug"]
    cliente = UNIDADES[un]
    out = os.path.join(repo, un, slug)
    os.makedirs(os.path.join(out, "img"), exist_ok=True)
    for f in os.listdir(os.path.join(out, "img")):
        os.remove(os.path.join(out, "img", f))

    posts = []
    for i, p in enumerate(spec["posts"], 1):
        imgs = p.get("imagens")
        if not imgs:
            d = p["pasta"]
            imgs = sorted((os.path.join(d, f) for f in os.listdir(d)
                           if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
                           and not re.match(r"(preview|previa)", f.lower())), key=natural)
        web = []
        for k, src in enumerate(imgs, 1):
            im = Image.open(src).convert("RGB")
            if im.width > 1080:
                im = im.resize((1080, round(im.height * 1080 / im.width)), Image.LANCZOS)
            name = f"img/{i}-{k}.jpg"
            im.save(os.path.join(out, name), "JPEG", quality=88, progressive=True)
            web.append(name)
        leg = p.get("legenda")
        if leg is None and p.get("arquivo"):
            leg = open(p["arquivo"], encoding="utf-8").read().strip()
        posts.append({"titulo": p["titulo"], "tipo": p.get("tipo", "feed"), "sub": p.get("sub", ""),
                      "imgs": web, "legenda": leg or ""})

    titulo = spec.get("titulo", "Artes para aprovação")
    data_envio = spec.get("data") or hoje()
    data = {"slug": f"{un}/{slug}", "titulo": f"{titulo} ({cliente}, {data_envio})",
            "handle": cliente, "whatsapp": re.sub(r"\D", "", spec.get("whatsapp", "")), "posts": posts}
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    html = (tpl.replace("__A__", "../../assets/")
               .replace("__TITLE__", h(titulo)).replace("__CLIENTE__", h(cliente))
               .replace("__DATA_ENVIO__", h("Enviado em " + data_envio))
               .replace("__OGIMG__", f"{BASE}{un}/{slug}/{posts[0]['imgs'][0]}")
               .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)

    reg = [r for r in load_reg(repo) if not (r["unidade"] == un and r["slug"] == slug)]
    reg.insert(0, {"unidade": un, "slug": slug, "titulo": titulo, "data": data_envio,
                   "iso": datetime.date.today().isoformat(),
                   "posts": [p["titulo"] for p in posts], "capa": f"{un}/{slug}/{posts[0]['imgs'][0]}"})
    save_reg(repo, reg)
    return f"{un}/{slug}"


SHELL = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="robots" content="noindex, nofollow"><meta name="theme-color" content="#0D2B61">
<title>__T__</title>
<style>
@font-face{font-family:"Exo 2";src:url(__A__exo2-600.ttf) format("truetype");font-weight:400 700;font-display:swap}
@font-face{font-family:"Exo 2";src:url(__A__exo2-800.ttf) format("truetype");font-weight:800 900;font-display:swap}
:root{--navy:#0D2B61;--red:#BB1C40;--ink:#14213D;--mut:#6B7690;--line:#E3E7EF;--bg:#F3F5F9}
*{box-sizing:border-box}html,body{margin:0;background:var(--bg);color:var(--ink);font-family:"Exo 2",system-ui,sans-serif;font-weight:600}
a{color:inherit;text-decoration:none}
header{background:linear-gradient(160deg,#0D2B61,#0A2250);color:#fff;padding:30px 20px 40px;text-align:center}
header img{height:30px;display:block;margin:0 auto 18px}
header .k{font-size:12px;letter-spacing:.18em;text-transform:uppercase;opacity:.7}
header h1{font-weight:800;font-size:26px;margin:6px 0 0}
main{max-width:520px;margin:-18px auto 0;padding:0 12px 40px}
.card{background:#fff;border-radius:16px;box-shadow:0 2px 14px rgba(13,43,97,.08);margin:0 0 16px;overflow:hidden}
.uh{display:flex;align-items:center;justify-content:space-between;padding:16px 18px;border-bottom:1px solid var(--line)}
.uh h2{margin:0;font-size:18px;font-weight:800}
.uh span{font-size:12px;color:var(--mut)}
.row{display:flex;gap:14px;align-items:center;padding:12px 18px;border-bottom:1px solid var(--line)}
.row:last-child{border-bottom:0}
.row img{width:56px;height:70px;object-fit:cover;border-radius:8px;flex:none;background:var(--line)}
.row b{display:block;font-size:15.5px;font-weight:800;line-height:1.2}
.row small{display:block;color:var(--mut);font-size:12.5px;margin-top:3px}
.row i{margin-left:auto;font-style:normal;color:var(--red);font-size:22px;font-weight:800}
.empty{padding:16px 18px;color:var(--mut);font-size:14px}
.all{display:block;text-align:center;padding:12px;font-size:14px;color:var(--navy);font-weight:800;border-top:1px solid var(--line)}
footer{text-align:center;color:var(--mut);font-size:12px;padding:6px 0 24px}
</style></head><body>
<header><img src="__A__logo-skyfit.png" alt="SkyFit"><div class="k">__K__</div><h1>__H__</h1></header>
<main>__BODY__</main><footer>Resultados reais para pessoas normais.</footer>
</body></html>"""


def row(r, pref):
    sub = ", ".join(r["posts"]) if len(r["posts"]) <= 3 else f"{len(r['posts'])} artes"
    return (f'<a class="row" href="{pref}{r["unidade"]}/{r["slug"]}/"><img src="{pref}{r["capa"]}" alt="" loading="lazy">'
            f'<div><b>{h(sub)}</b><small>Enviado em {h(r["data"])}</small></div><i>&#8250;</i></a>')


def indices(repo):
    reg = load_reg(repo)
    body = ""
    for un, nome in UNIDADES.items():
        rs = [r for r in reg if r["unidade"] == un]
        body += (f'<section class="card"><a class="uh" href="{un}/"><h2>{h(nome.replace("SkyFit ", ""))}</h2>'
                 f'<span>{len(rs)} {"envio" if len(rs) == 1 else "envios"}</span></a>')
        body += "".join(row(r, "") for r in rs[:4]) or '<div class="empty">Nada para aprovar no momento.</div>'
        if len(rs) > 4:
            body += f'<a class="all" href="{un}/">Ver todos</a>'
        body += "</section>"
    html = (SHELL.replace("__A__", "assets/").replace("__T__", "SkyFit · Aprovação de artes")
                 .replace("__K__", "Painel").replace("__H__", "Aprovação de artes").replace("__BODY__", body))
    open(os.path.join(repo, "index.html"), "w", encoding="utf-8").write(html)
    for un, nome in UNIDADES.items():
        rs = [r for r in reg if r["unidade"] == un]
        body = '<section class="card">' + ("".join(row(r, "../") for r in rs)
                                            or '<div class="empty">Nada para aprovar no momento.</div>') + "</section>"
        os.makedirs(os.path.join(repo, un), exist_ok=True)
        html = (SHELL.replace("__A__", "../assets/").replace("__T__", f"{nome} · Aprovação de artes")
                     .replace("__K__", h(nome)).replace("__H__", "Aprovação de artes").replace("__BODY__", body))
        open(os.path.join(repo, un, "index.html"), "w", encoding="utf-8").write(html)


def main():
    a = sys.argv[1:]
    if a[0] == "--indices":
        indices(a[1])
    elif a[0] == "--remover":
        import shutil
        un, slug = a[1].split("/")
        repo = a[2]
        shutil.rmtree(os.path.join(repo, un, slug), ignore_errors=True)
        save_reg(repo, [r for r in load_reg(repo) if not (r["unidade"] == un and r["slug"] == slug)])
        indices(repo)
    else:
        spec = json.load(open(a[0], encoding="utf-8"))
        print(gerar(spec, a[1]))
        indices(a[1])


if __name__ == "__main__":
    main()
