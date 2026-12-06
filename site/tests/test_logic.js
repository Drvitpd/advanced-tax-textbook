const a = require('assert');
const L13 = require('./logic13.js'), L14 = require('./logic14.js');
// บทที่ 13 ตัวอย่าง 13.1
let r = L13.loanTest({ principal: 10e6, rate: 1, market: 5, months: 12, purpose: 'interest', repeated: true, share: 0, heldMonths: 0, reasonable: false });
a.deepStrictEqual([r.status, r.base, r.sbt, r.local, r.total, r.citAddBack], ['tax', 500000, 15000, 1500, 16500, 400000]);
r = L13.loanTest({ principal: 20e6, rate: 4, market: 5, months: 12, purpose: 'interest', repeated: true, share: 60, heldMonths: 48, reasonable: true });
a.deepStrictEqual([r.status, r.actual, r.total], ['exempt', 800000, 0]);
r = L13.loanTest({ principal: 5e6, rate: 2, market: 5, months: 12, purpose: 'support', repeated: false, share: 0, heldMonths: 0, reasonable: true });
a.strictEqual(r.status, 'out');
// ปรนัยข้อ 3
a.strictEqual(L13.sbtOf(500000).total, 16500);
// ตัวอย่าง 13.2
r = L13.propertySale({ price: 45e6, appraisal: 38e6, usedInBusiness: true, heldYears: 12 });
a.deepStrictEqual([r.base, r.sbt, r.local, r.total, r.stamp, r.wrongStamp, r.wht], [45e6, 1350000, 135000, 1485000, 0, 225000, 450000]);
a.strictEqual(L13.propertySale({ price: 36e6, appraisal: 38e6, usedInBusiness: true, heldYears: 12 }).total, 1254000);
// ปรนัยข้อ 4 และโจทย์คำนวณ 1
a.strictEqual(L13.propertySale({ price: 20e6, appraisal: 25e6, usedInBusiness: true, heldYears: 3 }).total, 825000);
a.strictEqual(L13.propertySale({ price: 8e6, appraisal: 7.5e6, usedInBusiness: true, heldYears: 3 }).total, 264000);
a.strictEqual(L13.sbtOf(1200000).total, 39600);
// ตัวอย่าง 13.3 และปรนัยข้อ 5 6
a.strictEqual(L13.stampDuty('4', 30e6).duty, 30000);
a.strictEqual(L13.stampDuty('5', 20e6).duty, 10000);
a.strictEqual(L13.stampDuty('5', 10e6).duty, 5000);
a.strictEqual(L13.stampDuty('5', 30e6).duty, 10000);
a.strictEqual(L13.stampDuty('5', 3e6).duty, 1500);
a.strictEqual(L13.stampDuty('5', 4e6).duty * 5, 10000);
a.strictEqual(L13.stampDuty('4', 1.2e6).duty, 1200);
a.strictEqual(L13.stampDuty('4', 1200500).duty, 1201);
a.strictEqual(L13.stampDuty('28', 45e6, true).duty, 0);
a.deepStrictEqual(L13.stampSurcharge(5000, 'self', 10), { mult: 0, surcharge: 0, total: 5000 });
a.strictEqual(L13.stampSurcharge(5000, 'self', 60).total, 15000);
a.strictEqual(L13.stampSurcharge(5000, 'self', 120).total, 30000);
a.strictEqual(L13.stampSurcharge(5000, 'officer', 0).total, 35000);
// บทที่ 14 ตัวอย่าง 14.1
r = L14.tpAdjust({ cost: 300e6, markup: 2, low: 5, high: 8, median: 6.5 });
a.deepStrictEqual([r.agreed, r.rows[0].price, r.rows[0].adj, r.rows[0].tax, r.rows[1].price, r.rows[1].adj, r.rows[1].tax, r.gapTax],
  [306e6, 315e6, 9e6, 1.8e6, 319.5e6, 13.5e6, 2.7e6, 900000]);
// โจทย์คำนวณ 1 และปรนัยข้อ 5
r = L14.tpAdjust({ cost: 50e6, markup: 1, low: 4, high: 7, median: 5.5 });
a.deepStrictEqual([r.agreed, r.rows[0].adj, r.rows[0].tax, r.rows[1].adj, r.rows[1].tax], [50.5e6, 1.5e6, 300000, 2.25e6, 450000]);
a.strictEqual(L14.tpAdjust({ cost: 200e6, markup: 2, low: 6, high: 6, median: 6 }).rows[1].tax, 1.6e6);
a.strictEqual(L14.tpAdjust({ cost: 100e6, markup: 6, low: 5, high: 8, median: 6.5 }).pos, 'inside');
// ตัวอย่าง 14.2
r = L14.serviceFee({ paid: 36e6, provable: 20e6, markup: 6 });
a.deepStrictEqual([r.accepted, r.risk, r.tax], [21.2e6, 14.8e6, 2.96e6]);
// กรณี 14.13.3
r = L14.penalty({ addBack: [15e6, 15e6], months: [28, 16], penaltyPct: 50 });
a.deepStrictEqual([r.tax, r.pen, r.years[0].sur, r.years[1].sur, r.sur, r.years[0].total, r.years[1].total, r.total, r.perExtraMonth],
  [6e6, 3e6, 1.26e6, 720000, 1.98e6, 5.76e6, 5.22e6, 10.98e6, 90000]);
