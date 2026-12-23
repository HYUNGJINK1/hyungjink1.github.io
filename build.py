"""days/*.json -> 저장소 최상위의 정적 웹사이트. 사용: python3 build.py"""
import hashlib,json,re,subprocess,datetime as dt
from html import escape as E,unescape
from urllib.parse import quote
from pathlib import Path
R=Path(__file__).parent; D=R; BASE='https://hyungjink1.github.io'
VERIFY='<meta name="naver-site-verification" content="30c6d57f2276fd9c92f4b9eab8aa2814722bebd9">'  # 검색 등록 소유확인, 지우지 말 것
NAME='장바구니 일보'; DESC='이커머스 MD를 위한 아침 뉴스. 채널 행사와 판매 신호, 핵심 기사를 매일 담아 드려요.'; MASCOT=(R/'mascot.svg').read_text().strip()
css=(R/'base.css').read_text()+'''
header a{color:inherit;text-decoration:none}nav{flex-wrap:wrap}nav a{display:inline-flex;align-items:center;min-height:44px;padding:0 14px;border:2px solid var(--ink);font-weight:500}@media(max-width:480px){nav{gap:6px}nav a{padding:0 9px;font-size:15px}}nav a:hover{background:var(--ink);color:var(--bg)}
.date{margin:0 0 8px;font-weight:700}.lead h1{font:900 clamp(26px,3.8vw,42px)/1.25 "Noto Serif KR",serif;margin:0 0 16px}.brand{font:400 clamp(32px,6vw,52px)/1.05 "Black Han Sans",sans-serif}
.list{background:var(--paper);padding:clamp(20px,3.5vw,44px);margin-bottom:32px}.list h1{margin:0 0 20px}.list a{color:inherit;font-weight:700}footer a{color:inherit}
.today{background:var(--band);color:#fff;font-size:15px;min-height:40px;display:flex;align-items:center}.today .w{width:100%}.today b{color:#ffd53d;font-size:18px;margin:0 2px 0 6px}#flash{margin-bottom:20px}#flash[hidden],#pop[hidden]{display:none}#flash>div{background:var(--paper);border:3px solid var(--red);padding:16px 20px}#flash h2{font:400 24px/1.2 "Black Han Sans",sans-serif;color:var(--red);margin:0 0 4px}#flash ul{list-style:none;margin:0;padding:0}#flash li{display:flex;flex-wrap:wrap;gap:0 14px;align-items:baseline;justify-content:space-between;padding:9px 0;margin:0;border-bottom:1px solid var(--line)}#flash li a{color:inherit;font-weight:700;flex:1 1 260px}#flash small,#pop small{color:var(--soft)}#flash p{margin:10px 0 0;font-size:13px;color:var(--soft)}
#flash li,#pop a,#pop small{font-family:flashf,"Apple SD Gothic Neo","Malgun Gothic",sans-serif}#pop{position:fixed;z-index:9;right:16px;bottom:16px;width:min(400px,calc(100vw - 32px));box-sizing:border-box;background:var(--paper);color:var(--ink);border:3px solid var(--red);padding:14px 18px 18px;box-shadow:0 10px 36px #0006}#pop div{display:flex;justify-content:space-between;align-items:center}#pop b{font:400 22px/1 "Black Han Sans",sans-serif;color:var(--red)}#pop button{font:inherit;font-size:15px;color:inherit;background:none;border:0;min-height:44px;padding:0 4px 0 16px;text-decoration:underline;cursor:pointer}#pop a{display:block;color:inherit;font-weight:700;font-size:18px;line-height:1.45;margin:2px 0 6px}
#wxnow .nm{margin:0}.today .w{display:flex;flex-wrap:wrap;justify-content:space-between;gap:0 6px;align-items:center}#wxnow{display:inline-flex;align-items:center;gap:5px;border:0;padding:0;color:#fff;font-size:15px;font-weight:400;min-height:44px}#wxnow[hidden]{display:none}#wxnow::after{content:"";width:7px;height:7px;border:solid #fff;border-width:0 2px 2px 0;transform:translateY(-2px) rotate(45deg);margin-left:4px}#wxnow svg{width:22px;height:22px}#wxnow b{font-size:16px;margin:0}
.wi{flex:none;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}.wi .s{stroke:light-dark(#d97a00,#ffd53d)}.wi .c{stroke:var(--soft)}.wi .r{stroke:light-dark(#1c67b8,#7db7ff)}.today .wi .s{stroke:#ffd53d}.today .wi .c{stroke:#d5d5da}.today .wi .r{stroke:#7db7ff}
/* 안드로이드: 삼성 인터넷 등은 어두운 화면에서 노란 배경을 적갈색으로 바꾸고, 사이트가 이를 알아낼 방법이 없다. 색기 없는 배경을 쓰면 짙은 회색으로 바뀐다 */
:root.neu{--bg:light-dark(#f1f1f3,#121214);--ink:light-dark(#17171a,#f2f2f4);--soft:light-dark(#5a5a62,#b4b4bc);--line:light-dark(#d8d8dd,#44444b);--band:light-dark(#17171a,#000);--tape:light-dark(#c9c9d0,#5a5a64)}.neu .off{background:light-dark(#e4e4e8,#1b1b1f);--tape:light-dark(#c9c9d0,#5a5a64)}
.mc{width:1.25em;height:1.25em;vertical-align:-.28em;margin-right:.18em}
.wx{background:var(--paper);color:var(--ink);border:3px solid var(--ink);width:min(680px,calc(100vw - 24px));max-width:none;padding:18px clamp(12px,3vw,24px) 20px;margin:auto}.wx::backdrop{background:#0009}.wx>div{display:flex;justify-content:space-between;align-items:center;margin-bottom:12px}.wx h2{font:400 clamp(22px,2.6vw,28px)/1.1 "Black Han Sans",sans-serif;margin:0}.wx ol{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(7,minmax(0,1fr))}.wx li{display:flex;flex-direction:column;align-items:center;gap:2px;margin:0;padding:4px 0;border-left:1px solid var(--line);text-align:center;font-size:15px;line-height:1.4}.wx li:first-child{border-left:0}.wx svg{width:34px;height:34px;margin:4px 0}.wx li span,.wx li em{font-size:13px;font-style:normal;color:var(--soft)}.wx li strong{font-weight:700}.wx li i{font-style:normal;font-weight:700;font-size:13px;min-height:1.4em}.wx .dn{color:light-dark(#1c67b8,#7db7ff)}.wx .up{color:var(--red)}.wx p{margin:12px 0 0;font-size:13px;color:var(--soft)}.wx p a{color:inherit}@media(max-width:760px){.wx .nm,#wxnow .nm{display:none}#wxnow{gap:4px}.wx li{font-size:14px}}
.today span span{margin-left:18px}@media(max-width:360px){.today #views span{margin-left:10px}}.today em{font-style:normal;opacity:.8}
.clips,.off .clips,.fun .clips{columns:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,330px),1fr));gap:0 28px;align-items:stretch}.off .clips{grid-template-columns:repeat(auto-fit,minmax(min(100%,330px),1fr))}
.users{margin:0;border-top:1px solid var(--line)}.figs div.g{grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr))}
.users details{margin-top:20px;border-top:1px solid var(--line)}.users summary{min-height:44px;display:flex;align-items:center;font-weight:700;cursor:pointer;text-decoration:underline}.users details .g{padding-top:12px}
.chs{padding-block:28px 32px}.chs h2{font:400 clamp(28px,4vw,40px)/1.1 "Black Han Sans",sans-serif;margin:0 0 4px}.chs h2+p{margin:0 0 14px}.chbar{display:flex;flex-wrap:wrap;gap:8px}.chbar button{background:var(--paper)}.chbar button[aria-pressed=true]{background:var(--ink)}
.chs h3.t{font:400 24px/1.2 "Black Han Sans",sans-serif;margin:22px 0 10px}.chk+.chk h3.t{margin-top:34px}.chs h3.t small{font:400 14px "Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;margin-left:8px}.chg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;align-items:start}
.chc{background:var(--paper);border-top:5px solid var(--ink)}.chc.ev{border-color:var(--red)}.chc summary{list-style:none;cursor:pointer;padding:14px 18px;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:baseline}.chc summary::-webkit-details-marker{display:none}
.chc .n{font:400 22px/1.2 "Black Han Sans",sans-serif}.chc .w2{font-size:14px;font-weight:700;text-align:right}.chc .h{grid-column:1/-1;font-size:15px;color:var(--soft)}.chc .big{font:400 23px/1.25 "Black Han Sans",sans-serif}.chc.ev .big{color:var(--red)}.chc .m{font-size:14px;text-decoration:underline;text-align:right}.chc .m::after{content:"자세히"}.chc[open] .m::after{content:"접기"}
.chc dl{margin:0 18px;display:grid;grid-template-columns:2.6em minmax(0,1fr);gap:6px 10px;border-top:1px solid var(--line);padding-top:12px;font-size:15px}.chc dt{font-weight:700}.chc dd{margin:0}.chc>a{margin:4px 18px 6px;display:flex;flex-wrap:wrap;gap:0 10px;align-items:center;min-height:44px;color:var(--ink);font-weight:700}.chc>a small{color:var(--soft);font-weight:400}.chc[hidden],.chgr[hidden]{display:none}
.chc .n em{font:700 12px/1 "Noto Sans KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif;display:inline-block;margin-left:8px;padding:4px 6px;border:1px solid var(--ink);vertical-align:3px}
.chmore{display:block;width:100%;margin-top:14px;background:var(--paper);font-weight:700}.chbar+.chgr,.chgr{margin-top:14px}
@media(min-width:761px){.chk:not(.all) .chc:nth-child(n+10),.chmore.few{display:none}}
@media(max-width:760px){.chk:not(.all) .chc:nth-child(n+4){display:none}.chg{grid-template-columns:minmax(0,1fr)}.chbar{display:grid;grid-template-columns:1fr 1fr}.chg{gap:8px}.chc{border-top:0;border-left:5px solid var(--ink)}.chc summary{padding:11px 14px}.chc .n{font-size:20px}.chc .big{font-size:20px}.chc dl,.chc>a{margin-inline:14px}}
@media(max-width:760px){article{padding:24px 18px 10px;margin:12px 0 22px}article h3{font-size:19px}.num b{font-size:26px}}'''
# 조회수: 같은 기기는 하루 한 번만 today(한국 날짜별)와 total(누적)에 더하고, 그날 다시 열면 숫자만 읽음. 표시를 먼저 남기고 세므로 중간에 끊겨도 두 번 세지 않으며, 표시를 못 남기는 기기는 세지 않음. 무료 카운터(abacus)가 응답하지 않으면 안내를 보여 줌
COUNT='''<script>(async()=>{const t=document.getElementById('views');if(location.hostname!='hyungjink1.github.io')return;const d=new Date(Date.now()+324e5).toISOString().slice(0,10);const kept=()=>{try{if(localStorage.getItem('seen2')==d)return true}catch{}return document.cookie.includes('seen2='+d)};
let seen=kept();if(!seen){try{localStorage.setItem('seen2',d)}catch{}document.cookie='seen2='+d+';path=/;max-age=172800;SameSite=Lax;Secure';if(!kept())seen=true}
const n=async k=>{const r=await fetch('https://abacus.jasoncameron.dev/'+(seen?'get':'hit')+'/hyungjink1-scrap/'+k,{signal:AbortSignal.timeout(8000)});if(r.status==404)return 0;if(!r.ok)throw 0;return Number((await r.json()).value).toLocaleString('ko-KR')};
try{const [a,b]=await Promise.all([n('v2-day-'+d),n('v2-total')]);t.innerHTML=`today :<b>${a}</b><span>total :<b>${b}</b></span>`}catch{t.innerHTML='<em>조회수를 불러오지 못했습니다</em>'}})()</script>'''
days={p.stem:json.loads(p.read_text()) for p in sorted((R/'days').glob('*.json'),reverse=True)}
order=list(days)
def nice(d):
    x=dt.date.fromisoformat(d); return f'{x.year}년 {x.month}월 {x.day}일 ({"월화수목금토일"[x.weekday()]})'
