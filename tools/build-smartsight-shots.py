#!/usr/bin/env python3
"""Draw illustrated store-style shots for Smart Sight Assistant (it has no screenshots yet).

Run:  python3 tools/build-smartsight-shots.py
Output: assets/shots/smartsight/{vi,en}/*.svg

Screen texts and colors follow the app source. The app UI is English only, so only
the captions are translated. Replace with real screenshots once they exist.
"""
import html
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets/shots/smartsight"
BLUE, INK, MUTED, BG, SOFT, WARN, WARN_INK = "#0A4DA3", "#0E1B2C", "#3B4A5E", "#EEF3F9", "#DCE8F8", "#FFE9CF", "#7A3000"


def text(x, y, s, size=18, fill=INK, bold=False, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{700 if bold else 400}" '
            f'text-anchor="{anchor}">{html.escape(s)}</text>')


def box(x, y, w, h, fill="#fff", r=18, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'


def button(y, label, h=62, fill=BLUE, ink="#fff"):
    return box(70, y, 333, h, fill, 20) + text(236, y + h / 2 + 8, label, 23, ink, True, "middle")


def eye(x, y, color):
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{color}" stroke-width="3.5" stroke-linejoin="round">'
            '<path d="M-22 0s8-14 22-14 22 14 22 14-8 14-22 14S-22 0-22 0z"/><circle r="6.5"/></g>')


def home():
    o = [text(72, 252, "Good morning", 28, bold=True), text(72, 280, "What would you like to read?", 18, MUTED),
         box(70, 300, 333, 184, BLUE, 30), '<circle cx="236" cy="356" r="34" fill="#fff"/>', eye(236, 356, BLUE),
         text(236, 428, "Read a label", 31, "#fff", True, "middle"), text(236, 458, "Medicine or food", 19, "#fff", anchor="middle"),
         box(70, 498, 333, 88), '<circle cx="108" cy="542" r="24" fill="#DCE8F8"/>',
         f'<g fill="none" stroke="{BLUE}" stroke-width="4"><circle cx="105" cy="539" r="9"/><path d="M112 546l8 8"/></g>',
         text(146, 536, "Magnifier", 22, bold=True), text(146, 564, "Zoom in to read small print", 16, MUTED)]
    for x, fill, title, sub in ((70, WARN, "Allergy profile", "Foods to avoid"), (241, SOFT, "Voice and colors", "Speed and theme")):
        o += [box(x, 598, 162, 112), f'<circle cx="{x + 34}" cy="630" r="18" fill="{fill}"/>',
              text(x + 16, 674, title, 16, bold=True), text(x + 16, 697, sub, 15, MUTED)]
    o.append(button(724, "My plan", 54, SOFT, INK))
    return "".join(o)


def scan():
    o = [box(70, 232, 333, 96), text(90, 270, "Hold the label inside the frame.", 18, bold=True),
         text(90, 300, "I will guide you with my voice.", 16, MUTED), box(70, 342, 333, 330, "#14202F", 24),
         box(128, 400, 217, 190, "#F6F1E7", 8), text(146, 436, "OAT CRACKERS", 20, bold=True),
         text(146, 470, "BEST IF USED BY", 14, MUTED), text(146, 496, "12 MAR 2027", 22, bold=True),
         text(146, 536, "CONTAINS: WHEAT,", 15), text(146, 558, "MILK", 15)]
    for d in ("M90 400v-38h40", "M343 362h40v38", "M90 614v38h40", "M343 652h40v-38"):
        o.append(f'<path d="{d}" fill="none" stroke="#fff" stroke-width="5"/>')
    o += [box(158, 610, 156, 44, BLUE, 22), text(236, 639, "Hold steady", 20, "#fff", True, "middle"),
          button(692, "Take photo", 82)]
    return "".join(o)