// ตัวอย่าง 14.3 และโจทย์คำนวณ 2
r = L14.ftc({ income: 10e6, foreignPct: 10, expense: 4e6 });
a.deepStrictEqual([r.thai, r.credit, r.payable, r.excess], [1.2e6, 1e6, 200000, 0]);
r = L14.ftc({ income: 10e6, foreignPct: 10, expense: 6e6 });
a.deepStrictEqual([r.thai, r.credit, r.payable, r.excess], [800000, 800000, 0, 200000]);
r = L14.ftc({ income: 8e6, foreignPct: 15, expense: 3e6 });
a.deepStrictEqual([r.foreign, r.net, r.thai, r.credit, r.excess], [1.2e6, 5e6, 1e6, 1e6, 200000]);
// ตัวอย่าง 14.4
r = L14.dividend({ amount: 20e6, share: 30, heldMonths: 36, statutoryPct: 20, actualPct: 10, taxedProfit: true, readActual: false });
a.deepStrictEqual([r.exempt, r.tax], [true, 0]);
r = L14.dividend({ amount: 20e6, share: 30, heldMonths: 36, statutoryPct: 20, actualPct: 10, taxedProfit: true, readActual: true });
a.deepStrictEqual([r.exempt, r.tax], [false, 4e6]);
console.log('ผ่านทุกข้อ');
// บทที่ 12: ตรรกะอยู่ในต้นฉบับแอป (ระหว่าง function r2 กับ module.exports)
{
  const fs = require('fs'), path = require('path');
  const h = fs.readFileSync(path.join(__dirname, '../src/ch12.html'), 'utf8');
  const code = h.slice(h.indexOf('function r2('), h.indexOf("if(typeof module!=='undefined')"));
  const L12 = new Function(code + 'return {classify,pp36,zeroRate,symmetric,lvg};')();
  // ตัวอย่าง 12.3 และปรนัยข้อ 4
  let p = L12.pp36(850000, 0.15, 'always', 0.07);
  a.deepStrictEqual([p.base, p.vat, p.short], [1000000, 70000, 10500]);
  a.strictEqual(L12.pp36(425000, 0.15, 'always', 0.07).vat, 35000);
  a.strictEqual(L12.pp36(425000, 0.15, 'once', 0.07).vat, 34212.5);
  a.strictEqual(L12.pp36(425000, 0.15, 'gross', 0.07).vat, 29750);
  // ตัวอย่าง 12.1 12.2 12.5
  a.strictEqual(L12.lvg(1200, 0.10, 0.07).vat, 92.4);
  a.strictEqual(L12.zeroRate(500000, 0.6, 0.07).tax, 14000);
  a.strictEqual(L12.symmetric(500000, 0.4, 0.07).diff, 21000);
  // ปรนัยข้อ 3: ผู้ประกอบการจดทะเบียนซื้อบริการทางอิเล็กทรอนิกส์ อยู่ช่อง 6
  a.strictEqual(L12.classify({ kind: 'service', provider: 'foreign', doneOrUsedTH: true, eService: true, buyerVat: true }).cell, 6);
  console.log('บทที่ 12 ผ่าน');
}
// บทที่ 11: ตรรกะอยู่ในต้นฉบับแอป
{
  const fs = require('fs'), path = require('path');
  const h = fs.readFileSync(path.join(__dirname, '../src/ch11.html'), 'utf8');
  const code = h.slice(h.indexOf('function r2('), h.indexOf("if(typeof module!=='undefined')"));
  const L11 = new Function(code + 'return {decide,cars,average,windowOf,fake};')();
  // ตัวอย่าง 11.2
  const c = L11.cars([{ price: 1200000, kind: 'sedan', purpose: 'asset' }, { price: 900000, kind: 'pickup', purpose: 'asset' },
    { price: 1000000, kind: 'sedan', purpose: 'asset' }, { price: 1000000, kind: 'sedan', purpose: 'stock' }], 0.07);
  a.deepStrictEqual([c.ok, c.no, c.total], [133000, 154000, 287000]);
  // ตัวอย่าง 11.5 และอัตนัยเรื่องร้อยละ 92
  let v = L11.average(60e6, 40e6, 350000); a.deepStrictEqual([v.ok, v.no, v.opt9], [210000, 140000, false]);
  v = L11.average(8, 92, 500000); a.deepStrictEqual([v.ok, v.no, v.opt9], [40000, 460000, true]);
  // ตัวอย่าง 11.3: ม.ค. 2569 ใช้ได้ถึง ก.ค. 2569 รับ ก.ย. ไม่ได้ รับ มิ.ย. ได้
  let w = L11.windowOf(2569, 1, 2569, 9); a.deepStrictEqual([w.lastM, w.ok], [7, false]);
  a.strictEqual(L11.windowOf(2569, 1, 2569, 6).ok, true);
  w = L11.windowOf(2569, 4, 2569, 11); a.deepStrictEqual([w.lastM, w.ok], [10, false]);
  // ตัวอย่าง 11.4
  const f = L11.fake(210000, 18); a.deepStrictEqual([f.pen, f.sur, f.total], [420000, 56700, 686700]);
  console.log('บทที่ 11 ผ่าน');
}
