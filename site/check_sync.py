#!/usr/bin/env python3
"""ตรวจ site/data/chNN.json เทียบข้อความบทจาก Doc

ใช้: python3 site/check_sync.py NN work/chNN_doc.txt
อ่านข้อสอบในเล่มรูปแบบ **ข้อ n** [LOx · ระดับ] คำถาม ตามด้วยตัวเลือก ก. ถึง ง. บรรทัดละข้อ
แล้วเทียบ q opts lo level กับ json ทุกข้อ และตรวจว่าป้าย LO ทุกข้อมีในตาราง LO ของบท
ออกด้วยรหัส 1 ถ้าพบจุดต่าง
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HEAD = re.compile(r"^\*{0,2}ข้อ\s*(\d+)\*{0,2}\s*\[\s*(LO\d+)\s*·\s*([^\]]+?)\s*\]\s*(.+)$")
OPT = re.compile(r"^([กขคง])\.\s*(.+)$")


def parse(text):
    items, cur = {}, None
    for raw in text.splitlines():
        line = raw.strip()
        m = HEAD.match(line)
        if m:
            cur = {"no": int(m.group(1)), "lo": m.group(2), "level": m.group(3).strip(), "q": m.group(4).strip(), "opts": []}
            items[cur["no"]] = cur
            continue
        m = OPT.match(line)
        if cur is not None and m and len(cur["opts"]) < 4:
            cur["opts"].append(m.group(2).strip())
    return items


def main():
    if len(sys.argv) != 3:
        print(__doc__); sys.exit(2)
    n = int(sys.argv[1])
    text = pathlib.Path(sys.argv[2]).read_text(encoding="utf-8")
    data = json.loads((ROOT / "site" / "data" / f"ch{n:02d}.json").read_text(encoding="utf-8"))
    book = parse(text)
    los = set(re.findall(r"^\s*(LO\d+)\s*$", text, re.M))
    diffs = []
    if len(book) != len(data["quiz"]):
        diffs.append(f"จำนวนข้อ: เล่ม {len(book)} แอป {len(data['quiz'])}")
    for q in data["quiz"]:
        b = book.get(q["no"])
        if not b:
            diffs.append(f"ข้อ {q['no']}: ไม่พบในเล่ม"); continue
        for k in ("q", "lo", "level"):
            if b[k] != q[k]:
                diffs.append(f"ข้อ {q['no']} {k}: เล่ม «{b[k]}» แอป «{q[k]}»")
        if b["opts"] != q["opts"]:
            diffs.append(f"ข้อ {q['no']} opts: เล่ม {b['opts']} แอป {q['opts']}")
        if not 0 <= q["ans"] < len(q["opts"]):
            diffs.append(f"ข้อ {q['no']}: ans นอกช่วง")
        if los and q["lo"] not in los:
            diffs.append(f"ข้อ {q['no']}: {q['lo']} ไม่อยู่ในตาราง LO ของบท")
        lens = [len(o) for o in q["opts"]]
        right, others = lens[q["ans"]], [l for i, l in enumerate(lens) if i != q["ans"]]
        if others and right > 1.3 * max(others):
            diffs.append(f"ข้อ {q['no']}: ตัวเลือกถูกยาวกว่าตัวลวงเกินร้อยละ 30 (คำใบ้)")
    print(f"บทที่ {n}: ข้อสอบในเล่ม {len(book)} ข้อ ป้าย LO ในตาราง {sorted(los)}")
    if diffs:
        print("พบจุดต่าง", len(diffs), "จุด"); print("\n".join(diffs)); sys.exit(1)
    print("ตรงกัน 0 จุดต่าง")


if __name__ == "__main__":
    main()
