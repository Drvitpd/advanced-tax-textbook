#!/usr/bin/env python3
"""ตรวจว่า site/data/chNN.json ตรงกับข้อความบทจาก Doc

ใช้: python3 site/check_sync.py NN work/chNN_doc.md
- เทียบคำถาม ตัวเลือก ป้าย LO และระดับ ของปรนัยทุกข้อ (ต้องต่างกัน 0 จุด)
- ตรวจว่าป้าย LO ทุกข้อมีในตาราง LO ของบท
- ตรวจคำใบ้: ตัวเลือกถูกยาวกว่าตัวลวงที่ยาวที่สุดเกินร้อยละ 30 หรือมีเลขมาตราเฉพาะตัวถูก (รายงานเป็นคำเตือน)
รองรับรูปแบบข้อสอบในเล่มสองแบบ
  **ข้อ 1** \\[LO1 · เข้าใจ\\] คำถาม...      (คำถามอยู่บรรทัดเดียวกับป้าย)
  **ข้อ 1** (LO1 · จำ)  + บรรทัดถัดไปเป็นคำถาม
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LETTERS = "กขคง"


def clean(s):
    s = s.replace("\\[", "[").replace("\\]", "]").replace("\\", "")
    s = re.sub(r"\*\*|__", "", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_quiz(md):
    out = []
    heads = list(re.finditer(r"^\*\*ข้อ (\d+)\*\*\s*(.*)$", md, re.M))
    for i, h in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(md)
        block = md[h.end():end]
        stop = re.search(r"^\*\*(?!ข้อ)", block, re.M)
        if stop:
            block = block[:stop.start()]
        head = clean(h.group(2))
        m = re.match(r"[\[(]\s*(LO\d)\s*·\s*([^\])]+?)\s*[\])]\s*(.*)$", head)
        if not m:
            continue
        lo, level, q = m.group(1), m.group(2).strip(), m.group(3)
        opts, qlines = {}, ([q] if q else [])
        for line in block.splitlines():
            line = clean(line)
            if not line:
                continue
            om = re.match(r"^([กขคง])\.\s*(.+)$", line)
            if om:
                opts[om.group(1)] = om.group(2)
            elif not opts:
                qlines.append(line)
        out.append({"no": int(h.group(1)), "lo": lo, "level": level, "q": " ".join(qlines).strip(),
                    "opts": [opts.get(c, "") for c in LETTERS]})
    return out


def parse_cases(md):
    """**กรณีศึกษาสำหรับข้อ 17–20** ข้อความ  คืน {เลขข้อ: (หัว, ข้อความ)}"""
    out = {}
    for m in re.finditer(r"^\*\*(กรณีศึกษา[^*]*?ข้อ\s*(\d+)\s*[–-]\s*(\d+))\*\*\s*(.+)$", md, re.M):
        for k in range(int(m.group(2)), int(m.group(3)) + 1):
            out[k] = (clean(m.group(1)), clean(m.group(4)))
    return out


def parse_lo(md):
    los = {}
    for line in md.splitlines():
        cells = [clean(c) for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        for j, c in enumerate(cells):
            m = re.match(r"^(LO\d)\b\s*(.*)$", c)
            if m:
                text = m.group(2) or (cells[j + 2] if j + 2 < len(cells) else "")
                level = cells[j + 1] if not m.group(2) else (cells[j - 1] if j else "")
                los.setdefault(m.group(1), {"level": level, "text": text, "row": cells})
                break
    return los


def main(n, docpath):
    md = pathlib.Path(docpath).read_text(encoding="utf-8")
    data = json.loads((ROOT / "site" / "data" / f"ch{n:02d}.json").read_text(encoding="utf-8"))
    book = {q["no"]: q for q in parse_quiz(md)}
    los = parse_lo(md)
    cases = parse_cases(md)
    diffs, warns = [], []
    if len(book) != len(data["quiz"]):
        diffs.append(f"จำนวนข้อ: เล่ม {len(book)} แอป {len(data['quiz'])}")
    for q in data["quiz"]:
        b = book.get(q["no"])
        if not b:
            diffs.append(f"ข้อ {q['no']}: ไม่พบในเล่ม"); continue
        for k in ("q", "lo", "level"):
            if clean(q[k]) != b[k]:
                diffs.append(f"ข้อ {q['no']} {k}: เล่ม «{b[k]}» แอป «{q[k]}»")
        for j in range(4):
            if clean(q["opts"][j]) != b["opts"][j]:
                diffs.append(f"ข้อ {q['no']} ตัวเลือก {LETTERS[j]}: เล่ม «{b['opts'][j]}» แอป «{q['opts'][j]}»")
        bc = cases.get(q["no"], ("", ""))
        if clean(q.get("case", "")) != bc[1] or clean(q.get("case_title", "")) != bc[0]:
            diffs.append(f"ข้อ {q['no']} กรณีศึกษา: เล่ม «{bc[0]} {bc[1][:40]}» แอป «{q.get('case_title','')} {q.get('case','')[:40]}»")
        if q["lo"] not in los:
            diffs.append(f"ข้อ {q['no']}: {q['lo']} ไม่อยู่ในตาราง LO")
        if not q.get("why"):
            diffs.append(f"ข้อ {q['no']}: ไม่มีเหตุผลเฉลย")
        right = q["opts"][q["ans"]]
        wrong = [o for j, o in enumerate(q["opts"]) if j != q["ans"]]
        if len(right) > 1.3 * max(len(o) for o in wrong):
            warns.append(f"ข้อ {q['no']}: ตัวเลือกถูกยาว {len(right)} อักขระ ตัวลวงยาวสุด {max(len(o) for o in wrong)}")
        cite = re.compile(r"(มาตรา|ฉบับที่)\s*[\d/]+")
        if cite.search(right) and not any(cite.search(o) for o in wrong):
            warns.append(f"ข้อ {q['no']}: มีเลขมาตราหรือเลขฉบับเฉพาะตัวถูก")
    pos = [q["ans"] for q in data["quiz"]]
    if len(pos) >= 8 and max(pos.count(k) for k in range(4)) > -(-len(pos) // 4) + 1:
        warns.append("ตำแหน่งเฉลยเอนไปทางใดทางหนึ่ง: " + " ".join(LETTERS[k] + str(pos.count(k)) for k in range(4)))
    for g in data.get("glossary", []):
        if not g.get("th") or not g.get("en"):
            diffs.append(f"อภิธานศัพท์: ช่องว่าง {g}")
    print(f"บทที่ {n}: ปรนัย {len(data['quiz'])} ข้อ ต่างจากเล่ม {len(diffs)} จุด")
    for d in diffs:
        print("  [ต่าง]", d)
    for w in warns:
        print("  [เตือนคำใบ้]", w)
    return 1 if diffs else 0


if __name__ == "__main__":
    sys.exit(main(int(sys.argv[1]), sys.argv[2]))
