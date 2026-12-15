#!/usr/bin/env python3
"""Gera uma página de aprovação SkyFit a partir de um spec.json.

Uso: python3 gerar.py spec.json [repo_dir]

spec.json:
{
  "titulo": "Artes da semana 15/12",
  "cliente": "SkyFit Ibitinga",
  "handle": "skyfitibitinga",
  "whatsapp": "5516999999999",          # número que recebe a resposta (vazio = cliente escolhe o contato)
  "slug": "opcional, senão é gerado",
  "posts": [
    {"titulo": "Carrossel 1 hora aos 40", "tipo": "feed" | "story",
     "sub": "opcional (ex.: Publicar ter 16/12)",
     "imagens": ["/caminho/slide-1.png", ...]  ou  "pasta": "/caminho" (pega *.png/*.jpg em ordem natural, ignora preview/previa),
     "legenda": "texto" ou "arquivo": "/caminho/legenda.txt"}
  ]
}
"""
import json, os, re, secrets, sys, unicodedata, datetime
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]


def natural(s):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", s)]


def main():
    spec_path = sys.argv[1]
    repo = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "repo")
    spec = json.load(open(spec_path, encoding="utf-8"))
    slug = spec.get("slug") or f"{datetime.date.today():%Y-%m-%d}-{slugify(spec['titulo'])}-{secrets.token_hex(3)}"
    out = os.path.join(repo, slug)
    os.makedirs(os.path.join(out, "img"), exist_ok=True)

    posts = []
    for i, p in enumerate(spec["posts"], 1):
        imgs = p.get("imagens")
        if not imgs:
            d = p["pasta"]
            imgs = sorted(
                (os.path.join(d, f) for f in os.listdir(d)
                 if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp"))
                 and not re.match(r"(preview|previa)", f.lower())),
                key=natural)
        web = []
        for k, src in enumerate(imgs, 1):
            im = Image.open(src).convert("RGB")
            w = 1080
            if im.width > w:
                im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            name = f"img/{i}-{k}.jpg"
            im.save(os.path.join(out, name), "JPEG", quality=88, progressive=True)
            web.append(name)
        leg = p.get("legenda")
        if leg is None and p.get("arquivo"):
            leg = open(p["arquivo"], encoding="utf-8").read().strip()
        posts.append({"titulo": p["titulo"], "tipo": p.get("tipo", "feed"), "sub": p.get("sub", ""),
                      "imgs": web, "legenda": leg or ""})

    data = {"slug": slug, "titulo": spec["titulo"], "handle": spec.get("handle", "skyfit"),
            "whatsapp": re.sub(r"\D", "", spec.get("whatsapp", "")), "posts": posts}
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    h = lambda s: s.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
    html = (tpl.replace("__TITLE__", h(spec["titulo"]))
               .replace("__CLIENTE__", h(spec.get("cliente", "SkyFit")))
               .replace("__OGIMG__", spec.get("base", "https://shacozen.github.io/skyfit-aprovacao/") + slug + "/" + posts[0]["imgs"][0])
               .replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/")))
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(html)
    print(slug)


if __name__ == "__main__":
    main()
