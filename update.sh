#!/usr/bin/env bash
# 문서 수정 후 사이트 갱신 + 게시 (최초 publish.sh 실행 이후 사용)
set -euo pipefail
echo "▶ 사이트 빌드..."
python3 build_site.py
git add -A
git commit -m "${1:-update mentoring archive}" || { echo "변경 없음"; exit 0; }
git push
echo "✅ 갱신 완료 (1~2분 뒤 사이트 반영)"
