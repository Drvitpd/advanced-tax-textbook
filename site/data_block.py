"""สร้างส่วนข้อมูลของแอป (แบบทดสอบ โจทย์และแนวตอบ ประเมินตนเอง อภิธานศัพท์ กรณีศึกษา) จาก site/data/chNN.json
build_site.py เรียก render(data) แล้ววางผลแทน <!--ATX:DATA--> ในต้นฉบับ
"""
import json

CSS = """<style>
.atx-tabs{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 14px}
.atx-tabs button{background:transparent;color:var(--accent);border:1px solid var(--accent);font-weight:700;padding:6px 12px;border-radius:999px}
.atx-tabs button[aria-selected=true]{background:var(--accent);color:#fff}
.atx-pane[hidden]{display:none}
.atx-q{border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin-bottom:10px}
.atx-case{background:#F2F7FB;border-left:4px solid #1F3864;border-radius:6px;padding:12px 14px;margin:16px 0 10px;line-height:1.7}
.atx-q .lo{font-size:.78rem;color:var(--gate);font-weight:700}
.atx-q .stem{font-weight:500;margin:2px 0 6px}
.atx-q label{display:flex;gap:8px;align-items:flex-start;padding:3px 6px;border-radius:6px;cursor:pointer}
.atx-q label.ok{background:var(--accent-soft)} .atx-q label.no{background:var(--stop-soft)}
.atx-q .fb{margin-top:6px;font-size:.92rem;padding:6px 10px;border-radius:6px;background:var(--accent-soft)}
.atx-q .fb.no{background:var(--stop-soft)}
.atx-score{font-weight:700;margin:6px 0}
.atx-sc{width:100%;border-collapse:collapse;font-size:.92rem}
.atx-sc td,.atx-sc th{padding:7px 8px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
.atx-gl input{width:100%;font:inherit;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:var(--paper);color:var(--ink);margin-bottom:8px}
.atx-gl dl{margin:0} .atx-gl dt{font-weight:700;margin-top:10px} .atx-gl dt small{color:var(--muted);font-weight:500}
.atx-gl dd{margin:2px 0 0 0;color:var(--ink)}
details.atx-ans{margin-top:8px} details.atx-ans summary{cursor:pointer;color:var(--accent);font-weight:700}
details.atx-ans div{margin-top:6px;padding:8px 10px;border-left:3px solid var(--accent);background:var(--accent-soft);border-radius:0 6px 6px 0}
</style>"""

JS = r"""<script>
(function(){
const D=JSON.parse(document.getElementById('atx-data').textContent);
const $=id=>document.getElementById(id);
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const L='กขคง';
// tabs
const tabs=[...document.querySelectorAll('.atx-tabs button')];
tabs.forEach(b=>b.addEventListener('click',()=>{tabs.forEach(x=>{x.setAttribute('aria-selected',x===b);$(x.dataset.p).hidden=x!==b;});}));
// quiz
let answered=0,correct=0;
$('atx-quiz').innerHTML=D.quiz.map((q,i)=>(q.case&&(i===0||D.quiz[i-1].case!==q.case)?'<div class="atx-case"><b>'+esc(q.case_title||'กรณีศึกษา')+'</b> '+esc(q.case)+'</div>':'')+'<div class="atx-q" data-i="'+i+'"><span class="lo">ข้อ '+q.no+' · '+q.lo+' · '+esc(q.level)+'</span><div class="stem">'+esc(q.q)+'</div>'+
 q.opts.map((o,j)=>'<label><input type="radio" name="atxq'+i+'" value="'+j+'"> '+L[j]+'. '+esc(o)+'</label>').join('')+'<div class="fb" hidden></div></div>').join('');
document.querySelectorAll('.atx-q').forEach(box=>{
 box.addEventListener('change',e=>{
  const q=D.quiz[+box.dataset.i], j=+e.target.value, fb=box.querySelector('.fb');
  if(box.dataset.done) return; box.dataset.done=1; answered++; if(j===q.ans) correct++;
  box.querySelectorAll('input').forEach(x=>x.disabled=true);
  box.querySelectorAll('label')[q.ans].classList.add('ok'); if(j!==q.ans) box.querySelectorAll('label')[j].classList.add('no');
  fb.hidden=false; fb.className='fb'+(j===q.ans?'':' no');
  fb.innerHTML='<b>'+(j===q.ans?'ถูกต้อง':'ยังไม่ถูก คำตอบคือ '+L[q.ans])+'</b> '+esc(q.why);
  $('atx-score').textContent='ตอบแล้ว '+answered+' จาก '+D.quiz.length+' ข้อ ถูก '+correct+' ข้อ'+(answered===D.quiz.length?' (ร้อยละ '+Math.round(100*correct/D.quiz.length)+')':'');
 });});
$('atx-reset').addEventListener('click',()=>{answered=0;correct=0;document.querySelectorAll('.atx-q').forEach(b=>{delete b.dataset.done;b.querySelectorAll('input').forEach(x=>{x.disabled=false;x.checked=false});b.querySelectorAll('label').forEach(l=>l.className='');b.querySelector('.fb').hidden=true;});$('atx-score').textContent='';});
// problems
if($('atx-prob')) $('atx-prob').innerHTML=(D.problems||[]).map(p=>'<div class="atx-q"><span class="lo">'+esc(p.no)+' · '+esc(p.lo)+' · '+esc(p.level)+'</span><div class="stem">'+esc(p.q)+'</div><details class="atx-ans"><summary>เปิดแนวตอบ</summary><div>'+esc(p.guidance)+'</div></details></div>').join('');
// self-check
if($('atx-sc')){const KEY='atx-sc-ch'+D.chapter; let st={}; try{st=JSON.parse(localStorage.getItem(KEY)||'{}')}catch(e){}
$('atx-sc').innerHTML='<table class="atx-sc"><thead><tr><th>ทำได้แล้ว</th><th>ผลลัพธ์การเรียนรู้</th><th>ระดับ</th><th>หลักฐาน</th><th>ทบทวนที่</th></tr></thead><tbody>'+
 D.selfcheck.map((s,i)=>'<tr><td><input type="checkbox" data-i="'+i+'"'+(st[i]?' checked':'')+' aria-label="ทำได้แล้ว"></td><td>'+esc(s.lo)+'</td><td>'+esc(s.level)+'</td><td>'+esc(s.evidence)+'</td><td>'+esc(s.goto)+'</td></tr>').join('')+'</tbody></table>';
const scUpd=()=>{const n=Object.values(st).filter(Boolean).length;$('atx-scp').textContent='ทำได้แล้ว '+n+' จาก '+D.selfcheck.length+' ข้อ (ร้อยละ '+Math.round(100*n/D.selfcheck.length)+')';};
$('atx-sc').addEventListener('change',e=>{st[e.target.dataset.i]=e.target.checked;try{localStorage.setItem(KEY,JSON.stringify(st))}catch(err){} scUpd();}); scUpd();}
// glossary
const gl=()=>{const k=$('atx-gq').value.trim().toLowerCase();$('atx-gl').innerHTML=D.glossary.filter(g=>!k||(g.th+' '+g.en+' '+g.def).toLowerCase().includes(k)).map(g=>'<dt>'+esc(g.th)+' <small>('+esc(g.en)+')</small></dt><dd>'+esc(g.def)+(g.where?' <small>· หัวข้อ '+esc(g.where)+'</small>':'')+'</dd>').join('')||'<dd>ไม่พบคำที่ค้น</dd>';};
if($('atx-gq')){$('atx-gq').addEventListener('input',gl); gl();}
// cases
if($('atx-case')) $('atx-case').innerHTML=D.cases_extra.map(c=>'<div class="atx-q"><span class="lo">กรณี '+esc(c.no)+' · '+esc(c.lo)+'</span><div class="stem"><b>'+esc(c.title)+'</b></div><p>'+esc(c.text)+'</p><details class="atx-ans"><summary>เปิดแนวตอบ</summary><div>'+esc(c.guidance)+'</div></details></div>').join('');
})();
</script>"""


