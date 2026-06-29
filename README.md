# MBA · Jay Kim 멘토링 아카이브

Jay Kim 멘토링 준비·기록을 정리한 개인 아카이브. 원본은 Markdown, 결과물은 `docs/`의 정적 HTML(모바일 친화)로 GitHub Pages에 게시한다.

## 구조
- `00_인덱스.md` — 전체 지도
- `01_프로필/` · `02_멘토_후보/` · `03_멘토링_기록/` · `04_멘토링_준비/`
- `docs/` — 빌드된 HTML 사이트 (GitHub Pages 게시 대상: `main` 브랜치 `/docs`)
- `build_site.py` — MD → HTML 빌드 스크립트

## 로컬 미리보기
`docs/index.html` 을 브라우저로 열면 됨 (링크가 상대경로라 그대로 동작).

## 최초 게시 (한 번만, gh 인증된 Mac에서)
```bash
cd ~/Claude/Projects/MBA
./publish.sh              # 사이트 빌드 + public repo 생성 + push + Pages(/docs) 활성화
```

## 이후 갱신 (문서 수정할 때마다)
```bash
./update.sh "메모"        # 빌드 + 커밋 + push (1~2분 뒤 사이트 반영)
```
