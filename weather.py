"""서울 날씨(현재 기온과 7일 예보)를 Open-Meteo에서 받아 JSON으로 저장. 사용: python3 weather.py 저장할파일
breaking.sh 가 5분마다 부르지만, 받은 지 50분이 안 됐으면 그대로 둔다. 실패하면 앞서 받은 파일을 지키고 다음 차례에 다시 시도한다.
Open-Meteo는 비상업용 무료이고 출처 표시가 필요하다(CC BY 4.0). 광고를 붙이는 등 상업용으로 쓰면 기상청 등으로 바꿀 것."""
import sys,json,urllib.request,datetime as dt
from pathlib import Path
KST=dt.timezone(dt.timedelta(hours=9)); EVERY=50
URL='https://api.open-meteo.com/v1/forecast?latitude=37.57&longitude=126.98&current=temperature_2m,weather_code,is_day&daily=temperature_2m_min,temperature_2m_max,precipitation_probability_max,weather_code&timezone=Asia%2FSeoul&past_days=1&forecast_days=8'
def shape(j,now):
    """화면에 쓰는 값만 남긴다. d는 어제부터 [날짜, 최저, 최고, 비·눈 확률, 날씨 코드]이고 어제 값은 기온 차이를 셈하는 데만 쓴다"""
    c,d=j['current'],j['daily']
    days=[[a,round(lo),round(hi),p,w] for a,lo,hi,p,w in zip(d['time'],d['temperature_2m_min'],d['temperature_2m_max'],d['precipitation_probability_max'],d['weather_code'])]
    if len(days)<8 or not all(-45<x[1]<=x[2]<50 for x in days): raise ValueError('예보 값이 이상함')
    return {'t':now.isoformat(timespec='minutes'),'now':[round(c['temperature_2m']),c['weather_code'],c['is_day']],'d':days}
if __name__=='__main__':
    f=Path(sys.argv[1]); now=dt.datetime.now(KST)
    try: fresh=now-dt.datetime.fromisoformat(json.loads(f.read_text())['t'])<dt.timedelta(minutes=EVERY)
    except Exception: fresh=False
    if fresh: sys.exit()
    try:
        r=urllib.request.Request(URL,headers={'User-Agent':'Mozilla/5.0 (compatible; weather-reader)'})
        f.write_text(json.dumps(shape(json.load(urllib.request.urlopen(r,timeout=15)),now),separators=(',',':'))); print('날씨 받음')
    except Exception as e: print('날씨 실패, 앞서 받은 것을 그대로 둠',repr(e)[:100])