def render(d):
    tabs = [("atx-p1", "แบบทดสอบ")]
    if d.get("problems"): tabs.append(("atx-p2", "โจทย์และแนวตอบ"))
    if d.get("selfcheck"): tabs.append(("atx-p3", "ประเมินตนเอง"))
    if d.get("glossary"): tabs.append(("atx-p4", "อภิธานศัพท์"))
    if d.get("cases_extra"):
        tabs.append(("atx-p5", "กรณีศึกษาเพิ่มเติม"))
    btn = "".join(f'<button type="button" data-p="{p}" aria-selected="{"true" if i == 0 else "false"}">{t}</button>'
                  for i, (p, t) in enumerate(tabs))
    panes = (
        '<div class="atx-pane" id="atx-p1"><p>เลือกคำตอบแล้วแอปแสดงเฉลยและเหตุผลทันที ข้อสอบชุดนี้ตรงกับแบบฝึกหัดปรนัยในเล่ม ควรทำในเล่มให้ครบก่อน</p>'
        '<div id="atx-quiz"></div><p class="atx-score" id="atx-score" aria-live="polite"></p><button type="button" class="ghost" id="atx-reset">เริ่มทำใหม่</button></div>'
        + ('<div class="atx-pane" id="atx-p2" hidden><p>โจทย์คำนวณ อัตนัย และบันทึกภาษีจากเล่ม กดเปิดแนวตอบหลังทำเสร็จ</p><div id="atx-prob"></div></div>' if d.get("problems") else "")
        + ('<div class="atx-pane" id="atx-p3" hidden><p>ติ๊กผลลัพธ์การเรียนรู้ที่ทำได้แล้ว ค่าที่ติ๊กเก็บในเบราว์เซอร์เครื่องนี้เท่านั้น</p><div id="atx-sc"></div><p class="atx-score" id="atx-scp"></p></div>' if d.get("selfcheck") else "")
        + ('<div class="atx-pane atx-gl" id="atx-p4" hidden><input id="atx-gq" type="search" placeholder="ค้นศัพท์ไทยหรืออังกฤษ" aria-label="ค้นศัพท์"><dl id="atx-gl"></dl></div>' if d.get("glossary") else "")
        + ('<div class="atx-pane" id="atx-p5" hidden><div id="atx-case"></div></div>' if d.get("cases_extra") else "")
    )
    data = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    return (CSS + f'\n<section class="lab" id="atx-data-sec"><span class="lab-tag">ทบทวนท้ายบท</span>'
            f'<h2>แบบทดสอบ โจทย์ ประเมินตนเอง และอภิธานศัพท์ของบทที่ {d["chapter"]}</h2>'
            f'<div class="atx-tabs" role="tablist">{btn}</div>{panes}</section>\n'
            f'<script type="application/json" id="atx-data">{data}</script>\n{JS}')
