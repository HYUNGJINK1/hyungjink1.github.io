# 이커머스 신문 스크랩

매일 아침 온라인과 오프라인 유통 기사를 골라 요약하는 사이트입니다: https://hyungjink1.github.io

- `days/날짜.json`: 하루치 내용
- `python3 build.py`: `days/`를 읽어 저장소 최상위에 웹페이지를 만듭니다. HTML 파일은 직접 고치지 않습니다.
- `python3 check.py days/날짜.json`: 제목, 발행 시각, 요약에 쓴 숫자, 이용자 수를 원문과 자동으로 대조합니다. "지난해"를 연도로 바꾼 경우처럼 직접 계산한 값도 "확인 필요"로 나오므로 원문을 읽고 판단합니다
- `channels`(채널별 소식): `[{ch, t, title, press, date, url}]`. 온라인 구역의 카드 아래에 채널마다 한 줄로 나옵니다. 최대 8개, 새 소식이 확인된 채널만 넣습니다
- `google3c033f4f54247dca.html`: 구글 소유권 확인 파일이니 지우지 않습니다
- GitHub Pages 설정: `main` 브랜치, `/ (root)` 폴더
- `breaking.py`, `.github/workflows/breaking.yml`: 언론사 RSS에서 속보 제목을 5분 간격으로 모아(`breaking.sh`가 반복) `live` 브랜치의 `breaking.json`에 올립니다. `live` 브랜치를 지우면 속보가 나오지 않습니다
