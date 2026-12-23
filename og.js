// 링크를 보냈을 때 나오는 미리보기 그림(1200x630). build.py 가 그날 그림이 없을 때만 부른다. 사용: node og.js 저장할파일 '{"name","date","lead","foot"}'
const {chromium}=require('playwright');
(async()=>{const [,,out,arg]=process.argv,x=JSON.parse(arg),e=s=>String(s).replace(/[&<>"]/g,c=>'&#'+c.charCodeAt()+';');
const b=await chromium.launch();try{const p=await b.newPage({viewport:{width:1200,height:630}});
const t=encodeURIComponent([...new Set(Object.values(x).join(''))].join(''));
const M=require('fs').readFileSync(__dirname+'/mascot.svg','utf8');
await p.setContent(`<!DOCTYPE html><html lang="ko"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jua&text=${t}"><style>
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;background:#ffd53d;color:#17140a;font-family:Jua;word-break:keep-all;overflow:hidden;position:relative}
h1{font:400 104px/1 Jua;position:absolute;left:56px;top:48px}
.m{position:absolute;right:44px;bottom:62px;width:390px}.m svg{display:block;width:100%}
main{position:absolute;left:56px;top:182px;width:690px;height:304px;background:#fff;border:7px solid #17140a;border-radius:44px;padding:20px 40px;display:flex;flex-direction:column;justify-content:center;gap:12px}
main::after{content:"";position:absolute;right:-38px;top:150px;width:58px;height:58px;background:#fff;border:solid #17140a;border-width:7px 7px 0 0;transform:rotate(45deg) skew(12deg,12deg)}
b{font:400 32px/1.2 Jua;color:#d8452b}h2{font:400 56px/1.26 Jua;text-wrap:balance}footer{position:absolute;left:62px;bottom:62px;font:400 34px/1 Jua}</style>
<h1>${e(x.name)}</h1><main>${x.date?`<b>${e(x.date)}</b>`:''}<h2>${e(x.lead)}</h2></main><div class="m">${M}</div><footer>${e(x.foot)}</footer></html>`,{waitUntil:'networkidle',timeout:20000});
const ok=await p.evaluate(async()=>{await document.fonts.ready;const m=document.querySelector('main'),h=document.querySelector('h2');let s=56;while(m.scrollHeight>m.clientHeight&&s>34)h.style.fontSize=(s-=2)+'px';return ['Jua'].every(f=>[...document.fonts].some(x=>x.family.replace(/"/g,'')==f&&x.status=='loaded'))&&m.scrollHeight<=m.clientHeight});
if(!ok)throw Error('글꼴을 받지 못했거나 제목이 넘침');await p.screenshot({path:out})}finally{await b.close()}})().catch(e=>{console.error(String(e).slice(0,200));process.exit(1)})
