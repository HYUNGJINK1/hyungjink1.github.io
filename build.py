"""days/*.json -> 저장소 최상위의 정적 웹사이트. 사용: python3 build.py"""
import json,re,datetime as dt
from html import escape as E
from pathlib import Path
R=Path(__file__).parent; D=R; BASE='https://hyungjink1.github.io'
VERIFY='<meta name="naver-site-verification" content="30c6d57f2276fd9c92f4b9eab8aa2814722bebd9">'  # 검색 등록 소유확인, 지우지 말 것
NAME='이커머스 신문 스크랩'; DESC='온라인과 오프라인 유통 기사를 매일 골라 핵심 숫자와 짧은 요약으로 정리합니다.'
css=(R/'base.css').read_text()+'''
header a{color:inherit;text-decoration:none}nav{flex-wrap:wrap}nav a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:2px solid var(--ink);font-weight:500}nav a:hover{background:var(--ink);color:var(--bg)}
.date{margin:0 0 8px;font-weight:700}.lead h1{font:900 clamp(26px,3.8vw,42px)/1.25 "Noto Serif KR",serif;margin:0 0 16px}.brand{font:400 clamp(32px,6vw,52px)/1.05 "Black Han Sans",sans-serif}
.list{background:var(--paper);padding:clamp(20px,3.5vw,44px);margin-bottom:32px}.list h1{margin:0 0 20px}.list a{color:inherit;font-weight:700}footer a{color:inherit}
#gate{border:0;padding:28px 24px;width:min(420px,calc(100vw - 32px));box-sizing:border-box;background:var(--paper);color:var(--ink)}#gate::backdrop{background:#0009;backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px)}#gate h2{font:400 28px/1.2 "Black Han Sans",sans-serif;margin:0 0 8px}#gate p{margin:0 0 18px}#gate label{display:block;font-weight:700;margin-bottom:6px}#gate input{width:100%;box-sizing:border-box;min-height:48px;padding:0 12px;font:inherit;font-size:16px;color:inherit;background:transparent;border:2px solid var(--ink);border-radius:0}#gate button{width:100%;min-height:48px;margin-top:12px;font:inherit;font-weight:700;border:0;background:var(--ink);color:var(--paper);cursor:pointer}#gate small{display:block;margin-top:14px;color:var(--soft)}#gate .ok{display:flex;gap:10px;align-items:center;min-height:44px;margin:10px 0 0;font-weight:500}#gate .ok input{width:22px;min-height:22px;height:22px;flex:none;accent-color:var(--red)}#gate .n{font-size:13px;color:var(--soft);margin:4px 0 0}html.locked{overflow:hidden}
#who:not(:empty){display:block;margin-top:12px}#who button{font:inherit;color:inherit;background:none;border:0;padding:10px 6px;text-decoration:underline;cursor:pointer}'''
days={p.stem:json.loads(p.read_text()) for p in sorted((R/'days').glob('*.json'),reverse=True)}
order=list(days)
def nice(d):
    x=dt.date.fromisoformat(d); return f'{x.year}년 {x.month}월 {x.day}일 ({"월화수목금토일"[x.weekday()]})'