def url(u): return E(u) if re.match(r'https?://',u) else '#'
def ul(a): return '<ul>'+''.join(f'<li>{E(x)}</li>' for x in a)+'</ul>'
# 속도: 글꼴 3개 모두 그 페이지에 나온 글자만 받음(전체를 받으면 1.2MB). 뒤늦게 들어오는 속보 제목은 FLASH 에서 따로 받음. 화면을 먼저 띄운 뒤 글꼴을 입힘
def fonts(h):
    def link(fam,tags):
        t=''.join(sorted(set(unescape(re.sub(r'<[^>]+>','',''.join(m[0] for m in re.finditer(tags,h,re.S))) if tags else h))-{'\n'}))
        return f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family={fam}&display=swap&text={quote(t,safe="")}" media="print" onload="this.media=\'all\'">'
    return '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'+link('Noto+Sans+KR:wght@400;500;700','')+link('Black+Han+Sans',r'<(h1|h2|b)[ >].*?</\1>|<h3 class="t">.*?</h3>|<a class="brand".*?</a>|<span class="(?:n|big)">.*?</span>')+link('Noto+Serif+KR:wght@900',r'<(h1|h3)[ >].*?</\1>')
# 새 판이 올라오면 저장된 예전 화면을 스스로 새로 받음. 휴대폰 브라우저가 최대 10분 동안 예전 화면을 보여 주기 때문. 읽는 중(아래로 내렸거나 팝업이 열림)에는 하지 않고, 같은 판으로는 한 번만 시도
VER=hashlib.sha1(b''.join(p.read_bytes() for p in [R/'build.py',R/'base.css',R/'mascot.svg',*sorted((R/'days').glob('*.json'))])).hexdigest()[:10]
UPD="""<script>{const V='VERSION',go=async()=>{if(document.hidden||scrollY>200||document.querySelector('dialog[open]'))return;try{const r=await fetch('UPversion.txt?t='+Date.now(),{cache:'no-store',signal:AbortSignal.timeout(8000)});if(!r.ok)return;const v=(await r.text()).trim();if(!/^[0-9a-f]{10}$/.test(v)||v==V||sessionStorage.getItem('ver')==v)return;sessionStorage.setItem('ver',v);if(sessionStorage.getItem('ver')!=v)return;await fetch(location.href,{cache:'reload'});location.reload()}catch{}};go();document.addEventListener('visibilitychange',go)}</script>""".replace('VERSION',VER)
# 링크 미리보기 그림: 호마다 og/날짜-번호.png 한 장. 제목이나 이름이 바뀌면 번호가 달라져 새로 만들고, 만들지 못하면 날짜 없는 og/default.png 를 씀
def og(name,x):
    f=D/'og'/name; f.parent.mkdir(exist_ok=True)
    if not f.exists():
        try: subprocess.run(['node',str(R/'og.js'),str(f),json.dumps(x,ensure_ascii=False)],check=True,timeout=45)
        except Exception as e: print('미리보기 그림을 만들지 못함',repr(e)[:80])
    return f'og/{name}' if f.exists() else 'og/default.png'
