# 이커머스 신문 스크랩

매일 아침 온라인과 오프라인 유통 기사를 골라 요약하는 사이트입니다: https://hyungjink1.github.io

- `days/날짜.json`: 하루치 내용
- `python3 build.py`: `days/`를 읽어 저장소 최상위에 웹페이지를 만듭니다. HTML 파일은 직접 고치지 않습니다.
- `python3 check.py days/날짜.json`: 제목, 발행 시각, 요약에 쓴 숫자, 이용자 수를 원문과 자동으로 대조합니다. "지난해"를 연도로 바꾼 경우처럼 직접 계산한 값도 "확인 필요"로 나오므로 원문을 읽고 판단합니다
- `channels`(채널별 소식): `[{ch, kind, h, num, when, rows, title, press, date, url}]`. '오늘의 판매 신호' 아래에 큰 묶음 버튼(종합몰, 패션·뷰티, 장보기·리빙, 홈쇼핑, 해외·기타)과 접힌 카드로, 묶음 안에서 '공지·새 소식'(위)과 '진행 중인 행사'(아래)로 나뉘어 각각 처음에는 3줄만 나오고(중고나라·번개장터는 넣지 않음), 누르면 `rows`가 펼쳐집니다. `kind`는 "행사"(rows: 기간·대상·혜택, 빨리 끝나는 순, when은 끝나는 날, num은 가장 큰 혜택)나 "소식"(rows: 시점·내용·참고) 둘 중 하나입니다. 묶음과 채널 이름은 `build.py`의 `CHORDER`입니다. `h`는 직접 쓴 제목, `title`은 원문 제목(대조용)입니다. 채널이 직접 올린 공지·보도자료는 `official: true`를 넣고(카드에 '공식' 표시, date는 날짜만) `node official.js`로 최근 7일 목록을 봅니다
- `google3c033f4f54247dca.html`: 구글 소유권 확인 파일이니 지우지 않습니다
- GitHub Pages 설정: `main` 브랜치, `/ (root)` 폴더
- `breaking.py`, `.github/workflows/breaking.yml`: 언론사 RSS에서 속보 제목을 5분 간격으로 모아(`breaking.sh`가 반복) `live` 브랜치의 `breaking.json`에 올립니다. 같은 사건은 제목이 겹치는 정도로 묶어 가장 새 제목 하나만 남기고(`same`, `pick`), 화면에는 최신 5건이 나옵니다. 파일에는 빈자리를 채울 예비까지 최대 20건이 있습니다. `live` 브랜치를 지우면 속보가 나오지 않습니다
- `weather.py`: 서울 현재 기온과 7일 예보를 Open-Meteo(비상업용 무료, 출처 표시 필요)에서 약 1시간마다 받아 `live` 브랜치의 `weather.json`에 올립니다. `breaking.sh`가 속보와 함께 부릅니다. 맨 위 오른쪽에 지금 기온이 나오고, 누르면 7일 예보가 팝업으로 열립니다
