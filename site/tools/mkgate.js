// ดัดแปลงจากสกิล chapter-app-access-code: รับโลโก้ ข้อความโลโก้ และบรรทัดท้ายจากตัวแปรแวดล้อม GATE_LOGO GATE_LOGO_ALT GATE_FOOTER
// สร้างแอปที่ล็อกด้วยรหัสเข้าแอป: เนื้อหาแอปเข้ารหัส AES-GCM คีย์จาก PBKDF2(รหัส)
const fs=require('fs'); const {webcrypto:wc}=require('crypto');
// ใช้: node mkgate.js <index.html> <chNN.html> <CODE> <chNo> "<ชื่อบท>" "<ชื่อตำรา>" [PREFIX]
const [,, src, out, code, chNo, title, book='ตำรา', PREFIX=code.slice(0,2).toUpperCase()] = process.argv;
const N=parseInt(chNo,10), NN=String(N).padStart(2,'0');
if(!new RegExp('^'+PREFIX+NN+'[A-Z]{4}$').test(code.toUpperCase())) { console.error('รหัสต้องเป็นรูป '+PREFIX+NN+'XXXX'); process.exit(1); }
(async()=>{
  const html=fs.readFileSync(src,'utf8');
  const salt=wc.getRandomValues(new Uint8Array(16)), iv=wc.getRandomValues(new Uint8Array(12));
  const base=await wc.subtle.importKey('raw',new TextEncoder().encode(code.toUpperCase()),'PBKDF2',false,['deriveKey']);
  const key=await wc.subtle.deriveKey({name:'PBKDF2',salt,iterations:150000,hash:'SHA-256'},base,{name:'AES-GCM',length:256},false,['encrypt']);
  const ct=new Uint8Array(await wc.subtle.encrypt({name:'AES-GCM',iv},key,new TextEncoder().encode(html)));
  const b64=x=>Buffer.from(x).toString('base64');
  const logo=process.env.GATE_LOGO||(html.match(/src="(data:image\/png;base64,[^"]+)"/)||[])[1]||'';
  const logoAlt=process.env.GATE_LOGO_ALT||'Dr.VIT &amp; PD';
  const foot=process.env.GATE_FOOTER||'© 2569 ดร.วิทยา อรุณศิริเพ็ชร และ อาจารย์พงษ์ธร ดวงปัญญา';
  const page=`<!DOCTYPE html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>แอปบทที่ ${N} · ${book}</title>
<link href="https://fonts.googleapis.com/css2?family=Anuphan:wght@500;600;700&family=Sarabun:wght@400;600&display=swap" rel="stylesheet">
<style>:root{--ink:#1B2230;--accent:#C25A22;--bg:#F7F6F4;--card:#fff;--muted:#5F6673;--line:#E2DFDA}
@media (prefers-color-scheme:dark){:root{--ink:#ECEAE6;--accent:#F08A4B;--bg:#16181D;--card:#1F2228;--muted:#A3A9B4;--line:#343843}}
*{box-sizing:border-box}body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:var(--bg);color:var(--ink);font-family:Sarabun,system-ui,sans-serif;padding:20px}
.box{background:var(--card);border:1px solid var(--line);border-radius:14px;max-width:440px;width:100%;padding:26px}
.mark{background:#fff;border-radius:8px;padding:4px 8px;display:inline-block}.mark img{height:40px;display:block}
h1{font-family:Anuphan;font-size:21px;margin:14px 0 4px}.m{color:var(--muted);font-size:14px;margin:0 0 14px}
input[type=password],input[type=text]{width:100%;font-size:20px;letter-spacing:2px;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);text-transform:uppercase}
label{display:block;margin:10px 0;font-size:14px}button{margin-top:6px;width:100%;padding:11px;font-family:Anuphan;font-size:16px;font-weight:600;border:0;border-radius:8px;background:var(--accent);color:#fff;cursor:pointer}
.chno{display:table;margin-top:16px;background:var(--accent);color:#fff;font-family:Anuphan;font-weight:700;font-size:28px;line-height:1.2;padding:6px 18px;border-radius:10px}.hint{font-size:14px;color:var(--muted);margin:6px 0 0}.err{color:#B3261E;font-size:14px;min-height:20px;margin-top:8px}.f{color:var(--muted);font-size:12px;margin-top:14px}</style></head>
<body><div class="box"><span class="mark"><img alt="${logoAlt}" src="${logo}"></span>
<div class="chno">บทที่ ${N}</div><h1>${title}</h1><p class="m">สำหรับผู้ซื้อ${book} ใส่รหัสเข้าแอปที่พิมพ์ไว้หน้าเปิดบทที่ ${N} (ตัวพิมพ์เล็กหรือใหญ่ก็ได้)</p>
<input id="c" type="password" autocomplete="off" placeholder="รหัสเข้าแอป" onkeydown="if(event.key==='Enter')__atxGo()"><p class="hint">รหัสของบทที่ ${N} ขึ้นต้นด้วย ${PREFIX}${NN}</p>
<label><input type="checkbox" onchange="c.type=this.checked?'text':'password'"> แสดงรหัส</label>
<label><input type="checkbox" id="rm"> จำรหัสในเครื่องนี้</label>
<button onclick="__atxGo()">เปิดแอป</button><div class="err" id="e"></div>
<div class="f">แอปทำงานในเบราว์เซอร์ ไม่ส่งข้อมูลออกจากเครื่อง · ${foot}</div></div>
<script>
const __ATX_P={s:"${b64(salt)}",i:"${b64(iv)}",d:"${b64(ct)}"},__ATX_K="app-code-${PREFIX}-${NN}";
const __ATX_u=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
async function __atxOpen(code,rem){const b=await crypto.subtle.importKey('raw',new TextEncoder().encode(code.trim().toUpperCase()),'PBKDF2',false,['deriveKey']);
const k=await crypto.subtle.deriveKey({name:'PBKDF2',salt:__ATX_u(__ATX_P.s),iterations:150000,hash:'SHA-256'},b,{name:'AES-GCM',length:256},false,['decrypt']);
const t=new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:__ATX_u(__ATX_P.i)},k,__ATX_u(__ATX_P.d)));if(rem){try{localStorage.setItem(__ATX_K,code.trim().toUpperCase())}catch(x){}}document.open();document.write(t);document.close();}
async function __atxGo(){const v=document.getElementById('c').value;document.getElementById('e').textContent='กำลังตรวจรหัส…';
try{await __atxOpen(v,document.getElementById('rm').checked)}
catch(x){const c=v.trim().toUpperCase();const m=c.match(/^${PREFIX}(\\d\\d)/);document.getElementById('e').textContent=(m&&+m[1]!==${N})?('รหัสนี้เป็นของบทที่ '+(+m[1])+' แต่หน้านี้คือแอปบทที่ ${N} กรุณาเปิดแอปบทที่ '+(+m[1])+' หรือใส่รหัสของบทที่ ${N}'):'รหัสไม่ถูกต้อง ตรวจรหัสที่หน้าเปิดบทที่ ${N} อีกครั้ง'}}
try{const s=localStorage.getItem(__ATX_K);if(s)__atxOpen(s).catch(()=>{try{localStorage.removeItem(__ATX_K)}catch(x){}})}catch(x){}
</script></body></html>`;
  fs.writeFileSync(out,page); console.log('ok',out,page.length);
})();
