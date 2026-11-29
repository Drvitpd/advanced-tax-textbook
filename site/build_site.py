#!/usr/bin/env python3
"""สร้างเว็บใน docs/ จากแอปรายบทใน site/src/ และค่าแบรนด์ใน site/brand.json

ใช้: python3 site/build_site.py
เปลี่ยนโลโก้: แทนไฟล์ docs/brand/logo.png (ไม่ต้องรันใหม่)
เปลี่ยนชื่อแบรนด์หรือรหัส: แก้ site/brand.json แล้วรันใหม่
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE, DOCS = ROOT / "site", ROOT / "docs"
B = json.loads((SITE / "brand.json").read_text(encoding="utf-8"))
B["author"] = " · ".join(f'<span style="white-space:nowrap">{a}</span>' for a in B.get("authors", [B["author"]]))

SRC_LOGO = '<img src="logo.png" alt="Dr VIT">'
SRC_ORG = '<span class="org">Siam edu.</span>'
SRC_SERIES = "Dr VIT · Siam edu."

NAV_CSS = ("<style>.atx-nav{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.9rem;margin:0 0 4px}"
           ".atx-nav a{color:var(--accent,#0d6466);font-weight:700;text-decoration:none}"
           ".atx-nav a:hover{text-decoration:underline}"
           "main>*{min-width:0}.tbl,table{max-width:100%}"
           ".brand img{height:56px;max-width:100%}@media (max-width:480px){.brand img{height:44px}}</style>")


def title_of(s):
    m = re.search(r"<h1>([^<]+)", s)
    t = html.unescape(m.group(1)).strip() if m else ""
    return re.sub(r"^แอปบทที่\s*\d+\s*", "", t)


DATA_CSS = ("<style>.atx-tabs{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}"
            ".atx-tabs button{background:transparent;color:var(--accent,#0d6466);border:1px solid var(--accent,#0d6466)}"
            ".atx-tabs button[aria-selected=true]{background:var(--accent,#0d6466);color:#fff}"
            ".atx-pane[hidden]{display:none}.atx-q{border:1px solid var(--line,#d5dbe3);border-radius:8px;padding:12px 14px;margin-bottom:10px}"
            ".atx-q .lo{font-size:.78rem;color:var(--gate,#a86a12);font-weight:700}.atx-q .fb{margin-top:6px;font-size:.92rem;padding:6px 10px;border-radius:6px;display:none}"
            ".atx-q .fb.show{display:block}.atx-q .fb.ok{background:var(--accent-soft,#e1efef)}.atx-q .fb.no{background:var(--stop-soft,#f8e3e1)}"
            ".atx-g input{width:100%;font:inherit;padding:6px 8px;border:1px solid var(--line,#d5dbe3);border-radius:6px;margin-bottom:8px;background:var(--paper,#fff);color:var(--ink,#15233a)}"
            "details.atx-d{border:1px solid var(--line,#d5dbe3);border-radius:8px;padding:8px 12px;margin-bottom:8px}</style>")


def render_data(d):
    """สร้างแท็บแบบทดสอบ ประเมินตนเอง อภิธานศัพท์ และกรณีศึกษา จาก data/chNN.json"""
    e = html.escape
    tabs = [("quiz", f"แบบทดสอบ {len(d['quiz'])} ข้อ")]
    if d.get("problems"): tabs.append(("prob", "แนวตอบโจทย์"))
    if d.get("selfcheck"): tabs.append(("self", "ประเมินตนเอง"))
    if d.get("glossary"): tabs.append(("gloss", "อภิธานศัพท์"))
    if d.get("cases_extra"): tabs.append(("case", "กรณีศึกษาเพิ่มเติม"))
    out = [DATA_CSS, '<section class="lab" id="atx-data"><span class="lab-tag">ท้ายบท</span><h2>แบบทดสอบและทบทวน</h2>',
           '<div class="atx-tabs" role="tablist">']
    for i, (k, t) in enumerate(tabs):
        out.append(f'<button type="button" role="tab" data-tab="{k}" aria-selected="{"true" if i == 0 else "false"}">{e(t)}</button>')
    out.append("</div>")
    q = ['<div class="atx-pane" data-pane="quiz"><p>เลือกคำตอบแล้วดูเฉลยทันที คะแนน <b id="atx-score">0 / %d</b></p>' % len(d["quiz"])]
    for x in d["quiz"]:
        opts = "".join(f'<label class="opt"><input type="radio" name="atxq{x["no"]}" value="{j}"> {"กขคง"[j]}. {e(o)}</label>' for j, o in enumerate(x["opts"]))
        q.append(f'<div class="atx-q" data-ans="{x["ans"]}" data-why="{e(x["why"])}"><div class="lo">ข้อ {x["no"]} · {e(x["lo"])} · {e(x["level"])}</div><div>{e(x["q"])}</div>{opts}<div class="fb"></div></div>')
    q.append("</div>")
    out += q
    if d.get("problems"):
        out.append('<div class="atx-pane" data-pane="prob" hidden>')
        for x in d["problems"]:
            out.append(f'<details class="atx-d"><summary><b>{e(x["no"])}</b> · {e(x["lo"])} · {e(x["level"])}<br>{e(x["q"])}</summary><p>{e(x["guidance"])}</p></details>')
        out.append("</div>")
    if d.get("selfcheck"):
        out.append('<div class="atx-pane" data-pane="self" hidden><p>ทำเครื่องหมายเมื่อทำได้ตามหลักฐานที่ระบุ (บันทึกไว้ในเครื่องนี้เท่านั้น)</p>')
        for i, x in enumerate(d["selfcheck"]):
            out.append(f'<label class="opt"><input type="checkbox" data-self="{i}"> <span><b>{e(x["lo"])}</b> ({e(x["level"])}) {e(x["evidence"])} · ทบทวน {e(x["goto"])}</span></label>')
        out.append("</div>")
    if d.get("glossary"):
        out.append('<div class="atx-pane atx-g" data-pane="gloss" hidden><input type="search" id="atx-gs" placeholder="ค้นคำไทยหรืออังกฤษ"><div class="tbl"><table><thead><tr><th>ศัพท์ไทย</th><th>คำเต็มอังกฤษ</th><th>ความหมาย</th></tr></thead><tbody>')
        for x in d["glossary"]:
            out.append(f'<tr><td>{e(x["th"])}</td><td>{e(x["en"])}</td><td>{e(x["def"])}</td></tr>')
        out.append("</tbody></table></div></div>")
    if d.get("cases_extra"):
        out.append('<div class="atx-pane" data-pane="case" hidden>')
        for x in d["cases_extra"]:
            out.append(f'<details class="atx-d"><summary><b>{e(x["no"])} {e(x["title"])}</b> · {e(x["lo"])}<br>{e(x["text"])}</summary><p>{e(x["guidance"])}</p></details>')
        out.append("</div>")
    key = f'atx-self-ch{d["chapter"]:02d}'
    out.append("</section><script>(function(){var r=document.getElementById('atx-data');"
               "r.querySelectorAll('[data-tab]').forEach(function(b){b.addEventListener('click',function(){r.querySelectorAll('[data-tab]').forEach(function(x){x.setAttribute('aria-selected',x===b?'true':'false')});"
               "r.querySelectorAll('[data-pane]').forEach(function(p){p.hidden=p.getAttribute('data-pane')!==b.getAttribute('data-tab')})})});"
               "var qs=r.querySelectorAll('.atx-q'),done={};qs.forEach(function(q,i){q.querySelectorAll('input').forEach(function(inp){inp.addEventListener('change',function(){"
               "var ok=Number(inp.value)===Number(q.dataset.ans),fb=q.querySelector('.fb');fb.className='fb show '+(ok?'ok':'no');"
               "fb.textContent=(ok?'ถูกต้อง: ':'ยังไม่ถูก คำตอบคือ '+'กขคง'.charAt(q.dataset.ans)+': ')+q.dataset.why;done[i]=ok;"
               "var s=0;for(var k in done){if(done[k])s++}document.getElementById('atx-score').textContent=s+' / '+qs.length})})});"
               "var KEY='" + key + "',st={};try{st=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}"
               "r.querySelectorAll('[data-self]').forEach(function(c){c.checked=!!st[c.dataset.self];c.addEventListener('change',function(){st[c.dataset.self]=c.checked;try{localStorage.setItem(KEY,JSON.stringify(st))}catch(e){}})});"
               "var gs=document.getElementById('atx-gs');if(gs)gs.addEventListener('input',function(){var t=gs.value.toLowerCase();"
               "r.querySelectorAll('[data-pane=gloss] tbody tr').forEach(function(tr){tr.style.display=tr.textContent.toLowerCase().indexOf(t)>-1?'':'none'})})})();</script>")
    return "\n".join(out)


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
            s = s.replace("<!--ATX:DATA-->", render_data(json.loads(dj.read_text(encoding="utf-8"))))
        s = s.replace(SRC_LOGO, f'<img src="{B["logo"]}" alt="{B["logo_alt"]}" data-atx-logo>')
        s = s.replace(SRC_ORG, f'<span class="org">{B["org"]}</span>' if B["org"] else "")
        s = s.replace(SRC_SERIES, B["series"])
        s = s.replace("</head>", f'{NAV_CSS}\n<script src="gate.js"></script>\n</head>', 1)
        links = ['<a href="./">สารบัญแอปประจำเล่ม</a>']
        if i > 0:
            links.append(f'<a href="ch{nums[i-1]:02d}.html">บทที่ {nums[i-1]}</a>')
        if i < len(pages) - 1:
            links.append(f'<a href="ch{nums[i+1]:02d}.html">บทที่ {nums[i+1]}</a>')
        s = s.replace("<main>", '<main>\n<nav class="atx-nav" aria-label="นำทาง">' + " · ".join(links) + "</nav>", 1)
        (DOCS / f"ch{n:02d}.html").write_text(s, encoding="utf-8")
        chapters.append((n, title_of(s)))
    if errors:
        print("\n".join(errors)); sys.exit(1)

    gate = (SITE / "gate.template.js").read_text(encoding="utf-8")
    gate = (gate.replace("__GATE_HASH__", B["gate_hash"]).replace("__BOOK__", B["book"])
            .replace("__GATE_LOGO__", B.get("logo_stacked", B["logo"])).replace("__ALT__", B["logo_alt"])
            .replace("__AUTHOR__", B["author"]))
    (DOCS / "gate.js").write_text(gate, encoding="utf-8")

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