def url(u): return E(u) if re.match(r'https?://',u) else '#'
def ul(a): return '<ul>'+''.join(f'<li>{E(x)}</li>' for x in a)+'</ul>'
def page(path,title,desc,body,up,nav,script=''):
    canon=f'<link rel="canonical" href="{BASE}/{path}"><meta property="og:url" content="{BASE}/{path}">' if BASE else ''
    feed=f'<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{up}feed.xml">' if BASE else ''
    h=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website">{VERIFY}{canon}{feed}
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23ffd53d'/%3E%3Cpath d='M7 8h18v17H7z' fill='%23fff'/%3E%3Cpath d='M10 13h12M10 17h12M10 21h7' stroke='%23c3180f' stroke-width='2'/%3E%3C/svg%3E">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Black+Han+Sans&family=Noto+Sans+KR:wght@400;500;700&family=Noto+Serif+KR:wght@700;900&display=swap"><link rel="stylesheet" href="{up}style.css"></head><body>
<header class="w"><a class="brand" href="{up}index.html">{NAME}</a><nav aria-label="주요 메뉴">{nav}</nav></header><main>{body}</main>
<footer class="w">기사 제목은 원문 그대로 옮겼고, 요약은 AI(Claude)가 새로 썼습니다. 인용하거나 판단에 쓰기 전에는 원문을 확인하세요. 기사의 저작권은 각 언론사에 있습니다.<span id="who"></span></footer>{script}</body></html>'''
    f=D/path; f=f/'index.html' if path=='' or path.endswith('/') else f; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(h)
def card(k):
    num=f'<p class="num"><b>{E(k["num"])}</b>{E(k["numLabel"])}</p>' if k.get('num') else ''
    why=f'<p class="why"><span>의미</span> {E(k["why"])}</p>' if k.get('why') else ''
    a=f'href="{url(k["url"])}" target="_blank" rel="noopener"'
    return f'<article data-c="{E(k["cat"])}"><div class="meta"><b>{E(k["press"])}</b><span>{E(k["cat"])} · {E(k["date"])}</span></div><h3><a {a}>{E(k["title"])}</a></h3>{num}{ul(k["sum"])}{why}<a {a}>원문 보기</a></article>'
def issue(d,j):
    c=j.get('chart'); ch=''
    if c:
        mx=max(float(r[1]) for r in c['rows']) or 1
        ch=f'<div><h3>{E(c["title"])}</h3>'+''.join(f'<div class="bar"><span>{E(r[0])}</span><i style="width:{max(1,float(r[1])/mx*100):.1f}%"></i><b>{E(r[2])}</b></div>' for r in c['rows'])+f'<small>{E(c["source"])}</small></div>'
    SIDE=('오프라인','스포츠','연예'); fun=[k for k in j['clips'] if k['cat'] in ('스포츠','연예')]; on=[k for k in j['clips'] if k['cat'] not in SIDE]; off=[k for k in j['clips'] if k['cat']=='오프라인']
    tabs=[('전체',len(on+off+fun)),('온라인',len(on))]+([('오프라인',len(off))] if off else [])+[(x,sum(k['cat']==x for k in on)) for x in dict.fromkeys(k['cat'] for k in on)]+([('스포츠·연예',len(fun))] if fun else [])
    sec=lambda cls,n,t,a:f'<section class="sec {cls}"><div class="w"><h2>{n}</h2><p class="d">{t}</p><div class="clips">{"".join(map(card,a))}</div></div></section>' if a else ''
    figs=''.join(f'<div><b>{E(f["v"])}</b><span>{E(f["l"])}</span>'+(f'<p><span>이렇게 활용</span> {E(f["u"])}</p>' if f.get('u') else '')+'</div>' for f in j.get('figures') or [])
    us=j.get('users'); users=''
    if us:
        def grp(g):
            m=max(float(r[1]) for r in g['rows'])
            return f'<div><h3>{E(g["title"])}</h3>'+''.join(f'<div class="bar"><span>{E(r[0])}</span><i style="width:{max(1,float(r[1])/m*100):.1f}%"></i><b>{E(r[2])}</b><em class="{"up" if r[3].startswith("+") else ""}">{E(r[3])}</em></div>' for r in g['rows'])+f'<small>{E(g["note"])} <a href="{url(g["url"])}" target="_blank" rel="noopener">{E(g["press"])}</a></small></div>'
        users=f'<section class="users"><div class="w"><h2>채널별 이용자 수</h2><p>{E(us["note"])}</p><div class="g">{"".join(map(grp,us["groups"]))}</div></div></section>'
    watch=''.join(f'<div class="row"><b>{E(x["when"])}</b><span>{E(x["what"])} <a href="{url(x["url"])}" target="_blank" rel="noopener">{E(x["press"])}</a></span></div>' for x in j.get('watch') or [])
    return f'''<div class="w"><section class="lead"><div><p class="date">{nice(d)}</p><h1>{E(j["lead"])}</h1>{ul(j["points"])}</div>{ch}</section></div>
