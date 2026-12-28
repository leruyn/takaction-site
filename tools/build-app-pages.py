#!/usr/bin/env python3
"""Generate one landing page per app and language, plus sitemap.xml.

Run from anywhere:  python3 tools/build-app-pages.py
Output: apps/<slug>/index.html (VI), en/apps/<slug>/index.html (EN), apps/apps.css, sitemap.xml

Releasing on a store: paste its URL into LINKS in index.html and re-run. No page text changes.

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
    "inkclash": ("ink-clash", "ink", "GameApplication",
                 {"vi": "Game đối kháng nét mực", "en": "Hand-drawn fighting game"}),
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
    "vi": {"home": "Trang chủ", "all": "Tất cả sản phẩm", "switch": "English", "feats": "Tính năng",
           "shots": "Hình ảnh", "art": "Hình minh họa", "other": "Sản phẩm khác", "soon": "Sắp ra mắt", "web": "Chơi trên web", "store_get": "Tải trên", "store_soon": "Sắp ra mắt trên", "video": "video giới thiệu",
           "prev": "Ảnh trước", "next": "Ảnh sau"},
    "en": {"home": "Home", "all": "All products", "switch": "Tiếng Việt", "feats": "Features",
           "shots": "Screenshots", "art": "Illustrations", "other": "More from Takaction", "soon": "Coming soon", "web": "Play in browser", "store_get": "Get it on", "store_soon": "Coming soon to", "video": "intro video",
           "prev": "Previous screenshot", "next": "Next screenshot"},
}
# Scene colours, the same as on the home page.
COLOURS = {
    "cubesnap": ("#0d0b33", "#35309e"), "paperly": ("#031f1c", "#0f6d5e"), "hochieunhi": ("#07285a", "#1d6fc4"),
    "numbergarden": ("#06281a", "#1d7446"), "krog": ("#0b0603", "#5a300b"), "inkclash": ("#22070a", "#8f2228"),
    "meltup": ("#052139", "#14699c"), "smartsight": ("#150d3f", "#5433b4"),
}
EYE = ('<svg viewBox="0 0 48 48" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round">'
       '<path d="M3 24s7.5-13 21-13 21 13 21 13-7.5 13-21 13S3 24 3 24z"/><circle cx="24" cy="24" r="6.5"/></svg>')
MAIL = "takcationsupport@gmail.com"

# Self-contained: the policy pages keep privacy/policy.css.
CSS = """body{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none}
.mail{-webkit-user-select:text;user-select:text}
img{-webkit-user-drag:none}
:root{--bg:#fff;--ink:#14161a;--muted:#565a62;--line:#dddfe3;--soft:#f4f5f6}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#111215;--ink:#eceef1;--muted:#a9adb5;--line:#2e3035;--soft:#1a1c20}}
:root[data-theme=dark]{--bg:#111215;--ink:#eceef1;--muted:#a9adb5;--line:#2e3035;--soft:#1a1c20}
*{box-sizing:border-box;margin:0}
body{background:var(--bg);color:var(--ink);font:400 1rem/1.65 "Be Vietnam Pro",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
img{display:block;max-width:100%}
a{color:inherit;text-underline-offset:3px}
h1,h2{font-weight:700;line-height:1.2;letter-spacing:-.015em;text-wrap:balance}
.wrap{width:min(1080px,100% - 40px);margin-inline:auto}
.hero{background:radial-gradient(120% 100% at 72% 40%,var(--c2),var(--c1) 72%);color:#fff;overflow:hidden}
.bar{display:flex;justify-content:space-between;align-items:center;gap:12px;min-height:64px;font-size:.92rem}
.bar a{display:inline-flex;align-items:center;min-height:44px;text-decoration:none}
.bar a:hover{text-decoration:underline}
.intro{display:grid;grid-template-columns:minmax(0,6fr) minmax(0,5fr);gap:48px;align-items:center;padding-block:24px 64px}
.icon{width:96px;height:96px;border-radius:22px;box-shadow:0 18px 36px -18px rgba(0,0,0,.7)}
.icon.eye{display:grid;place-items:center;background:#5b37e0}
.icon.eye svg{width:58%;height:58%}
h1{font-size:clamp(2.1rem,5vw,3.6rem);margin-top:22px}
h1 .sub{display:block;margin-top:6px;font-size:.45em;font-weight:500;opacity:.8}
.tag{opacity:.78;margin-top:8px;font-size:.95rem}
.lead{font-size:1.15rem;max-width:46ch;margin-top:18px}
.stores{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.btn{display:inline-flex;align-items:center;min-height:52px;padding:12px 22px;border-radius:12px;background:#fff;color:#111;font-weight:500;text-decoration:none}
.btn:hover{text-decoration:underline}
.btn.store{min-height:56px;min-width:188px;gap:12px;padding:8px 20px 8px 18px}
.btn.store svg{width:24px;height:24px;flex:none}
.st{display:flex;flex-direction:column;line-height:1.2;text-align:left}
.st small{font-size:.72rem;font-weight:400;opacity:.8}
.st b{font-size:1.05rem;font-weight:600;white-space:nowrap}
a.btn.store{transition:transform .2s ease,opacity .2s ease}
a.btn.store:hover{text-decoration:none;opacity:.92;transform:translateY(-2px)}
.btn.soon{background:rgba(255,255,255,.1);color:#fff;border:1px dashed rgba(255,255,255,.55);cursor:default}
.btn.soon:hover{text-decoration:none}
.btn.web{flex:0 0 100%;max-width:388px;justify-content:center}
@media (max-width:480px){.btn.store{flex:1 1 140px;min-width:0;gap:8px;padding:8px 10px;justify-content:center}}
.btn.off{background:none;color:#fff;border:1px solid rgba(255,255,255,.4)}
.lead-shot{justify-self:center}
.lead-shot img{border-radius:18px;box-shadow:0 40px 70px -35px rgba(0,0,0,.75);height:auto;width:auto;max-height:560px}
.lead-shot.wide img{max-height:none;width:100%}
.lead-shot.wide video{width:100%;max-height:none}
.lead-shot video{display:block;width:auto;height:auto;max-width:100%;max-height:min(660px,100vh - 130px);border-radius:22px;background:#000;box-shadow:0 40px 70px -35px rgba(0,0,0,.75)}
h2{font-size:clamp(1.4rem,2.6vw,2rem)}
section{padding-top:72px}
.feats{list-style:none;padding:0;margin-top:24px;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));column-gap:48px;border-top:1px solid var(--ink);counter-reset:f}
.feats li{display:flex;gap:18px;padding:18px 0;border-bottom:1px solid var(--line);counter-increment:f}
.feats li::before{content:counter(f,decimal-leading-zero);color:var(--muted);font-variant-numeric:tabular-nums}
.head{display:flex;justify-content:space-between;align-items:center;gap:16px}
.arrows{display:flex;gap:8px}
.arrows button{width:44px;height:44px;border:1px solid var(--line);border-radius:10px;background:none;color:var(--ink);font:inherit;cursor:pointer}
.arrows button:disabled{opacity:.35;cursor:default}
.rail{display:flex;gap:14px;overflow-x:auto;scroll-snap-type:x mandatory;scrollbar-width:none;margin-top:24px}
.rail::-webkit-scrollbar{display:none}
.rail img{flex:none;height:520px;width:auto;max-width:none;border-radius:14px;background:var(--soft);scroll-snap-align:start}
.landscape{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:24px}
.landscape img{width:100%;height:auto;border-radius:14px;background:var(--soft)}
.more{list-style:none;padding:0;margin-top:24px;display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:20px 12px}
.more a{display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center;text-decoration:none;font-size:.82rem;line-height:1.35}
.more .icon{width:min(100%,72px);height:auto;aspect-ratio:1;border-radius:22%;transition:translate .25s}
.more a:hover .icon{translate:0 -4px}
.more a:hover span{text-decoration:underline}
footer{margin-top:80px;padding-block:20px 48px;border-top:1px solid var(--line);color:var(--muted);font-size:.9rem}
footer .wrap{display:flex;flex-wrap:wrap;gap:0 24px}
footer a{display:inline-flex;align-items:center;min-height:44px}
:focus-visible{outline:2px solid currentColor;outline-offset:3px}
@media (max-width:760px){.intro{grid-template-columns:minmax(0,1fr);gap:36px;padding-bottom:48px}.lead-shot img{max-height:440px}.lead-shot:not(.wide) video{max-height:min(560px,100vh - 100px)}.feats,.landscape{grid-template-columns:minmax(0,1fr)}.rail img{height:420px}.more{grid-template-columns:repeat(4,minmax(0,1fr))}}
.lead-shot{position:relative}
@media (min-width:901px){
.intro.stage{grid-template-columns:minmax(0,1fr);justify-items:center;align-content:center;gap:32px;padding-block:8px 40px}
.stage .copy{width:100%;display:grid;grid-template-columns:88px minmax(0,5fr) minmax(0,6fr);column-gap:24px;align-items:center}
.stage .copy>.icon{grid-area:1/1/3/2;width:88px;height:88px}
.stage h1{grid-area:1/2;margin:0;align-self:end;font-size:2.6rem}
.stage .tag{grid-area:2/2;align-self:start;margin-top:4px}
.stage .lead{grid-area:1/3;margin:0;font-size:1.02rem}
.stage .stores{grid-area:2/3;margin-top:14px}
.stage .btn{min-height:46px;padding-block:8px}
.stage .lead-shot{width:min(100%,max(560px,(100vh - 310px)*16/9))}
.stage .lead-shot video{width:100%;max-height:none}
}
@media (max-width:760px){
.intro{padding-top:8px;align-content:start}
.story .hero .intro{gap:24px}
.copy{display:grid;grid-template-columns:64px minmax(0,1fr);column-gap:14px;align-items:center}
.copy>*{grid-column:1/-1}
.copy>.icon{grid-area:1/1/3/2;width:64px;height:64px;border-radius:15px}
.copy>h1{grid-area:1/2;margin:0;font-size:1.7rem}
.copy>.tag{grid-area:2/2;margin-top:2px}
.copy>.lead{font-size:1rem;margin-top:16px}
.copy>.stores{margin-top:18px}
.copy .btn{min-height:46px;padding-block:8px}
}
.mark,.fx{display:none}
.feats,.rail,.landscape,.more{position:relative}
.story .hero{position:sticky;top:0;z-index:0;min-height:100vh;min-height:100svh;display:flex;flex-direction:column}
.story .hero>.wrap{position:relative;z-index:2}
.story .intro{flex:1}
.story .hero::after{content:"";position:absolute;inset:0;z-index:3;background:#000;opacity:var(--dim,0);pointer-events:none}
.story main,.story footer{position:relative;z-index:1;background:var(--bg)}
.story main{width:100%;overflow-x:clip}
.story main>section>*{width:min(1080px,100% - 40px);margin-inline:auto}
.story main>section.scene{margin-top:72px;padding-block:72px;color:#fff;background:radial-gradient(90% 70% at 50% 35%,var(--c2),var(--c1) 75%)}
.story .scene .arrows button{color:#fff;border-color:rgba(255,255,255,.35)}
.story .scene .rail{padding-block:48px;margin-top:0;perspective:1400px}
.story .scene .landscape{perspective:1400px}
.story footer{margin-top:0;padding-top:80px;border-top:0}
.story .copy>*{animation:slide .8s cubic-bezier(.2,.7,.2,1) backwards}
.story .copy>.icon{animation:spin 1.1s cubic-bezier(.2,.7,.2,1) backwards}
.story .copy>:nth-child(2){animation-delay:.08s}.story .copy>:nth-child(3){animation-delay:.14s}.story .copy>:nth-child(4){animation-delay:.2s}.story .copy>:nth-child(5){animation-delay:.26s}
.story .lead-shot img,.story .lead-shot video{animation:depth 1.2s cubic-bezier(.2,.7,.2,1) .15s backwards}
@keyframes slide{from{opacity:0;transform:translateX(-70px);filter:blur(12px)}}
@keyframes spin{from{opacity:0;transform:perspective(600px) rotateY(-360deg) scale(2.4)}}
@keyframes depth{from{opacity:0;transform:perspective(1500px) translate3d(0,40vh,-500px) rotateX(55deg)}}
__FX__
@media (max-width:760px){.cube{display:none}.story .hero .fx{opacity:.4}}
"""

SCRIPT = """<script>
(function () {
  try { var t = localStorage.getItem("tk-theme"); if (t) document.documentElement.dataset.theme = t; } catch (e) {}
  // Copy deterrent for casual visitors. Links and the support address keep the normal menu.
  ["contextmenu", "copy", "cut", "dragstart"].forEach(function (type) {
    document.addEventListener(type, function (ev) {
      var at = ev.target.nodeType === 1 ? ev.target : ev.target.parentElement;
      if (type === "dragstart" ? !(at && at.tagName === "IMG") && at && at.closest("a") : at && at.closest(type === "contextmenu" ? "a" : ".mail")) return;
      ev.preventDefault();
    });
  });
  var clamp = function (v) { return Math.max(0, Math.min(1, v)); };
  var ease = function (v) { return 1 - Math.pow(1 - v, 3); };
  var make = function (tag, cls) { var n = document.createElement(tag); n.className = cls; return n; };
  var root = document.documentElement;
  function motion() {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches || innerHeight < 600) return;
__PROPS__
    // Scenes for the products the home page only shows as cards.
    var extra = {
      meltup: function (fx) {
        var list = [];
        for (var i = 0; i < 28; i++) { var n = make("div", "drop"); fx.appendChild(n); list.push(n); }
        return function (p, w, h) {
          list.forEach(function (n, i) {
            var fall = (p * (1 + (i % 5) * .3) + (i * .618) % 1) % 1;
            n.style.transform = "translate(" + (w * ((i * .377) % 1)) + "px," + (h * fall) + "px) rotate(45deg)";
            n.style.opacity = .8 - fall * .6;
          });
        };
      },
      smartsight: function (fx) {
        var list = [];
        for (var i = 0; i < 5; i++) { var n = make("div", "ring"); fx.appendChild(n); list.push(n); }
        return function (p, w, h) {
          list.forEach(function (n, i) {
            var u = (p * 1.6 + i / list.length) % 1;
            n.style.transform = "translate(" + (w * (w > 760 ? .72 : .5) - 100) + "px," + (h * (w > 760 ? .5 : .75) - 100) + "px) scale(" + (.5 + u * 4) + ")";
            n.style.opacity = .5 * (1 - u);
          });
        };
      }
    };

    root.classList.add("story");
    var hero = document.querySelector(".hero"), fx = hero.querySelector(".fx"), mark = hero.querySelector(".mark");
    var shot = hero.querySelector(".lead-shot"), scene = document.querySelector("section.scene");
    var kind = props[hero.dataset.app] || extra[hero.dataset.app], move = kind ? kind(fx, hero) : null;
    var flyers = [].slice.call(document.querySelectorAll(".feats li, .rail img, .landscape img, .more li"));
    var smooth = new Map(), start = null, raf = 0, moving = false;

    function follow(key, target) {
      var v = smooth.has(key) ? smooth.get(key) : target;
      v += (target - v) * .16;
      if (Math.abs(target - v) < .002) v = target; else moving = true;
      smooth.set(key, v);
      return v;
    }

    function draw(now) {
      raf = 0; moving = false;
      start = start || now;
      var vh = innerHeight, intro = ease(clamp((now - start) / 1600));
      var end = scrollY + vh >= root.scrollHeight - 2;
      if (intro < 1) moving = true;
      // A hero taller than the screen scrolls until its end shows, then holds.
      hero.style.top = Math.min(0, vh - hero.offsetHeight) + "px";
      var p = follow(hero, clamp(scrollY / hero.offsetHeight));
      var w = hero.clientWidth, h = hero.clientHeight;
      hero.style.transform = "scale(" + (1 - .1 * p) + ")";
      hero.style.setProperty("--dim", .7 * p);
      if (move) move(intro * .62 + p * .38, w, h);
      mark.style.transform = "translateX(" + (w * (.55 - (intro * .3 + p * .9))) + "px)";
      shot.style.transform = "perspective(1500px) translateY(" + (-p * vh * .12) + "px) rotateY(" + (-p * 24) + "deg) rotateX(" + (p * 10) + "deg) scale(" + (1 + p * .12) + ")";

      if (scene) {
        var top = scene.getBoundingClientRect().top, open = clamp((vh - top) / (vh * .55));
        scene.style.clipPath = open < 1 ? "circle(" + (Math.pow(open, 1.2) * Math.hypot(scene.clientWidth / 2, vh * 1.2)) + "px at 50% 0)" : "";
      }

      flyers.forEach(function (el) {
        // Measured from the untransformed layout position, so the animation cannot feed back into itself.
        var box = el.offsetParent.getBoundingClientRect(), y = box.top + el.offsetTop;
        if (y > vh * 1.3) { smooth.delete(el); }
        var i = [].indexOf.call(el.parentNode.children, el), lag = el.tagName === "IMG" ? (i % 4) * .18 : (el.parentNode.classList.contains("more") ? i * .12 : (i % 2) * .15);
        var t = ease(follow(el, end ? 1 : clamp((vh - y) / (vh * .22) - lag))), away = 1 - t;
        el.style.opacity = t;
        if (el.tagName === "IMG") {
          el.style.transform = t === 1 ? "" : "translate3d(0," + (away * 40) + "px," + (-away * 500) + "px) rotateX(" + (away * 55) + "deg) rotateY(" + (away * 30) + "deg)";
        } else if (el.parentNode.classList.contains("more")) {
          el.style.transform = t === 1 ? "" : "perspective(600px) rotateY(" + (-away * 360) + "deg) scale(" + (1 + away * .8) + ")";
        } else {
          el.style.transform = t === 1 ? "" : "translateX(" + (-away * 70) + "px)";
          el.style.filter = t === 1 ? "" : "blur(" + (away * 10) + "px)";
        }
      });
      if (moving) queue();
    }
    function queue() { if (!raf) raf = requestAnimationFrame(draw); }
    addEventListener("scroll", queue, { passive: true });
    addEventListener("resize", queue);
    addEventListener("load", queue);
    queue();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var rail = document.querySelector(".rail"), btns = document.querySelectorAll("[data-step]");
    motion();
    var video = document.querySelector(".lead-shot video");
    if (video && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var auto = function () {
        // Stop once the next section covers the hero.
        if (scrollY > video.closest(".hero").offsetHeight * .7) video.pause();
        else if (video.paused && !video.dataset.stopped) video.play().catch(function () {});
      };
      // A visitor who pauses it keeps it paused.
      video.addEventListener("pause", function () {
        if (scrollY <= video.closest(".hero").offsetHeight * .7) video.dataset.stopped = "1";
      });
      video.addEventListener("play", function () { delete video.dataset.stopped; });
      addEventListener("scroll", auto, { passive: true });
      auto();
    }
    if (!rail) return;
    var calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    function update() {
      btns[0].disabled = rail.scrollLeft < 4;
      btns[1].disabled = rail.scrollLeft > rail.scrollWidth - rail.clientWidth - 4;
    }
    btns.forEach(function (b) {
      b.addEventListener("click", function () {
        rail.scrollBy({ left: Number(b.dataset.step) * (rail.firstElementChild.offsetWidth + 14), behavior: calm ? "auto" : "smooth" });
      });
    });
    rail.addEventListener("scroll", update, { passive: true });
    addEventListener("resize", update);
    addEventListener("load", update);
    update();
  });
})();
</script>"""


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
    for tag in re.findall(r'<img [^>]*loading="lazy"[^>]*>', block.split('class="shots', 1)[1]):
        local = re.search(r'data-shot="([^"]+)"', tag)
        size = re.search(r'width="(\d+)" height="(\d+)"', tag)
        shots.append((local.group(1) if local else None,
                      re.search(r' src="([^"]+)"', tag).group(1),
                      size.groups() if size else None))
    return {
        "icon": icon.group(1) if icon else None,
        "play": play.group(1) if play else None,
        "name": re.sub(r"\s*<small>(.*?)</small>", r": \1", re.sub(r"</?a\b[^>]*>", "", name)),
        "shots": shots,
        "wide": 'class="shots wide"' in block,
    }


# Intro videos shown in place of the hero screenshot, one file per language.
VIDEOS = {"inkclash": ("/assets/video/ink-clash-v2-{lang}", 1280, 720),
          "meltup": ("/assets/video/melt-up-{lang}", 720, 1280)}


PLAY_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M4 2.5v19a1 1 0 0 0 1.5.86L21 12 5.5 1.64A1 1 0 0 0 4 2.5z"/></svg>'
APPLE_ICON = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.4 12.7c0-2.4 2-3.6 2.1-3.7-1.1-1.7-2.9-1.9-3.5-1.9-1.5-.2-2.9.9-3.7.9s-1.900-.9-3.200-.8c-1.600 0-3.100 1-4 2.400-1.700 3-.4 7.300 1.200 9.700.8 1.200 1.800 2.500 3 2.400 1.200 0 1.700-.8 3.200-.8s1.900.8 3.200.8 2.200-1.200 3-2.300c.9-1.300 1.300-2.700 1.300-2.700s-2.600-1-2.600-4zM14 5.600c.7-.8 1.100-2 1-3.100-1 0-2.200.7-2.900 1.500-.6.7-1.200 1.900-1 3 1.100.1 2.200-.6 2.900-1.400z"/></svg>'


def store_links(source):
    """Return {key: url} from the LINKS object in index.html; empty values are left out."""
    table = source[source.index("var LINKS = {"):source.index("};", source.index("var LINKS = {"))]
    return {k: v for k, v in re.findall(r'"((?:ios|play|web)\.\w+)": "([^"]*)"', table) if v}


def shared_effects(source):
    """The per-app scroll effects live in index.html; the detail pages reuse that code."""
    js = source[source.index("  var span = function (v, a, b)"):source.index("  var scenes = panels.map")]
    css = source[source.index("  .story .mark {"):source.index("  .story .rail { display: flex;")]
    css += """.drop { width: 12px; height: 12px; border-radius: 0 50% 50% 50%; background: #a8e4ff; }
.ring { width: 200px; height: 200px; border-radius: 50%; border: 2px solid #fff; }"""
    return js.rstrip(), css.rstrip()


def url(path):
    return path if path.startswith("http") else "/" + path


def path_of(slug, lang):
    return f"/apps/{slug}/" if lang == "vi" else f"/en/apps/{slug}/"


def alternates(vi, en):
    return "\n".join(f'<link rel="alternate" hreflang="{lang}" href="{SITE}{path}">'
                     for lang, path in (("vi", vi), ("en", en), ("x-default", en)))


def page(app_id, lang, cards, text, links, script):
    slug, prefix, category, titles = APPS[app_id]
    c, t, u = cards[app_id], text[lang], UI[lang]
    e = html.escape

    def name_of(a):
        return NAMES.get(a, {}).get(lang, cards[a]["name"])

    def icon_of(a, size):
        src = cards[a]["icon"]
        if not src:
            return f'<span class="icon eye" aria-hidden="true" style="width:{size}px;height:{size}px">{EYE}</span>'
        return f'<img class="icon" src="{e(url(src))}" alt="" width="{size}" height="{size}">'

    name = name_of(app_id)
    desc = t[f"{prefix}_d"]
    feats = [t[k] for k in sorted((k for k in t if re.fullmatch(prefix + r"_f\d+", k)),
                                  key=lambda k: int(k.rsplit("f", 1)[1]))]
    title = f"{name} — {titles[lang]} | Takaction"
    canonical = SITE + path_of(slug, lang)
    icon = url(c["icon"]) if c["icon"] else None
    image = (icon if icon.startswith("http") else SITE + icon) if icon else f"{SITE}/assets/logo-512.png"
    shots = [(url("assets/shots/" + local.replace("*", lang)) if local else src, size)
             for local, src, size in c["shots"]]

    play = c["play"] or links.get("play." + app_id)
    ios = links.get("ios." + app_id)

    schema = [{
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Takaction", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": name, "item": canonical},
        ],
    }]
    if play or ios:  # unreleased apps are not described as installable software
        schema.append({
            "@context": "https://schema.org",
            "@type": "MobileApplication",
            "name": name,
            "description": desc,
            "url": canonical,
            "inLanguage": lang,
            "applicationCategory": category,
            "operatingSystem": ", ".join(n for n, u_ in (("Android", play), ("iOS", ios)) if u_),
            "image": image,
            "screenshot": [s if s.startswith("http") else SITE + s for s, _ in shots],
            "installUrl": play or ios,
            "author": {"@type": "Organization", "name": "Takaction", "url": SITE + "/"},
        })
    ld = json.dumps(schema, ensure_ascii=False, indent=1).replace("<", "\\u003c")

    # Each store shows a download button once it has a link, and "coming soon" until then.
    def store(tag, attrs, icon, small, name, extra=""):
        return (f'<{tag} class="btn store{extra}"{attrs}>{icon}'
                f'<span class="st"><small>{small}</small><b>{name}</b></span></{tag}>')

    buttons = "".join(store("a", f' href="{e(href)}" target="_blank" rel="noopener"', icon, u["store_get"], name)
                      for href, icon, name in ((play, PLAY_ICON, "Google Play"), (ios, APPLE_ICON, "App Store")) if href)
    for href, icon, store_name in ((play, PLAY_ICON, "Google Play"), (ios, APPLE_ICON, "App Store")):
        if not href:  # not on this store yet
            buttons += store("span", "", icon, u["store_soon"], store_name, " soon")
    web = links.get("web." + app_id)  # playable in the browser counts as released
    if web:
        buttons = f'<a class="btn web" href="{e(web)}" target="_blank" rel="noopener">{u["web"]}</a>' + buttons

    kind = u["art"] if app_id == "smartsight" else u["shots"]

    def img(n, src, size, lazy=True):
        dims = f' width="{size[0]}" height="{size[1]}"' if size else ""
        return (f'<img src="{e(src)}" alt="{e(name)} — {e(kind.lower())} {n}"{dims}'
                + (' loading="lazy">' if lazy else ">"))

    is_wide = lambda size: bool(size) and int(size[0]) > int(size[1])
    tall = [img(n, s, z) for n, (s, z) in enumerate(shots, 1) if not is_wide(z)]
    wide = [img(n, s, z) for n, (s, z) in enumerate(shots, 1) if is_wide(z)]
    first_src, first_size = shots[0]
    hero_shot = img(1, first_src, first_size, lazy=False)

    video, video_w, video_h = VIDEOS.get(app_id, ("", 0, 0))
    video = video.replace("{lang}", lang)
    if video:  # muted, so it may start by itself; the controls let the visitor turn sound on
        hero_media = (f'<video controls muted loop playsinline preload="metadata" controlslist="nodownload" '
                      f'width="{video_w}" height="{video_h}" poster="{video}.jpg" aria-label="{e(name)} — {u["video"]}">'
                      f'<source src="{video}.mp4" type="video/mp4"></video>')
    else:
        hero_media = hero_shot

    gallery = ""
    if tall:
        gallery += (f'<div class="rail" tabindex="0" role="region" aria-label="{e(name)} — {e(kind.lower())}">'
                    + "\n".join(tall) + "</div>")
    if wide:
        gallery += '<div class="landscape">' + "\n".join(wide) + "</div>"
    arrows = (f'<div class="arrows"><button type="button" data-step="-1" aria-label="{u["prev"]}">←</button>'
              f'<button type="button" data-step="1" aria-label="{u["next"]}">→</button></div>') if tall else ""

    hidden = "".join(f"&#{ord(c)};" for c in MAIL)
    support = f'<a class="mail" href="&#109;&#97;&#105;&#108;&#116;&#111;&#58;{hidden}">{e(t["support"])}: {hidden}</a>'
    others = "".join(
        f'<li><a href="{path_of(APPS[a][0], lang)}">{icon_of(a, 72)}<span>{e(name_of(a).split(":")[0].split(" – ")[0])}</span></a></li>'
        for a in APPS if a != app_id)
    other_lang = "en" if lang == "vi" else "vi"
    short, _, rest = name.replace(" – ", ": ").partition(": ")
    heading = e(short) + (f' <span class="sub">{e(rest)}</span>' if rest else "")
    stage = " stage" if video and video_w > video_h else ""  # landscape video gets the full width
    c1, c2 = COLOURS[app_id]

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
<meta name="theme-color" content="{c1}">
<link rel="icon" type="image/png" href="/assets/logo-64.png">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/apps/apps.css">
<script type="application/ld+json">
{ld}
</script>
{script}
</head>
<body>
<div class="hero" data-app="{app_id}" style="--c1:{c1};--c2:{c2}">
<div class="mark" aria-hidden="true">{e(name.split(":")[0].split(" – ")[0])}</div>
<div class="fx" aria-hidden="true"></div>
<header class="wrap bar">
  <a href="/#apps">← {u["all"]}</a>
  <a href="{path_of(slug, other_lang)}" hreflang="{other_lang}" lang="{other_lang}">{u["switch"]}</a>
</header>
<div class="wrap intro{stage}">
  <div class="copy">
    {icon_of(app_id, 96)}
    <h1>{heading}</h1>
    <p class="tag">{e(t[f"{prefix}_tag"])}</p>
    <p class="lead">{e(desc)}</p>
    <div class="stores">{buttons}</div>
  </div>
  <div class="lead-shot gallery shots{" wide" if (video_w > video_h if video else is_wide(first_size)) else ""}">{hero_media}</div>
</div>
</div>
<main class="wrap" style="--c1:{c1};--c2:{c2}">
  <section>
    <h2>{u["feats"]}</h2>
    <ul class="feats">{"".join(f"<li>{e(f)}</li>" for f in feats)}</ul>
  </section>
  <section class="scene">
    <div class="head"><h2>{kind}</h2>{arrows}</div>
    {gallery}
  </section>
  <section>
    <h2>{u["other"]}</h2>
    <ul class="more">{others}</ul>
  </section>
</main>
<footer><div class="wrap">
  <a href="/privacy/{slug}/">{e(t["policy"])}</a>
  {support}
  <a href="/">© Takaction · {u["home"]}</a>
</div></footer>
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
    links = store_links(source)
    js, fx_css = shared_effects(source)
    script = SCRIPT.replace("__PROPS__", js)
    for app_id, (slug, *_) in APPS.items():
        for lang in ("vi", "en"):
            write(ROOT / path_of(slug, lang).strip("/") / "index.html", page(app_id, lang, cards, text, links, script))
    write(ROOT / "apps" / "apps.css", CSS.replace("__FX__", fx_css))
    write(ROOT / "sitemap.xml", sitemap())


if __name__ == "__main__":
    main()
