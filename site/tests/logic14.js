// ตรรกะใบงานบทที่ 14 (ฟังก์ชันบริสุทธิ์) ใช้ทั้งในหน้าแอปและทดสอบด้วย node
const r0 = x => Math.round(x);
const CIT = 0.20;

// ใบงาน 1: ปรับราคาโอนเข้าช่วงราคาตลาด (หัวข้อ 14.5 ตัวอย่าง 14.1)
function tpAdjust(o) {
  // o: {cost, markup, low, high, median} ร้อยละ
  const agreed = r0(o.cost * (1 + o.markup / 100));
  const at = p => r0(o.cost * (1 + p / 100));
  let pos = o.markup < o.low ? 'below' : o.markup > o.high ? 'above' : 'inside';
  const rows = pos === 'below' ? [
    { label: 'ปรับเข้าจุดต่ำสุดของช่วง', pct: o.low, price: at(o.low) },
    { label: 'ปรับเข้ามัธยฐานตามแนวปฏิบัติ', pct: o.median, price: at(o.median) }
  ].map(r => ({ ...r, adj: r.price - agreed, tax: r0((r.price - agreed) * CIT) })) : [];
  return { agreed, pos, rows, gapTax: rows.length ? rows[1].tax - rows[0].tax : 0 };
}

// ใบงาน 2 ก: ค่าบริการในเครือ (ตัวอย่าง 14.2)
function serviceFee(o) {
  // o: {paid, provable, markup}
  const accepted = Math.min(o.paid, r0(o.provable * (1 + o.markup / 100)));
  const risk = o.paid - accepted;
  return { accepted, risk, tax: r0(risk * CIT) };
}
// ใบงาน 2 ข: เบี้ยปรับและเงินเพิ่ม (กรณี 14.13.3) มาตรา 22 หนึ่งเท่า ลดได้ไม่ต่ำกว่าร้อยละ 50 มาตรา 27 ร้อยละ 1.5 ต่อเดือน ไม่เกินภาษี
function penalty(o) {
  // o: {addBack:[ปีละ], months:[จำนวนเดือน], penaltyPct}
  const years = o.addBack.map((a, i) => {
    const tax = r0(a * CIT), pen = r0(tax * o.penaltyPct / 100);
    const sur = Math.min(tax, r0(tax * 0.015 * o.months[i]));
    return { addBack: a, tax, pen, months: o.months[i], sur, total: tax + pen + sur };
  });
  const sum = k => years.reduce((s, y) => s + y[k], 0);
  return { years, tax: sum('tax'), pen: sum('pen'), sur: sum('sur'), total: sum('total'), perExtraMonth: r0(sum('tax') * 0.015) };
}

// ใบงาน 3: เครดิตภาษีต่างประเทศ (ตัวอย่าง 14.3)
function ftc(o) {
  // o: {income, foreignPct, expense}
  const foreign = r0(o.income * o.foreignPct / 100);
  const net = o.income - o.expense;
  const thai = Math.max(0, r0(net * CIT));
  const credit = Math.min(foreign, thai);
  return { foreign, net, thai, credit, payable: thai - credit, excess: foreign - credit };
}

// ใบงาน 4: เงินปันผลจากต่างประเทศ มาตรา 5 วีสติ (ตัวอย่าง 14.4)
function dividend(o) {
  // o: {amount, share, heldMonths, statutoryPct, actualPct, taxedProfit:bool, readActual:bool}
  const c1 = o.share >= 25 && o.heldMonths >= 6;
  const testRate = o.readActual ? o.actualPct : o.statutoryPct;
  const c2 = testRate >= 15 && o.taxedProfit;
  const exempt = c1 && c2;
  return { c1, c2, testRate, exempt, tax: exempt ? 0 : r0(o.amount * CIT) };
}

if (typeof module !== 'undefined') module.exports = { tpAdjust, serviceFee, penalty, ftc, dividend };
