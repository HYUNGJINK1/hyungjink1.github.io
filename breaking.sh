#!/bin/bash
# 속보를 모아 live 브랜치에 올리기를 반복. 사용: bash breaking.sh live폴더 [전체 초] [간격 초]
# 한 번 실패해도 멈추지 않고 다음 차례에 다시 시도한다. 마지막 차례까지 실패하면 실행 전체를 실패로 표시한다.
d=$1; total=${2:-3000}; gap=${3:-285}
while :; do
  ok=1
  python3 breaking.py "$d/breaking.json" || ok=0
  python3 weather.py "$d/weather.json"   # 날씨가 실패해도 속보는 그대로 올린다
  git -C "$d" add -A
  git -C "$d" diff --cached --quiet || git -C "$d" -c user.name=breaking-bot -c user.email=breaking-bot@users.noreply.github.com commit -qm "속보 갱신" || ok=0
  git -C "$d" push -q origin HEAD:live || ok=0
  echo "$(date -u +%T) 완료 ok=$ok"
  [ $((SECONDS + gap)) -ge "$total" ] && break
  sleep "$gap"
done
[ $ok = 1 ]