def ogday(d,j):
    x=dict(name=NAME,date=nice(d),lead=j['lead'],foot=f'오늘 담은 소식: 채널 행사·소식 {len(j.get("channels") or [])}개, 온라인 기사 {sum(k["cat"] not in ("오프라인","스포츠","연예") for k in j["clips"])}건')
    n=f'{d}-{hashlib.sha1((json.dumps(x)+MASCOT+(R/'og.js').read_text()).encode()).hexdigest()[:6]}.png'; r=og(n,x)
    if r!='og/default.png': [p.unlink() for p in (D/'og').glob(f'{d}-*.png') if p.name!=n]
    return r
def page(path,title,desc,body,up,nav,script='',img='og/default.png'):
    canon=f'<link rel="canonical" href="{BASE}/{path}"><meta property="og:url" content="{BASE}/{path}">' if BASE else ''
    feed=f'<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{up}feed.xml">' if BASE else ''
    h=f'''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark"><script>/Android/.test(navigator.userAgent)&&document.documentElement.classList.add("neu")</script>
<title>{E(title)}</title><meta name="description" content="{E(desc)}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="website"><meta property="og:site_name" content="{NAME}"><meta property="og:image" content="{BASE}/{img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">{VERIFY}{canon}{feed}
<link rel="icon" type="image/svg+xml" href="{up}mascot.svg">
{{FONTS}}<link rel="stylesheet" href="{up}style.css?v={VER}"></head><body><div class="today"><div class="w"><span id="views"><em>today : total :</em></span><button type="button" id="wxnow" aria-haspopup="dialog" hidden></button></div></div>
<header class="w"><a class="brand" href="{up}index.html">{MASCOT.replace("<svg ",'<svg class="mc" aria-hidden="true" ')}{NAME}</a><nav aria-label="주요 메뉴">{nav}</nav></header><section id="flash" class="w" aria-label="긴급 속보" hidden><div><h2>긴급 속보</h2><ul></ul><p>언론사 속보 제목을 자동으로 모은 목록입니다. 속보는 뒤에 내용이 바뀔 수 있으니 원문을 확인하세요.</p></div></section><main>{body}</main>
<footer class="w">기사 제목은 원문 그대로 옮겼고, 요약은 김형진님의 AI비서가 새로 썼습니다. 인용하거나 판단에 쓰기 전에는 원문을 확인하세요. 기사의 저작권은 각 언론사에 있습니다.</footer>{script}{COUNT}{FLASH}{WXBOX}{WX}{UPD.replace("UPversion",up+"version")}</body></html>'''
    h=h.replace('{FONTS}',fonts(h))
    f=D/path; f=f/'index.html' if path=='' or path.endswith('/') else f; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(h)
