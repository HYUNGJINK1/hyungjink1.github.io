"""언론사 RSS에서 [속보]·[긴급] 제목만 골라 JSON으로 저장. 사용: python3 breaking.py 저장할파일
.github/workflows/breaking.yml 이 자동으로 실행하고 결과를 live 브랜치에 올린다. 본문은 가져오지 않는다. 바뀐 것이 없으면 파일을 그대로 둔다."""
import sys,re,json,html,urllib.request,datetime as dt,concurrent.futures as cf
import xml.etree.ElementTree as X
from email.utils import parsedate_to_datetime
from pathlib import Path
KST=dt.timezone(dt.timedelta(hours=9)); HOURS=24; MAX=20   # 화면에는 5건만 나오고, 나머지는 겹치는 소식이 묶여 자리가 비면 채우는 예비
FEEDS={'연합뉴스':'https://www.yna.co.kr/rss/news.xml','뉴시스':'https://www.newsis.com/RSS/sokbo.xml','SBS':'https://news.sbs.co.kr/news/newsflashRssFeed.do?plink=RSSREADER','한국경제':'https://www.hankyung.com/feed/all-news','경향신문':'https://www.khan.co.kr/rss/rssdata/total_news.xml','조선일보':'https://www.chosun.com/arc/outboundfeeds/rss/?outputType=xml'}
FLAG=re.compile(r'^\s*[\[(<【]\s*(속보|긴급|긴급속보|1보)\s*[\])>】]\s*')
# 팝업까지 띄울 소식: 온라인 판매에 영향이 있거나 안전에 관한 것. 나머지 속보는 목록에만 나온다
POP=re.compile(r'쿠팡|네이버|카카오|이커머스|전자상거래|온라인|플랫폼|택배|물류|배송|유통|홈플러스|이마트|롯데|신세계|G마켓|11번가|무신사|올리브영|다이소|컬리|알리익스프레스|테무|쉬인|아마존|공정위|소비자|개인정보|해킹|관세|금리|물가|결제|통신 ?장애|먹통|지진|태풍|호우|대설|폭설|한파|정전|재난|경보|대피')
SKIP=re.compile(r'자살|극단적|성폭|성추행|성범죄|시신|살해|살인|\[부고\]|\[인사\]|수상$|연속 수상|시상식|올해의 선수')
# 환율·증시·유가의 일상 시세는 언론사가 속보로 달아도 뺀다. 거래 중단이나 폭락처럼 이례적인 일만 남긴다
MARKET=re.compile(r'(환율|코스피|코스닥|증시|다우|나스닥|S&P|비트코인|유가|WTI|금값|국고채).*\d|\d\s*(%|포인트|원|달러).*(마감|출발|개장|장중|거래 ?마쳐|거래 ?마쳤)|(마감|출발|개장|장중).*\d\s*(%|포인트)')
RARE=re.compile(r'서킷 ?브레이커|사이드카|거래 ?(중단|정지)|폭락|폭등|사상 ?(최고|최저|최대)|시장 ?개입')
def routine(t): return bool(MARKET.search(t)) and not RARE.search(t)
def when(s):
    try: d=parsedate_to_datetime(s)
    except Exception:
        try: d=dt.datetime.fromisoformat(s.replace('Z','+00:00'))
        except Exception: return None
    return (d if d.tzinfo else d.replace(tzinfo=KST)).astimezone(KST)
def read(a):
    press,u=a
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (compatible; rss-reader)'}),timeout=15).read()
        out=[]
        for i in X.fromstring(b.strip()).iter('item'):
            t=html.unescape(i.findtext('title') or '').strip(); d=when((i.findtext('pubDate') or i.findtext('{http://purl.org/dc/elements/1.1/}date') or '').strip()); l=(i.findtext('link') or '').strip()
            if FLAG.match(t) and d and l.startswith(('https://','http://')) and not SKIP.search(t): out.append({'t':FLAG.sub('',t),'p':press,'d':d.isoformat(timespec='minutes'),'u':l})
        return out
    except Exception as e: print(press,'실패',repr(e)[:80],file=sys.stderr); return None
