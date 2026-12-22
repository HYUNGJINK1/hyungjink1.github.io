"""하루치 기사를 원문과 대조: 제목, 발행 시각, 요약에 쓴 모든 숫자가 원문에 있는지 본다.
사용: python3 check.py days/날짜.json   (확인 필요가 나오면 원문을 직접 읽고 고치거나 뺀다)"""
import sys,re,json,datetime as dt,html,urllib.request,concurrent.futures as cf
def get(u):
    try:
        b=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read()
        m=re.search(rb'charset=["\']?([\w-]+)',b[:4000]); e=(m.group(1).decode() if m else 'utf-8').lower()
        return html.unescape(html.unescape(b.decode('cp949' if e in('euc-kr','ks_c_5601-1987') else e,'replace')))
    except Exception as x: return x
flat=lambda s:re.sub(r'[^0-9A-Za-z가-힣一-龥]','',s)
def nums(s): return [x.replace(',','') for x in re.findall(r'\d[\d,]*(?:\.\d+)?',s)]
KST=dt.timezone(dt.timedelta(hours=9))
def times(raw):
    out=set()
    for m in re.finditer(r'(20\d\d)\D{1,3}(\d{1,2})\D{1,3}(\d{1,2})[^\d]{1,12}(\d{1,2}):(\d\d)(?::\d\d)?(?:\.\d+)?(Z|[+-]\d\d:?\d\d)?',raw):
        try: t=dt.datetime(*map(int,m.groups()[:5]))
        except ValueError: continue
        z=m.group(6)
        if z:
            o=0 if z=='Z' else (1 if z[0]=='+' else -1)*(int(z[1:3])*60+int(z[-2:]))
            t=t.replace(tzinfo=dt.timezone(dt.timedelta(minutes=o))).astimezone(KST)
        out.add((t.month,t.day,t.hour,t.minute))
    return out
def one(k):
    raw=get(k['url'])
    if isinstance(raw,Exception): return k,[f'원문을 열지 못함: {raw!r}'[:120]]
    txt=re.sub(r'<(script|style)\b.*?</\1>',' ',raw,flags=re.S); txt=re.sub(r'<[^>]+>',' ',txt)
    bad=[]
    if flat(k['title']) not in flat(raw): bad.append('제목이 원문과 다름')
    m=re.match(r'(\d+)월 (\d+)일 (\d+):(\d+)',k['date']); o=re.fullmatch(r'(\d+)월 (\d+)일',k['date'])
    if k.get('official') and o:   # 공식 공지는 시각 없이 날짜만 나옴
        if not re.search(r'20\d\d\D{1,3}0?%s\D{1,3}0?%s(?!\d)'%o.groups(),raw): bad.append('게시일을 원문에서 확인 못 함')
    elif not m or tuple(map(int,m.groups())) not in times(raw): bad.append('발행 시각을 원문에서 확인 못 함')
    have=set(nums(txt))|set(nums(raw))
    for w in dict.fromkeys(nums(' '.join([k.get('num') or '',k.get('numLabel') or '']+k['sum']))):
        if w not in have: bad.append('원문에 없는 숫자 '+w)
    return k,bad
if __name__=='__main__':
    d=json.load(open(sys.argv[1])); n=0
    with cf.ThreadPoolExecutor(8) as p:
        ch=[{**c,'numLabel':'','sum':[c['h'],c['num'],c['when']]+[r[1] for r in c['rows']]} for c in d.get('channels') or []]   # 채널별 소식도 기사와 똑같이 대조
        for k,bad in p.map(one,d['clips']+ch):
            n+=bool(bad); print('확인 필요' if bad else '일치',k['press'],'|',k['title'][:34],'|',', '.join(bad))
    for g in (d.get('users') or {}).get('groups',[]):   # 채널별 이용자 수: 값과 증감이 출처 기사에 있는지
        raw=get(g['url'])
        if isinstance(raw,Exception): bad=['원문을 열지 못함']
        else:
            t=re.sub(r'<[^>]+>',' ',raw); have=set(nums(t))
            bad=[r[0]+' '+x for r in g['rows'] for x in [str(int(r[1]))]+nums(r[3]) if x not in have and x.rstrip('0') not in have]
        n+=bool(bad); print('확인 필요' if bad else '일치','이용자 수 |',g['title'],'|',', '.join(bad))
    print(len(d['clips'])+len(ch),'건 중 확인 필요',n)