# 바닥글 문구는 운영자가 이름까지 직접 정한 것이므로 바꾸거나 지우지 말 것
def card(k):
    num=f'<p class="num"><b>{E(k["num"])}</b>{E(k["numLabel"])}</p>' if k.get('num') else ''
    why=f'<p class="why"><span>의미</span> {E(k["why"])}</p>' if k.get('why') else ''
    a=f'href="{url(k["url"])}" target="_blank" rel="noopener"'
    return f'<article data-c="{E(k["cat"])}"><div class="meta"><b>{E(k["press"])}</b><span>{E(k["cat"])} · {E(k["date"])}</span></div><h3><a {a}>{E(k["title"])}</a></h3>{num}{ul(k["sum"])}{why}<a {a}>원문 보기</a></article>'
CHORDER={'종합몰': ['쿠팡', '네이버', 'G마켓', '11번가', 'SSG닷컴', '신세계몰', '롯데온', '카카오 선물하기', '카카오'], '패션·뷰티': ['무신사', '29CM', 'W컨셉', '지그재그', '에이블리', '에이블리 4910', '퀸잇', '올리브영'], '장보기·리빙': ['컬리', '롯데마트 제타', '오늘의집'], '홈쇼핑': ['CJ온스타일', 'GS샵', '롯데홈쇼핑', '현대홈쇼핑', '홈앤쇼핑', '공영홈쇼핑']}   # 채널별 소식의 큰 묶음과 채널 이름. 여기에 없는 채널(당근, 알리 등)은 '해외·기타'로 묶임
def chan(x):   # 채널별 소식 카드: 행사는 기간·대상·혜택, 소식은 시점·내용·참고로 항목을 통일. 제목(h)은 직접 쓴 것
    return f'<details class="chc{" ev" if x["kind"]=="행사" else ""}" data-ch="{E(x["ch"])}" data-k="{E(x["kind"])}"><summary><span class="n">{E(x["ch"])}{"<em>공식</em>" if x.get("official") else ""}</span><span class="w2">{E(x["when"])}</span><span class="h">{E(x["h"])}</span><span class="big">{E(x["num"])}</span><span class="m"></span></summary><dl>'+''.join(f'<dt>{E(a)}</dt><dd>{E(b)}</dd>' for a,b in x['rows'])+f'</dl><a href="{url(x["url"])}" title="{E(x["title"])}" target="_blank" rel="noopener">{"공식 공지" if x.get("official") else "원문"} 보기 <small>{E(x["press"])} · {E(x["date"])}</small></a></details>'