<section class="figs"><div class="w"><h2>오늘의 판매 신호</h2><p>지금 무엇이 팔리고 어디로 고객이 움직이는지 보여 주는 숫자입니다. 수치는 기사에서 확인했고, 활용 제안은 AI 의견입니다.</p><div class="g">{figs}</div></div></section>{users}<div class="w"><div class="tabs">{"".join(f'<button data-c="{E(x)}" aria-pressed="{str(i==0).lower()}">{E(x)} {n}</button>' for i,(x,n) in enumerate(tabs))}</div></div>
{sec('','온라인','이커머스 시장, 기업, 물류, 규제, 해외 소식',on)}{sec('off','오프라인','온라인 시장에 영향을 주는 매장 유통 소식',off)}'''+(f'<section class="watch"><div class="w"><h2>지켜볼 일정과 사건</h2>{watch}</div></section>' if watch else '')+sec('fun','스포츠·연예','일하다 쉬어 가는 소식',fun)
JS='''<script>{const q=s=>[...document.querySelectorAll(s)];document.querySelector('.tabs').onclick=e=>{const b=e.target.closest('button');if(!b)return;const c=b.dataset.c;q('.tabs button').forEach(x=>x.setAttribute('aria-pressed',x==b));q('article').forEach(a=>{const k=a.dataset.c;a.style.display=c=='전체'||c==k||(c=='온라인'&&!['오프라인','스포츠','연예'].includes(k))||(c=='스포츠·연예'&&['스포츠','연예'].includes(k))?'':'none'});q('.sec').forEach(s=>s.style.display=[...s.querySelectorAll('article')].some(a=>!a.style.display)?'':'none')}}</script>'''
FORM=None  # 이름 목록을 모을 구글 설문지: ('https://docs.google.com/forms/d/e/.../formResponse','entry.숫자'). None 이면 이름을 전송하지 않음
KEEP='6개월'  # 동의 안내문에 적는 보관 기간
PREVIEW=10  # 이름을 묻기 전에 미리 보여 주는 시간(초)
JS+='''<dialog id="gate" aria-labelledby="gt"><form><h2 id="gt">이름을 적으면 계속 볼 수 있어요</h2><p>미리보기가 끝났습니다. 한 번만 적으면 이 기기에서는 다시 묻지 않습니다.</p><label for="gn">이름</label><input id="gn" maxlength="20" autocomplete="name" required>CONSENT<button>계속 보기</button><small>NOTE</small></form></dialog>
<script>{const g=document.getElementById('gate'),i=document.getElementById('gn'),w=document.getElementById('who'),h=document.documentElement;let mem='';
const get=(s,k)=>{try{return s().getItem(k)||''}catch{return ''}},set=(s,k,v)=>{try{v?s().setItem(k,v):s().removeItem(k)}catch{}},L=()=>localStorage,S=()=>sessionStorage,name=()=>mem||get(L,'reader');
const ask=()=>{if(name()||g.open)return;set(S,'previewed','1');h.classList.add('locked');g.showModal()};
const hello=()=>{w.textContent='';if(!name())return;const b=document.createElement('button');b.type='button';b.textContent='이름 지우기';b.onclick=()=>{mem='';set(L,'reader','');hello();ask()};w.append(name()+'님이 보고 있습니다.',b)};
g.oncancel=e=>e.preventDefault();g.onclose=()=>{if(!name())ask()};i.oninput=()=>i.setCustomValidity('');
g.querySelector('form').onsubmit=e=>{e.preventDefault();const v=i.value.trim();if(!v){i.setCustomValidity('이름을 적어 주세요.');i.reportValidity();return}mem=v;set(L,'reader',v);const k=document.getElementById('gc');if(k&&k.checked){set(L,'unsent',v);send()}h.classList.remove('locked');g.close();i.value='';hello()};
const F=FORMJSON,send=()=>{const v=get(L,'unsent');if(F&&v)fetch(F[0],{method:'POST',mode:'no-cors',body:new URLSearchParams({[F[1]]:v})}).then(()=>set(L,'unsent',''),()=>{})};send();
hello();if(!name())get(S,'previewed')?ask():setTimeout(ask,PREVIEW000)}</script>'''.replace('PREVIEW',str(PREVIEW)).replace('FORMJSON',json.dumps(FORM)).replace('CONSENT',f'<label class="ok"><input type="checkbox" id="gc"> 이름을 운영자에게 알리는 데 동의합니다 (선택)</label><p class="n">목적: 방문자 확인<br>항목: 이름, 제출 시각<br>보관: {KEEP} 뒤 삭제, 구글 설문지(해외 구글 서버)에 저장<br>동의하지 않아도 계속 볼 수 있고, 이때 이름은 이 기기에만 저장됩니다.</p>' if FORM else '').replace('NOTE','별명도 괜찮습니다.' if FORM else '이름은 이 기기에만 저장되고 운영자에게 전송되지 않습니다. 별명도 괜찮습니다.')
(D/'.nojekyll').write_text(''); (D/'style.css').write_text(css)
def nav(i,up):
    n=f'<a href="{up}{order[i+1]}/index.html">이전 호</a>' if i+1<len(order) else ''
    if i>0: n+=f'<a href="{up}{order[i-1]}/index.html">다음 호</a>'
    return n+f'<a href="{up}archive/index.html">지난 호 모음</a>'
for i,d in enumerate(order):
    j=days[d]; b=issue(d,j)
    if i==0: page('',NAME,DESC,b,'',nav(0,''),JS)
    page(f'{d}/',f'{j["lead"]} | {nice(d)}',' '.join(j['points'])[:150],b,'../',nav(i,'../'),JS)
page('archive/',f'지난 호 모음 | {NAME}',DESC,'<div class="w"><section class="list"><h1>지난 호 모음</h1>'+''.join(f'<div class="row"><b>{nice(d)}</b><a href="../{d}/index.html">{E(days[d]["lead"])}</a></div>' for d in order)+'</section></div>','../','<a href="../index.html">최신 호</a>')
if BASE:
    x='<?xml version="1.0" encoding="UTF-8"?>'
    (D/'sitemap.xml').write_text(x+'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}/{p}</loc></url>' for p in ['','archive/']+[d+'/' for d in order])+'</urlset>')
    (D/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
    (D/'feed.xml').write_text(x+f'<rss version="2.0"><channel><title>{NAME}</title><link>{BASE}/</link><description>{DESC}</description>'+''.join(f'<item><title>{E(days[d]["lead"])}</title><link>{BASE}/{d}/</link><guid>{BASE}/{d}/</guid><description>{E(" ".join(days[d]["points"]))}</description></item>' for d in order[:30])+'</channel></rss>')
print(len(order),'호 생성')
