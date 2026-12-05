// ตรรกะใบงานบทที่ 13 (ฟังก์ชันบริสุทธิ์) ใช้ทั้งในหน้าแอปและทดสอบด้วย node
const R13 = { sbt: 0.03, local: 0.10, wht: 0.01 };
const r0 = x => Math.round(x);
function sbtOf(base) { const sbt = r0(base * R13.sbt), local = r0(sbt * R13.local); return { sbt, local, total: sbt + local }; }

// ใบงาน 1 ก: ดอกเบี้ยเงินให้กู้ (หัวข้อ 13.4 และ 13.10.1)
function loanTest(o) {
  // o: {principal, rate, market, months, purpose:'interest'|'support', repeated:bool, share, heldMonths, reasonable:bool}
  const affiliate = o.share >= 25 && o.heldMonths >= 6;
  const inScope = o.repeated && o.purpose === 'interest' || o.repeated && affiliate;
  const actual = r0(o.principal * o.rate / 100 * o.months / 12);
  const marketI = r0(o.principal * o.market / 100 * o.months / 12);
  const useMarket = !o.reasonable && marketI > actual;
  let status, base = 0;
  if (affiliate) { status = 'exempt'; }
  else if (!inScope) { status = 'out'; }
  else { status = 'tax'; base = useMarket ? marketI : actual; }
  const t = sbtOf(base);
  return { affiliate, inScope, actual, marketI, useMarket, status, base, ...t,
           citAddBack: !o.reasonable && marketI > actual ? marketI - actual : 0 };
}

// ใบงาน 1 ข: ขายอสังหาริมทรัพย์ (หัวข้อ 13.5)
function propertySale(o) {
  // o: {price, appraisal, usedInBusiness:bool, heldYears}
  const taxable = o.usedInBusiness || o.heldYears < 5;
  const base = taxable ? Math.max(o.price, o.appraisal) : 0;
  const t = sbtOf(base);
  const stampIfNot = taxable ? 0 : Math.ceil(Math.max(o.price, o.appraisal) / 200);
  return { taxable, base, ...t, stamp: stampIfNot, wrongStamp: Math.ceil(o.price / 200), wht: r0(o.price * R13.wht) };
}

// ใบงาน 2: อากรแสตมป์ (ตาราง 13.2 และหัวข้อ 13.6.2)
const STAMP = {
  '1': { name: 'ลักษณะ 1 เช่าที่ดิน โรงเรือน สิ่งปลูกสร้าง', per: 1000, payer: 'ผู้ให้เช่า' },
  '2': { name: 'ลักษณะ 2 โอนหุ้น หุ้นกู้ พันธบัตร', per: 1000, payer: 'ผู้โอน' },
  '3': { name: 'ลักษณะ 3 เช่าซื้อทรัพย์สิน', per: 1000, payer: 'ผู้ให้เช่าซื้อ' },
  '4': { name: 'ลักษณะ 4 จ้างทำของ', per: 1000, payer: 'ผู้รับจ้าง' },
  '5': { name: 'ลักษณะ 5 กู้ยืมเงินหรือเบิกเงินเกินบัญชี', per: 2000, cap: 10000, payer: 'ผู้ให้กู้' },
  '28': { name: 'ลักษณะ 28 ใบรับการโอนอสังหาริมทรัพย์', per: 200, payer: 'ผู้ออกใบรับ', residual: true }
};
function stampDuty(type, amount, taxedByVatOrSbt) {
  const s = STAMP[type];
  if (s.residual && taxedByVatOrSbt) return { duty: 0, payer: s.payer, note: 'ไม่ต้องเสีย เพราะจำนวนเงินเสีย VAT หรือภาษีธุรกิจเฉพาะแล้ว' };
  let duty = Math.ceil(amount / s.per);
  if (s.cap) duty = Math.min(duty, s.cap);
  return { duty, payer: s.payer, note: '' };
}
function stampSurcharge(duty, mode, days) {
  // mode 'self' นำมาขอเสียเอง ตามจำนวนวันนับจากวันที่ต้องเสีย; 'officer' เจ้าพนักงานตรวจพบ (มาตรา 113 และ 114 ตามหัวข้อ 13.6.2)
  let mult;
  if (mode === 'officer') mult = 6; else mult = days <= 15 ? 0 : days <= 90 ? 2 : 5;
  return { mult, surcharge: duty * mult, total: duty * (1 + mult) };
}

if (typeof module !== 'undefined') module.exports = { loanTest, propertySale, stampDuty, stampSurcharge, STAMP, sbtOf };