def grams(t):
    t=re.sub(r'[^가-힣A-Za-z0-9]','',t); return {t[i:i+2] for i in range(len(t)-1)}
def words(t): return re.findall(r'[가-힣A-Za-z]{2,}|\d[\d.,]*',re.sub('[曺曹]','조희대 ',t))
def eq(a,b):   # '학생총회서'와 '학생총회'처럼 조사만 다른 말은 같은 낱말로 본다
    if a[0].isdigit() or b[0].isdigit(): return a==b
    n=min(len(a),len(b)); return a[:n]==b[:n]
FIRM=re.compile(r'쿠팡|네이버|카카오|G마켓|11번가|무신사|29CM|올리브영|컬리|SSG|신세계|이마트|롯데|홈플러스|CJ|GS|알리익스프레스|테무|쉬인|아마존|배민|에이블리|지그재그|KT|SKT|LG|삼성|현대',re.I)   # 회사가 다르면 문장이 비슷해도 다른 사건
def same(a,b):
    """제목만으로 같은 사건인지 짐작한다. 글자가 절반 넘게 겹치거나, 겹치는 낱말이 많거나, 첫 낱말(주체)과 다른 낱말이 함께 겹치면 같은 사건"""
    g,k=grams(a),grams(b); A,B=words(a),words(b)
    if not (g and k and A and B): return False
    fa,fb=({m.upper() for m in FIRM.findall(t)} for t in (a,b))
    if fa and fb and not fa&fb: return False
    if len(g&k)/min(len(g),len(k))>=.5: return True
    SA,SB=set(A),set(B); n=min(sum(any(eq(x,y) for y in SB) for x in SA),sum(any(eq(x,y) for y in SA) for x in SB))
    return n>=4 or n>=2 and (n/min(len(SA),len(SB))>=.5 or eq(A[0],B[0]))
def pick(items,now):
    items=[x for x in items if not SKIP.search(x['t']) and not routine(x['t']) and dt.timedelta(minutes=-10)<=now-dt.datetime.fromisoformat(x['d'])<=dt.timedelta(hours=HOURS)]
    G=[]; T=lambda g:[t for y in g for t in [y['t'],*y.get('m',[])]]   # m은 앞서 같은 사건으로 묶인 제목들
    for x in sorted(items,key=lambda x:x['d']):  # 같은 사건끼리 묶음
        hit=[g for g in G if any(same(a,b) for a in T([x]) for b in T(g))]
        G=[g for g in G if not any(g is h for h in hit)]+[sorted(sum(hit,[])+[x],key=lambda x:x['d'])]
    # 묶음마다 가장 새 제목만 남긴다(지진 규모 정정처럼 뒤에 바로잡힌 내용이 보이도록). g는 묶음의 첫 기사 주소로, 같은 사건의 팝업이 두 번 뜨지 않게 하는 데 쓴다
    keep=[dict(g[-1],g=g[0].get('g') or g[0]['u'],m=[t for t in dict.fromkeys(T(g)) if t!=g[-1]['t']][-12:],pop=bool(POP.search(g[-1]['t']))) for g in G]
    return sorted(keep,key=lambda x:x['d'],reverse=True)[:MAX]  # 주제와 상관없이 최신순
if __name__=='__main__':
    with cf.ThreadPoolExecutor(6) as p: res=list(p.map(read,FEEDS.items()))
    if all(r is None for r in res): sys.exit('모든 RSS를 읽지 못함')
    f=Path(sys.argv[1]); old=f.read_text() if f.exists() else ''
    # 언론사 RSS에는 최근 기사만 남으므로, 앞서 모은 속보를 이어받아야 목록이 줄지 않는다. 같은 주소는 새로 읽은 제목을 쓴다
    try: prev=json.loads(old or '[]')
    except ValueError: prev=[]
    items={}
    for x in prev+sum((r or [] for r in res),[]): items[x['u']]={**items.get(x['u'],{}),**x}   # 앞서 붙인 g, m은 지키고 제목만 새것으로
    out=json.dumps(pick(list(items.values()),dt.datetime.now(KST)),ensure_ascii=False,indent=1)
    if out!=old: f.write_text(out)
    print('바뀜' if out!=old else '그대로',len(json.loads(out)),'건')