def issue(d,j):
    c=j.get('chart'); ch=''
    if c:
        mx=max(float(r[1]) for r in c['rows']) or 1
        ch=f'<div><h3>{E(c["title"])}</h3>'+''.join(f'<div class="bar"><span>{E(r[0])}</span><i style="width:{max(1,float(r[1])/mx*100):.1f}%"></i><b>{E(r[2])}</b></div>' for r in c['rows'])+f'<small>{E(c["source"])}</small></div>'
    SIDE=('오프라인','스포츠','연예'); fun=[k for k in j['clips'] if k['cat'] in ('스포츠','연예')]; on=[k for k in j['clips'] if k['cat'] not in SIDE]; off=[k for k in j['clips'] if k['cat']=='오프라인']
    tabs=[('전체',len(on+off+fun)),('온라인',len(on))]+([('오프라인',len(off))] if off else [])+[(x,sum(k['cat']==x for k in on)) for x in dict.fromkeys(k['cat'] for k in on)]+([('스포츠·연예',len(fun))] if fun else [])
    C=j.get('channels') or []; G=[(k,[x for x in C if x['ch'] in v]) for k,v in CHORDER.items()]+[('해외·기타',[x for x in C if not any(x['ch'] in v for v in CHORDER.values())])]; G=[g for g in G if g[1]]
    more=lambda a:f'<button type="button" class="chmore{" few" if len(a)<10 else ""}" data-t="{len(a)}개 모두 보기">{len(a)}개 모두 보기</button>' if len(a)>3 else ''   # 처음에는 3줄만(PC 3칸씩, 모바일 1칸씩)
    kinds=lambda a:''.join(f'<div class="chk"><h3 class="t">{t}</h3><div class="chg">{"".join(map(chan,v))}</div>{more(v)}</div>' for t,v in (('공지·새 소식 <small>정책, 배송, 서비스 변경</small>',[x for x in a if x['kind']!='행사']),('진행 중인 행사 <small>빨리 끝나는 순</small>',[x for x in a if x['kind']=='행사'])) if v)
    chs='<section class="chs"><div class="w"><h2>채널별 소식</h2><p>카드를 누르면 자세히 볼 수 있습니다. &#x27;공식&#x27;은 채널이 직접 올린 글입니다.</p><div class="chbar" role="group" aria-label="채널 묶음 고르기">'+''.join(f'<button type="button" data-f="{k}" aria-pressed="{"false" if i else "true"}">{k} {len(a)}</button>' for i,(k,a) in enumerate(G))+'</div>'+''.join(f'<div class="chgr" data-c="{k}"{" hidden" if i else ""}>{kinds(a)}</div>' for i,(k,a) in enumerate(G))+'</div></section>' if C else ''
    sec=lambda cls,n,t,a,more='':f'<section class="sec {cls}"><div class="w"><h2>{n}</h2><p class="d">{t}</p><div class="clips">{"".join(map(card,a))}</div>{more}</div></section>' if a else ''
    figs=''.join(f'<div><b>{E(f["v"])}</b><span>{E(f["l"])}</span>'+(f'<p><span>이렇게 활용</span> {E(f["u"])}</p>' if f.get('u') else '')+'</div>' for f in j.get('figures') or [])
    us=j.get('users'); users=''
    if us:
        def grp(g):
            m=max(float(r[1]) for r in g['rows'])
            return f'<div><h3>{E(g["title"])}</h3>'+''.join(f'<div class="bar"><span>{E(r[0])}</span><i style="width:{max(1,float(r[1])/m*100):.1f}%"></i><b>{E(r[2])}</b><em class="{"up" if r[3].startswith("+") else ""}">{E(r[3])}</em></div>' for r in g['rows'])+f'<small>{E(g["note"])} <a href="{url(g["url"])}" target="_blank" rel="noopener">{E(g["press"])}</a></small></div>'
        users=f'<section class="users"><div class="w"><h2>채널별 이용자 수</h2><p>{E(us["note"])}</p><div class="g">{grp(us["groups"][0])}</div>'+(f'<details><summary>다른 채널 이용자 수 더 보기</summary><div class="g">{"".join(map(grp,us["groups"][1:]))}</div></details>' if us["groups"][1:] else '')+'</div></section>'
    watch=''.join(f'<div class="row"><b>{E(x["when"])}</b><span>{E(x["what"])} <a href="{url(x["url"])}" target="_blank" rel="noopener">{E(x["press"])}</a></span></div>' for x in j.get('watch') or [])
    return f'''<div class="w"><section class="lead"><div><p class="date">{nice(d)}</p><h1>{E(j["lead"])}</h1>{ul(j["points"])}</div>{ch}</section></div>
<section class="figs"><div class="w"><h2>오늘의 판매 신호</h2><p>지금 무엇이 팔리고 어디로 고객이 움직이는지 보여 주는 숫자입니다. 수치는 기사에서 확인했고, 활용 제안은 AI 의견입니다.</p><div class="g">{figs}</div></div></section>{chs}<div class="w"><div class="tabs">{"".join(f'<button data-c="{E(x)}" aria-pressed="{str(i==0).lower()}">{E(x)} {n}</button>' for i,(x,n) in enumerate(tabs))}</div></div>
{sec('','온라인','국내 이커머스와, 국내 판매에 이어지는 해외직구·해외 진출 소식',on)}{sec('off','오프라인','온라인 시장에 영향을 주는 매장 유통 소식',off)}'''+(f'<section class="watch"><div class="w"><h2>지켜볼 일정과 사건</h2>{watch}</div></section>' if watch else '')+users+sec('fun','스포츠·연예','일하다 쉬어 가는 소식',fun)
JS='''<script>document.addEventListener('click',e=>{const o=e.target.closest('.chmore');if(o){const g=o.closest('.chk'),on=g.classList.toggle('all');o.textContent=on?'접기':o.dataset.t;if(!on)g.scrollIntoView({block:'nearest'});return}const b=e.target.closest('.chbar button');if(!b)return;document.querySelectorAll('.chbar button').forEach(x=>x.setAttribute('aria-pressed',x==b));document.querySelectorAll('.chgr').forEach(g=>g.hidden=g.dataset.c!=b.dataset.f)});
{const q=s=>[...document.querySelectorAll(s)];document.querySelector('.tabs').onclick=e=>{const b=e.target.closest('button');if(!b)return;const c=b.dataset.c;q('.tabs button').forEach(x=>x.setAttribute('aria-pressed',x==b));q('article').forEach(a=>{const k=a.dataset.c;a.style.display=c=='전체'||c==k||(c=='온라인'&&!['오프라인','스포츠','연예'].includes(k))||(c=='스포츠·연예'&&['스포츠','연예'].includes(k))?'':'none'});q('.sec').forEach(s=>s.style.display=[...s.querySelectorAll('article')].some(a=>!a.style.display)?'':'none')}}
try{localStorage.removeItem('reader');localStorage.removeItem('unsent');sessionStorage.removeItem('previewed')}catch{}</script>'''  # 끝줄: 없앤 이름 팝업이 기기에 남긴 이름을 지움
# 긴급 속보: breaking.py 가 live 브랜치에 올린 목록을 1분마다 읽음. 팝업은 pop 이 true 이고 2시간 안에 나온 것만, 같은 소식은 한 번만
LIVE='https://raw.githubusercontent.com/HYUNGJINK1/hyungjink1.github.io/live/breaking.json'
FLASH='''<aside id="pop" role="alert" hidden><div><b>긴급 속보</b><button type="button" aria-label="속보 닫기">닫기</button></div><a target="_blank" rel="noopener"></a><small></small></aside>
<script>{const box=document.getElementById('flash'),pop=document.getElementById('pop'),H=36e5;let shown=[];try{shown=JSON.parse(localStorage.getItem('flash')||'[]')}catch{}
const ago=d=>{const m=Math.max(0,Math.round((Date.now()-new Date(d))/6e4));return m<1?'방금':m<60?m+'분 전':Math.floor(m/60)+'시간 전'};
const link=(a,x)=>{a.textContent=x.t;a.href=/^https?:/.test(x.u)?x.u:'#';return a};
let had='';const font=async s=>{const t=[...new Set(s+'0123456789 ·방금분시간전')].sort().join('');if(t==had)return;had=t;try{const c=await(await fetch('https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&text='+encodeURIComponent(t))).text(),f=await new FontFace('flashf','url('+c.match(/url\\((.*?)\\)/)[1]+')',{weight:'400 700'}).load();document.fonts.forEach(x=>x.family.includes('flashf')&&document.fonts.delete(x));document.fonts.add(f)}catch{had=''}};
const load=async()=>{if(document.hidden)return;let L;try{const r=await fetch('LIVEURL?t='+Math.floor(Date.now()/6e4),{signal:AbortSignal.timeout(8000)});if(!r.ok)return;L=(await r.json()).filter(x=>Date.now()-new Date(x.d)<24*H)}catch{return}L=L.slice(0,5);
box.hidden=!L.length;box.querySelector('ul').replaceChildren(...L.slice(0,5).map(x=>{const li=document.createElement('li'),a=document.createElement('a'),s=document.createElement('small');a.target='_blank';a.rel='noopener';s.textContent=x.p+' · '+ago(x.d);li.append(link(a,x),s);return li}));
font(L.map(x=>x.t+x.p).join(''));
const n=L.find(x=>x.pop&&Date.now()-new Date(x.d)<2*H&&!shown.includes(x.g||x.u));if(n&&pop.hidden){link(pop.querySelector('a'),n);pop.querySelector('small').textContent=n.p+' · '+ago(n.d);pop.hidden=false;shown=[n.g||n.u,...shown].slice(0,60);try{localStorage.setItem('flash',JSON.stringify(shown))}catch{}}};
pop.querySelector('button').onclick=()=>{pop.hidden=true;load()};pop.querySelector('a').onclick=()=>{pop.hidden=true};load();setInterval(load,6e4);document.addEventListener('visibilitychange',load)}</script>'''.replace('LIVEURL',LIVE)
# 날씨: weather.py 가 live 브랜치에 올린 파일을 읽음. 지금 기온은 받은 지 3시간, 예보는 24시간이 지나면 보여 주지 않음. 맨 위 날씨를 누르면 7일 예보가 팝업으로 열림
WXBOX='''<dialog class="wx" id="wx" aria-labelledby="wxt"><div><h2 id="wxt">서울 7일 날씨</h2><button type="button">닫기</button></div><ol></ol><p></p></dialog>'''
WX='''<script>{const show=j=>{
const age=(Date.now()-new Date(j.t))/36e5;if(!(age<24))return;
const S='<circle class="s" cx="12" cy="12" r="4.5"/><path class="s" d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M5 5l1.7 1.7M17.3 17.3 19 19M5 19l1.7-1.7M17.3 6.7 19 5"/>',N='<path class="s" d="M19.5 14.5A8 8 0 0 1 9.5 4.5a8 8 0 1 0 10 10z"/>',C=y=>'<path class="c" transform="translate(0 '+y+')" d="M7 18a4 4 0 0 1-.4-8A5.5 5.5 0 0 1 17 9.200a4.400 4.400 0 0 1 .3 8.800z"/>',P='<path class="s" d="M8 7.500a3.500 3.500 0 0 1 6.500-1.300M10.500 1v1.500M4.500 3.500l1 1M16.500 3.500l-1 1M3 8.500h1.500"/>';
const K=(c,day=1)=>c==0||c==1?['맑음',day?S:N]:c==2?['구름 조금',P+C(2)]:c==3?['흐림',C(-1)]:c<50?['안개',C(-4)+'<path class="c" d="M5 18h14M7 21.500h10"/>']:c>=95?['뇌우',C(-4)+'<path class="s" d="m12.500 15-2.500 4h4l-2.500 4"/>']:(c>=71&&c<78)||c==85||c==86?['눈',C(-4)+'<path class="r" d="M8 18v.01M12 18v.01M16 18v.01M10 21.500v.01M14 21.500v.01" stroke-width="2.600"/>']:[c>=80?'소나기':'비',C(-4)+'<path class="r" d="m8.500 17-1.500 4M12.500 17 11 21M16.500 17 15 21"/>'];
const I=k=>'<svg class="wi" viewBox="0 0 24 24" '+'role="img" aria-label="'+k[0]+'"'+'>'+k[1]+'</svg>';
const box=document.getElementById('wx'),btn=document.getElementById('wxnow'),today=new Date(Date.now()+324e5).toISOString().slice(0,10),a=j.d.findIndex(x=>x[0]==today);if(a<1)return;
if(age<3){const k=K(j.now[1],j.now[2]);btn.innerHTML=I(k)+'서울 <b>'+Number(j.now[0])+'°</b><span class="nm" aria-hidden="true">'+k[0]+'</span>'}else btn.textContent='서울 날씨';btn.title='7일 날씨 보기';btn.hidden=false;
btn.onclick=()=>box.showModal();box.querySelector('button').onclick=()=>box.close();box.onclick=e=>{if(e.target!=box)return;const r=box.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)box.close()};
box.querySelector('ol').innerHTML=j.d.slice(a,a+7).map((x,i)=>{const t=new Date(x[0]+'T00:00Z'),g=x[1]-j.d[a+i-1][1],k=K(x[4]);return '<li><strong>'+(i?'일월화수목금토'[t.getUTCDay()]:'오늘')+'</strong><span>'+t.getUTCDate()+'일</span>'+I(k)+'<em class="nm" aria-hidden="true">'+k[0]+'</em><strong>'+Number(x[2])+'°</strong><span>'+Number(x[1])+'°</span><em>'+(x[3]==null?'-':Number(x[3])+'%')+'</em><i class="'+(g<0?'dn':'up')+'">'+(Math.abs(g)>=5?(g<0?'▼':'▲')+Math.abs(g)+'°':'')+'</i></li>'}).join('');
const m=new Date(new Date(j.t).getTime()+324e5);box.querySelector('p').innerHTML='위에서부터 최고·최저 기온, 비나 눈이 올 확률입니다. ▼▲는 최저기온이 전날보다 5° 이상 내리거나 오르는 날입니다. 예보는 바뀔 수 있습니다. <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> '+(m.getUTCMonth()+1)+'월 '+m.getUTCDate()+'일 '+m.getUTCHours()+'시 기준'};
// 한 번 실패해도 사라지지 않게: 기기에 남긴 마지막 날씨를 먼저 보여 주고, 실패하면 3번까지 다시 받음. 화면으로 돌아오면 30분마다 새로 받음
let last=0,busy=false;const safe=j=>{try{show(j);return true}catch{return false}};try{const s=JSON.parse(localStorage.getItem('wx'));if(s)safe(s)}catch{}
const load=async()=>{if(busy||document.hidden||Date.now()-last<18e5)return;busy=true;for(const w of [0,2e3,6e3,2e4]){await new Promise(r=>setTimeout(r,w));try{const r=await fetch('WXURL?t='+Math.floor(Date.now()/6e5),{signal:AbortSignal.timeout(8000)});if(!r.ok)continue;const j=await r.json();if(!safe(j))continue;last=Date.now();try{localStorage.setItem('wx',JSON.stringify(j))}catch{}break}catch{}}busy=false};
load();document.addEventListener('visibilitychange',load);setInterval(load,6e4)}</script>'''.replace('WXURL',LIVE.replace('breaking.json','weather.json'))
(D/'.nojekyll').write_text(''); (D/'version.txt').write_text(VER+'\n'); (D/'style.css').write_text(css)
day=lambda d:nice(d).split('년 ')[1].split(' (')[0]   # 12월 22일
def nav(i,up):
    # 버튼에는 '이전 호' 대신 실제 날짜를 쓴다. 왼쪽이 지난 날짜, 오른쪽이 뒤 날짜
    n=f'<a href="{up}{order[i+1]}/index.html" aria-label="이전 날짜 {day(order[i+1])}">← {day(order[i+1])}</a>' if i+1<len(order) else ''
    if i>0: n+=f'<a href="{up}{order[i-1]}/index.html" aria-label="다음 날짜 {day(order[i-1])}">{day(order[i-1])} →</a>'
    return n+f'<a href="{up}archive/index.html">날짜별 보기</a>'
