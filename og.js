// 링크를 보냈을 때 나오는 미리보기 그림(1200x630). build.py 가 그날 그림이 없을 때만 부른다. 사용: node og.js 저장할파일 '{"name","date","lead","foot"}'
const {chromium}=require('playwright');
(async()=>{const [,,out,arg]=process.argv,x=JSON.parse(arg),e=s=>String(s).replace(/[&<>"]/g,c=>'&#'+c.charCodeAt()+';');
const b=await chromium.launch();try{const p=await b.newPage({viewport:{width:1200,height:630}});
const t=encodeURIComponent([...new Set(Object.values(x).join(''))].join(''));
await p.setContent(`<!DOCTYPE html><html lang="ko"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=Noto+Serif+KR:wght@900&family=Noto+Sans+KR:wght@700&text=${t}"><style>
*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;background:#ffd53d;color:#17140a;display:flex;flex-direction:column;word-break:keep-all;overflow:hidden}
h1{font:400 92px/1 "Black Han Sans";padding:44px 60px 30px}main{flex:1;min-height:0;background:#fff;margin:0 60px;padding:30px 44px;display:flex;flex-direction:column;justify-content:center;gap:14px}
b{font:700 30px/1.2 "Noto Sans KR";color:#c3180f}h2{font:900 62px/1.28 "Noto Serif KR";text-wrap:balance}footer{background:#17140a;color:#ffd53d;font:700 32px/1 "Noto Sans KR";padding:28px 60px;margin-top:30px}</style>
<h1>${e(x.name)}</h1><main>${x.date?`<b>${e(x.date)}</b>`:''}<h2>${e(x.lead)}</h2></main><footer>${e(x.foot)}</footer></html>`,{waitUntil:'networkidle',timeout:20000});
const ok=await p.evaluate(async()=>{await document.fonts.ready;const m=document.querySelector('main'),h=document.querySelector('h2');let s=62;while(m.scrollHeight>m.clientHeight&&s>34)h.style.fontSize=(s-=2)+'px';return ['Black Han Sans','Noto Serif KR','Noto Sans KR'].every(f=>[...document.fonts].some(x=>x.family.replace(/"/g,'')==f&&x.status=='loaded'))&&m.scrollHeight<=m.clientHeight});
if(!ok)throw Error('글꼴을 받지 못했거나 제목이 넘침');await p.screenshot({path:out})}finally{await b.close()}})().catch(e=>{console.error(String(e).slice(0,200));process.exit(1)})
