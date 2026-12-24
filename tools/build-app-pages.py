#!/usr/bin/env python3
"""Generate one landing page per app and language, plus sitemap.xml.

Run from anywhere:  python3 tools/build-app-pages.py
Output: apps/<slug>/index.html (VI), en/apps/<slug>/index.html (EN), apps/apps.css, sitemap.xml

The app texts, links and screenshots are read from index.html, so edit them there
and re-run. Only the search titles below live here. Do not hand-edit the output.
"""
import html
import json
import pathlib
import re

SITE = "https://takaction.netlify.app"
ROOT = pathlib.Path(__file__).resolve().parent.parent

# id in index.html: (slug, i18n prefix, schema category, {lang: end of the <title>})
APPS = {
    "cubesnap": ("cubesnap", "cube", "GameApplication",
                 {"vi": "Giải Rubik bằng camera", "en": "Solve your cube with the camera"}),
    "numbergarden": ("number-garden", "ng", "EducationalApplication",
                     {"vi": "Toán cho bé từ 5 tuổi", "en": "Counting and math for ages 5+"}),
    "krog": ("krog", "kg", "EntertainmentApplication",
             {"vi": "Game thư giãn, xả stress", "en": "Relaxing stress relief app"}),
    "hochieunhi": ("ho-chieu-nhi", "hcn", "EducationalApplication",
                   {"vi": "Bé học địa lý vòng quanh thế giới", "en": "Geography for kids 4–8"}),
    "paperly": ("paperly", "pp", "BusinessApplication",
                {"vi": "Quét tài liệu thành PDF", "en": "Scan documents to PDF"}),
    "smartsight": ("smart-sight", "ss", "UtilitiesApplication",
                   {"vi": "Đọc to nhãn sản phẩm cho người mắt kém", "en": "Reads product labels aloud"}),
    "meltup": ("melt-up", "mu", "GameApplication",
               {"vi": "Game búng viên đá leo cao", "en": "Flick and jump platform game"}),
}
NAMES = {
    "hochieunhi": {"vi": "Hộ Chiếu Nhí", "en": "Little Passport"},
}
UI = {
    "vi": {"home": "Trang chủ", "all": "Tất cả ứng dụng", "switch": "English", "feats": "Tính năng",
           "shots": "Ảnh màn hình", "art": "Hình minh họa", "other": "Ứng dụng khác"},
    "en": {"home": "Home", "all": "All apps", "switch": "Tiếng Việt", "feats": "Features",
           "shots": "Screenshots", "art": "Illustrations", "other": "More apps"},
}

CSS = """.head img,.head .noicon{width:96px;height:96px;border-radius:22px}
.lead{font-size:1.1rem;color:var(--muted);margin-top:18px}
.btn{display:inline-block;margin:8px 10px 8px 0;padding:12px 20px;border-radius:14px;background:var(--ink);color:var(--bg);font-weight:700;text-decoration:none}
.soon{display:inline-block;margin:8px 0;color:var(--muted);font-weight:600}
.shots{display:flex;gap:14px;overflow-x:auto;padding-bottom:12px}
.shots img{height:420px;width:auto;flex:none;border-radius:16px;border:1px solid var(--line)}
.shots.wide img{height:240px}
.bar .chip{text-decoration:none;color:var(--ink);display:inline-flex;align-items:center}
@media (max-width:720px){.shots img{height:320px}.shots.wide img{height:170px}}
"""


def strings(source):
    """Return {lang: {key: text}} from the translation object in index.html."""
    table = source[source.index("var T = {"):source.index("var root = document.documentElement")]
    split = table.index("    en: {")
    pair = re.compile(r'(\w+): ("(?:[^"\\]|\\.)*")')
    return {lang: {k: json.loads(v) for k, v in pair.findall(part)}
            for lang, part in (("vi", table[:split]), ("en", table[split:]))}


def card(source, app_id):
    """Return icon, Play link and screenshots of one app card."""
    start = source.index(f'id="{app_id}">')
    block = source[start:source.index("</article>", start)]
    icon = re.search(r'<img class="icon"[^>]*src="([^"]+)"', block)
    play = re.search(r'href="(https://play\.google\.com/store/apps/details[^"]+)"', block)
    name = re.search(r"<h3>(.*?)</h3>", block).group(1)
    shots = []
    for tag in re.findall(r"<img loading=\"lazy\"[^>]*>", block.split('class="shots', 1)[1]):
        local = re.search(r'data-shot="([^"]+)"', tag)
        size = re.search(r'width="(\d+)" height="(\d+)"', tag)
        shots.append((local.group(1) if local else None,
                      re.search(r' src="([^"]+)"', tag).group(1),
                      size.groups() if size else None))
    return {
        "icon": icon.group(1) if icon else None,
        "play": play.group(1) if play else None,
        "name": re.sub(r"\s*<small>(.*?)</small>", r": \1", name),
        "shots": shots,
        "wide": 'class="shots wide"' in block,
    }


def url(path):
    return path if path.startswith("http") else "/" + path


def path_of(slug, lang):
    return f"/apps/{slug}/" if lang == "vi" else f"/en/apps/{slug}/"


def alternates(vi, en):
    return "\n".join(f'<link rel="alternate" hreflang="{lang}" href="{SITE}{path}">'
                     for lang, path in (("vi", vi), ("en", en), ("x-default", en)))