og('default.png',dict(name=NAME,date='',lead='이커머스 MD를 위한 아침 뉴스',foot='채널 행사, 판매 신호, 핵심 기사를 담았어요'))
for i,d in enumerate(order):
    j=days[d]; b=issue(d,j); im=ogday(d,j)
    if i==0: page('',f'{NAME} | 이커머스 아침 뉴스',DESC,b,'',nav(0,''),JS,im)
    page(f'{d}/',f'{j["lead"]} | {nice(d)}',' '.join(j['points'])[:150],b,'../',nav(i,'../'),JS,im)
page('archive/',f'날짜별 보기 | {NAME}',DESC,'<div class="w"><section class="list"><h1>날짜별 보기</h1>'+''.join(f'<div class="row"><b>{nice(d)}</b><a href="../{d}/index.html">{E(days[d]["lead"])}</a></div>' for d in order)+'</section></div>','../','<a href="../index.html">'+day(order[0])+' 최신</a>')
if BASE:
    x='<?xml version="1.0" encoding="UTF-8"?>'
    (D/'sitemap.xml').write_text(x+'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}/{p}</loc></url>' for p in ['','archive/']+[d+'/' for d in order])+'</urlset>')
    (D/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n')
    (D/'feed.xml').write_text(x+f'<rss version="2.0"><channel><title>{NAME}</title><link>{BASE}/</link><description>{DESC}</description>'+''.join(f'<item><title>{E(days[d]["lead"])}</title><link>{BASE}/{d}/</link><guid>{BASE}/{d}/</guid><description>{E(" ".join(days[d]["points"]))}</description></item>' for d in order[:30])+'</channel></rss>')
print(len(order),'호 생성')
