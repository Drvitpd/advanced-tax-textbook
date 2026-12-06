import fs from 'fs';
const f=process.argv[2], code=process.argv[3];
const s=fs.readFileSync(f,'utf8');
const m=s.match(/const __ATX_P=\{s:"([^"]+)",i:"([^"]+)",d:"([^"]+)"\}/);
const u=x=>Uint8Array.from(Buffer.from(x,'base64'));
const b=await crypto.subtle.importKey('raw',new TextEncoder().encode(code.trim().toUpperCase()),'PBKDF2',false,['deriveKey']);
const k=await crypto.subtle.deriveKey({name:'PBKDF2',salt:u(m[1]),iterations:150000,hash:'SHA-256'},b,{name:'AES-GCM',length:256},false,['decrypt']);
const t=new TextDecoder().decode(await crypto.subtle.decrypt({name:'AES-GCM',iv:u(m[2])},k,u(m[3])));
fs.writeFileSync('/tmp/out.html',t); console.log('OK',t.length);