def page(app_id, lang, cards, text):
    slug, prefix, category, titles = APPS[app_id]
    c, t, u = cards[app_id], text[lang], UI[lang]
    e = html.escape
    name = NAMES.get(app_id, {}).get(lang, c["name"])
    desc = t[f"{prefix}_d"]
    feats = [t[k] for k in sorted((k for k in t if re.fullmatch(prefix + r"_f\d+", k)),
                                  key=lambda k: int(k.rsplit("f", 1)[1]))]
    title = f"{name} — {titles[lang]} | Takaction"
    canonical = SITE + path_of(slug, lang)
    icon = url(c["icon"]) if c["icon"] else None
    image = (icon if icon.startswith("http") else SITE + icon) if icon else f"{SITE}/assets/logo-512.png"
    shots = [url("assets/shots/" + local.replace("*", lang)) if local else src
             for local, src, _ in c["shots"]]

    schema = [{
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Takaction", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": canonical},
        ],
    }]
    if c["play"]:  # unreleased apps are not described as installable software
        schema.append({
            "@context": "https://schema.org",
            "@type": "MobileApplication",
            "name": name,
            "description": desc,
            "url": canonical,
            "inLanguage": lang,
            "applicationCategory": category,
            "operatingSystem": "Android",
            "image": image,
            "screenshot": [s if s.startswith("http") else SITE + s for s in shots],
            "installUrl": c["play"],
            "author": {"@type": "Organization", "name": "Takaction", "url": SITE + "/"},
        })
    ld = json.dumps(schema, ensure_ascii=False, indent=1).replace("<", "\\u003c")

    head_icon = (f'<img src="{e(icon)}" alt="{e(name)} icon" width="96" height="96">' if icon
                 else '<div class="noicon" aria-hidden="true">👁</div>')
    store = (f'<a class="btn" href="{e(c["play"])}" rel="noopener">{e(t["get"])}</a>' if c["play"]
             else f'<span class="soon">Google Play · {e(t["soon"])}</span>')
    kind = u["art"] if app_id == "smartsight" else u["shots"]
    images = "\n".join(
        f'<img src="{e(s)}" alt="{e(name)} — {e(kind.lower())} {i}" loading="lazy"'
        + (f' width="{size[0]}" height="{size[1]}"' if size else "") + ">"
        for i, (s, (_, _, size)) in enumerate(zip(shots, c["shots"]), 1))
    note = f'<p>{e(t["pp_note"])}</p>' if app_id == "paperly" else ""
    others = "".join(
        f'<li><a href="{path_of(APPS[a][0], lang)}">{e(NAMES.get(a, {}).get(lang, cards[a]["name"]))}</a></li>'
        for a in APPS if a != app_id)
    other_lang = "en" if lang == "vi" else "vi"

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canonical}">
{alternates(path_of(slug, "vi"), path_of(slug, "en"))}
<meta property="og:type" content="website">
<meta property="og:site_name" content="Takaction">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{e(image)}">
<meta name="twitter:card" content="summary">
<link rel="icon" type="image/png" href="/assets/logo-64.png">
<link rel="stylesheet" href="/privacy/policy.css">
<link rel="stylesheet" href="/apps/apps.css">
<script type="application/ld+json">
{ld}
</script>
</head>
<body>
<header><div class="wrap bar">
  <a href="/#apps">← {u["all"]}</a>
  <a class="chip" href="{path_of(slug, other_lang)}" hreflang="{other_lang}" lang="{other_lang}">{u["switch"]}</a>
</div></header>
<main class="wrap">
  <div class="head">
    {head_icon}
    <div>
      <h1>{e(name)}</h1>
      <div class="meta">{e(t[f"{prefix}_tag"])}</div>
    </div>
  </div>
  <p class="lead">{e(desc)}</p>
  <p>{store}</p>
  <h2>{u["feats"]}</h2>
  <ul>{"".join(f"<li>{e(f)}</li>" for f in feats)}</ul>
  {note}
  <h2>{kind}</h2>
  <div class="shots{" wide" if c["wide"] else ""}" tabindex="0">
{images}
  </div>
  <p><a href="/privacy/{slug}/">{e(t["policy"])}</a></p>
  <h2>{u["other"]}</h2>
  <ul>{others}</ul>
</main>
<footer><div class="wrap">© Takaction · <a href="/">{u["home"]}</a></div></footer>
</body>
</html>
"""


def sitemap():
    def entry(path, alt=None):
        links = "" if not alt else "".join(
            f'\n    <xhtml:link rel="alternate" hreflang="{lang}" href="{SITE}{p}"/>'
            for lang, p in (("vi", alt[0]), ("en", alt[1]), ("x-default", alt[1])))
        return f"  <url>\n    <loc>{SITE}{path}</loc>{links}\n  </url>"

    entries = [entry("/")]
    for slug, *_ in APPS.values():
        pair = (path_of(slug, "vi"), path_of(slug, "en"))
        entries += [entry(pair[0], pair), entry(pair[1], pair)]
    entries += [entry(f"/privacy/{slug}/") for slug, *_ in APPS.values()]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(entries) + "\n</urlset>\n")


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    print("wrote", path.relative_to(ROOT))


def main():
    source = (ROOT / "index.html").read_text(encoding="utf-8")
    text = strings(source)
    cards = {app_id: card(source, app_id) for app_id in APPS}
    for app_id, (slug, *_) in APPS.items():
        for lang in ("vi", "en"):
            write(ROOT / path_of(slug, lang).strip("/") / "index.html", page(app_id, lang, cards, text))
    write(ROOT / "apps" / "apps.css", CSS)
    write(ROOT / "sitemap.xml", sitemap())


if __name__ == "__main__":
    main()