def result():
    return "".join([
        text(72, 252, "Result", 28, bold=True),
        box(70, 272, 333, 92, WARN, 18), text(90, 310, "Contains milk:", 22, WARN_INK, True),
        text(90, 342, "on your allergy list", 20, WARN_INK, True),
        box(70, 376, 333, 96), text(90, 408, "Food", 15, MUTED), text(90, 444, "Oat crackers", 23, bold=True),
        box(70, 484, 333, 130, extra=f'stroke="{BLUE}" stroke-width="3"'), text(90, 516, "Date", 15, MUTED),
        text(90, 550, "12 MAR 2027", 26, bold=True), text(90, 578, "Best if used by is about quality.", 16, MUTED),
        text(90, 600, "It is not a safety date.", 16, MUTED),
        box(70, 626, 333, 82), text(90, 656, "Allergy words", 15, MUTED), text(90, 688, "WHEAT, MILK", 22, bold=True),
        button(722, "Read it to me", 58)])


def themes():
    o = [text(72, 252, "Voice and colors", 28, bold=True)]
    for y, label, bg, ink, on in ((280, "Light: dark on white", "#fff", INK, False),
                                  (376, "Dark: yellow on black", "#000", "#FFFF00", True),
                                  (472, "Match my phone", SOFT, INK, False)):
        o += [box(70, y, 333, 82, extra=f'stroke="{BLUE}" stroke-width="{3 if on else 0}"'),
              box(90, y + 19, 44, 44, bg, 10, f'stroke="{INK}" stroke-width="2"'), text(112, y + 48, "Aa", 17, ink, True, "middle"),
              text(150, y + 48, label, 19, bold=on)]
    o += [box(70, 580, 333, 190, "#000"), text(90, 620, "12 MAR 2027", 34, "#FFFF00", True),
          text(90, 668, "CONTAINS:", 26, "#FFFF00", True), text(90, 706, "WHEAT, MILK", 26, "#FFFF00", True),
          text(90, 746, "Large text, high contrast", 17, "#FFFF00")]
    return "".join(o)


def privacy():
    o = [text(72, 252, "Privacy and my data", 27, bold=True)]
    for y, lines in ((280, ("Photos are not saved.", "The picture is read on this phone", "and then thrown away.")),
                     (412, ("What you scan stays", "on this phone.", "No internet permission.")),
                     (544, ("Your allergy list and recent labels", "are saved only on this phone,", "not copied to backups."))):
        o += [box(70, y, 333, 118), text(90, y + 38, lines[0], 18, bold=True),
              text(90, y + 68, lines[1], 17, MUTED), text(90, y + 94, lines[2], 17, MUTED)]
    o.append(button(688, "Delete my data on this phone", 62, SOFT, INK))
    return "".join(o)


SHOTS = [
    ("01-home", home, ("Một nút để đọc nhãn", "Chữ to, nút to, dễ bấm"), ("One button to read", "Large text, big touch targets")),
    ("02-scan", scan, ("Hướng dẫn bằng giọng nói", "Giúp bạn đặt nhãn vào khung"), ("Voice guidance", "Helps you frame the label")),
    ("03-result", result, ("Hạn dùng và dị ứng", "Cảnh báo rõ ràng, đọc to"), ("Dates and allergens", "Clear alerts, read aloud")),
    ("04-themes", themes, ("Tương phản cao", "Chọn màu dễ nhìn nhất"), ("High contrast", "Pick the colors you see best")),
    ("05-privacy", privacy, ("Dữ liệu ở lại trên máy", "Ảnh không được lưu"), ("Stays on your phone", "Photos are not saved")),
]

for lang, index in (("vi", 2), ("en", 3)):
    (OUT / lang).mkdir(parents=True, exist_ok=True)
    for shot in SHOTS:
        name, draw, (title, sub) = shot[0], shot[1], shot[index]
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 473 840" width="473" height="840" '
               'font-family="system-ui, -apple-system, Segoe UI, Roboto, sans-serif">'
               '<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="#7a4dff"/><stop offset="1" stop-color="#2f1d8f"/></linearGradient></defs>'
               + box(0, 0, 473, 840, "url(#g)", 0)
               + text(236, 78, title, 33, "#fff", True, "middle") + text(236, 118, sub, 20, "#E3DAFF", anchor="middle")
               + box(46, 160, 381, 720, "#101418", 48) + box(56, 170, 361, 700, BG, 40)
               + '<circle cx="236" cy="192" r="7" fill="#101418"/>' + draw() + "</svg>")
        (OUT / lang / f"{name}.svg").write_text(svg, encoding="utf-8")
    print("wrote", OUT / lang)
