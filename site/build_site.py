#!/usr/bin/env python3
"""สร้างเว็บใน docs/ จากแอปรายบทใน site/src/ และค่าแบรนด์ใน site/brand.json

ใช้: python3 site/build_site.py
เปลี่ยนโลโก้: แทนไฟล์ docs/brand/logo.png (ไม่ต้องรันใหม่)
เปลี่ยนชื่อแบรนด์: แก้ site/brand.json แล้วรันใหม่
รหัสเข้าแอปรายบท (สกิล chapter-app-access-code): site/codes.local.json {"02": "AT02XXXX", ...}
  ไฟล์นี้อยู่ใน .gitignore ห้าม commit; หน้า docs/chNN.html เข้ารหัสด้วย site/tools/mkgate.js
"""
import html, json, os, pathlib, re, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE, DOCS = ROOT / "site", ROOT / "docs"
B = json.loads((SITE / "brand.json").read_text(encoding="utf-8"))
B["author"] = " · ".join(f'<span style="white-space:nowrap">{a}</span>' for a in B.get("authors", [B["author"]]))

SRC_LOGO = '<img src="logo.png" alt="Dr VIT">'
SRC_ORG = '<span class="org">Siam edu.</span>'
SRC_SERIES = "Dr VIT · Siam edu."
sys.path.insert(0, str(SITE))
import data_block  # noqa: E402  แท็บแบบทดสอบ โจทย์ ประเมินตนเอง อภิธานศัพท์ จาก data/chNN.json

NAV_CSS = ("<style>.atx-nav{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.9rem;margin:0 0 4px}"
           ".atx-nav a{color:var(--accent,#0d6466);font-weight:700;text-decoration:none}"
           ".atx-nav a:hover{text-decoration:underline}"
           "main>*{min-width:0}.tbl,table{max-width:100%}"
           ".brand img{height:56px;max-width:100%}@media (max-width:480px){.brand img{height:44px}}</style>")


def title_of(s):
    m = re.search(r"<h1>([^<]+)", s)
    t = html.unescape(m.group(1)).strip() if m else ""
    return re.sub(r"^แอปบทที่\s*\d+\s*", "", t)


CODES_FILE = SITE / "codes.local.json"
CODES = json.loads(CODES_FILE.read_text(encoding="utf-8")) if CODES_FILE.exists() else {}


def lock(plain, n, code, title):
    """เข้ารหัสหน้าแอปบทที่ n ด้วยรหัสของบทนั้น เก็บฉบับไม่เข้ารหัสไว้ที่ build/plain/ (อยู่นอก docs)"""
    plain_dir = ROOT / "build" / "plain"
    plain_dir.mkdir(parents=True, exist_ok=True)
    src = plain_dir / f"ch{n:02d}.html"
    src.write_text(plain, encoding="utf-8")
    env = dict(os.environ, GATE_LOGO=B["logo"], GATE_LOGO_ALT=html.escape(B["logo_alt"]),
               GATE_FOOTER="© 2569 " + " · ".join(B.get("authors", [])))
    subprocess.run(["node", str(SITE / "tools" / "mkgate.js"), str(src), str(DOCS / f"ch{n:02d}.html"),
                    code, str(n), title, B["book"], code[:2]], check=True, env=env, stdout=subprocess.DEVNULL)


def build():
    pages = sorted((SITE / "src").glob("ch*.html"))
    nums = [int(p.stem[2:]) for p in pages]
    chapters, errors = [], []
    for i, p in enumerate(pages):
        n = nums[i]
        s = p.read_text(encoding="utf-8")
        for needle, want in ((SRC_LOGO, 1), (SRC_ORG, 1), ("</head>", 1), ("<main>", 1)):
            if s.count(needle) != want:
                errors.append(f"{p.name}: '{needle}' พบ {s.count(needle)} ครั้ง")
        dj = SITE / "data" / f"ch{n:02d}.json"
        if dj.exists():
            if s.count("<!--ATX:DATA-->") != 1:
                errors.append(f"{p.name}: มี data/ch{n:02d}.json แต่ไม่พบ <!--ATX:DATA--> หนึ่งครั้ง")
            s = s.replace("<!--ATX:DATA-->", data_block.render(json.loads(dj.read_text(encoding="utf-8"))))
        s = s.replace(SRC_LOGO, f'<img src="{B["logo"]}" alt="{B["logo_alt"]}" data-atx-logo>')
        s = s.replace(SRC_ORG, f'<span class="org">{B["org"]}</span>' if B["org"] else "")
        s = s.replace(SRC_SERIES, B["series"])
        s = s.replace("</head>", f'{NAV_CSS}\n</head>', 1)
        links = ['<a href="./">สารบัญแอปประจำเล่ม</a>']
        if i > 0:
            links.append(f'<a href="ch{nums[i-1]:02d}.html">บทที่ {nums[i-1]}</a>')
        if i < len(pages) - 1:
            links.append(f'<a href="ch{nums[i+1]:02d}.html">บทที่ {nums[i+1]}</a>')
        s = s.replace("<main>", '<main>\n<nav class="atx-nav" aria-label="นำทาง">' + " · ".join(links) + "</nav>", 1)
        code = CODES.get(f"{n:02d}")
        if not code:
            errors.append(f"ch{n:02d}: ไม่มีรหัสใน site/codes.local.json (ห้ามขึ้นหน้าแอปที่ไม่ล็อก)")
            continue
        lock(s, n, code, title_of(s))
        chapters.append((n, title_of(s)))
    if errors:
        print("\n".join(errors)); sys.exit(1)

    (DOCS / "gate.js").unlink(missing_ok=True)  # เลิกใช้รหัสเดียวทั้งเล่ม (6 ธ.ค. 2569)

    rows = "\n".join(
        f'<li><a href="ch{n:02d}.html"><span class="no">บทที่ {n}</span><span class="t">{html.escape(t)}</span></a></li>'
        for n, t in chapters)
    idx = (SITE / "index.template.html").read_text(encoding="utf-8")
    idx = (idx.replace("__ROWS__", rows).replace("__LOGO__", B["logo"]).replace("__ALT__", B["logo_alt"])
              .replace("__ORG_SPAN__", f'<span class="org">{B["org"]}</span>' if B["org"] else "").replace("__SERIES__", B["series"]).replace("__BOOK__", B["book"])
              .replace("__AUTHOR__", B["author"]))
    (DOCS / "index.html").write_text(idx, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    try:
        import qrcode
        (DOCS / "qr").mkdir(exist_ok=True)
        for n, _ in chapters:
            qrcode.make(f'{B["site_url"]}ch{n:02d}.html', border=1).save(DOCS / "qr" / f"ch{n:02d}.png")
        qrcode.make(B["site_url"], border=1).save(DOCS / "qr" / "index.png")
    except ImportError:
        print("ข้าม QR: ยังไม่ได้ติดตั้ง qrcode")
    print("สร้างแล้ว", len(chapters), "บท:", ", ".join(str(n) for n, _ in chapters))


if __name__ == "__main__":
    build()
