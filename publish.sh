#!/usr/bin/env bash
# 최초 1회 실행 (gh 로그인된 본인 Mac에서). 이후 갱신은 ./update.sh 사용.
# 사용:  ./publish.sh [repo이름]   (기본: mba-mentoring-archive)
set -euo pipefail

REPO="${1:-mba-mentoring-archive}"

# 0) gh 로그인 확인
if ! gh auth status >/dev/null 2>&1; then
  echo "❌ gh 로그인이 필요합니다:  gh auth login"; exit 1
fi

# 1) 최신 사이트 빌드
echo "▶ 사이트 빌드..."
python3 build_site.py

# 2) git 깨끗하게 재초기화 (샌드박스가 남긴 .git 락 파일 제거 위해)
echo "▶ git 새로 초기화..."
rm -rf .git
git init -q
git branch -M main
git add -A
git commit -q -m "Publish mentoring archive site"

# 3) public repo 생성 + push
echo "▶ public repo 생성: $REPO"
gh repo create "$REPO" --public --source=. --remote=origin --push

# 4) GitHub Pages 활성화 (main /docs)
OWNER=$(gh api user --jq .login)
echo "▶ GitHub Pages 활성화 ($OWNER/$REPO, main /docs)..."
gh api --method POST -H "Accept: application/vnd.github+json" \
  "repos/$OWNER/$REPO/pages" \
  -f "source[branch]=main" -f "source[path]=/docs" >/dev/null 2>&1 \
  || gh api --method PUT -H "Accept: application/vnd.github+json" \
       "repos/$OWNER/$REPO/pages" \
       -f "source[branch]=main" -f "source[path]=/docs" >/dev/null 2>&1 \
  || echo "  (Pages가 이미 켜져 있거나, Settings>Pages에서 main /docs 확인)"

echo ""
echo "✅ 완료! 1~2분 뒤 접속:"
echo "   https://$OWNER.github.io/$REPO/"
