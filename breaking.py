"""언론사 RSS에서 [속보]·[긴급] 제목만 골라 JSON으로 저장. 사용: python3 breaking.py 저장할파일
.github/workflows/breaking.yml 이 자동으로 실행하고 결과를 live 브랜치에 올린다. 본문은 가져오지 않는다. 바뀐 것이 없으면 파일을 그대로 둔다."""
import sys,re,json,html,urllib.request,datetime as dt,concurrent.futures as cf
import xml.etree.ElementTree as X
from email.utils import parsedate_to_datetime
from pathlib import Path
KST=dt.timezone(dt.timedelta(hours=9)); HOURS=24; MAX=5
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
def pick(items,now):
    items=[x for x in items if not SKIP.search(x['t']) and not routine(x['t']) and dt.timedelta(minutes=-10)<=now-dt.datetime.fromisoformat(x['d'])<=dt.timedelta(hours=HOURS)]
    keep=[]
    for x in sorted(items,key=lambda x:x['d']):  # 같은 사건은 가장 먼저 보도한 것만
        g=grams(x['t'])
        if g and all(len(g&k)/min(len(g),len(k))<.5 for _,k in keep): keep.append((x,g))
    keep=sorted((x for x,_ in keep),key=lambda x:x['d'],reverse=True)[:MAX]  # 주제와 상관없이 최신순
    return [dict(x,pop=bool(POP.search(x['t']))) for x in keep]
if __name__=='__main__':
    with cf.ThreadPoolExecutor(6) as p: res=list(p.map(read,FEEDS.items()))
    if all(r is None for r in res): sys.exit('모든 RSS를 읽지 못함')
    f=Path(sys.argv[1]); old=f.read_text() if f.exists() else ''
    # 언론사 RSS에는 최근 기사만 남으므로, 앞서 모은 속보를 이어받아야 목록이 줄지 않는다. 같은 주소는 새로 읽은 제목을 쓴다
    try: prev=json.loads(old or '[]')
    except ValueError: prev=[]
    items={x['u']:x for x in prev+sum((r or [] for r in res),[])}
    out=json.dumps(pick(list(items.values()),dt.datetime.now(KST)),ensure_ascii=False,indent=1)
    if out!=old: f.write_text(out)
    print('바뀜' if out!=old else '그대로',len(json.loads(out)),'건')
