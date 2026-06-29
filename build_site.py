#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MBA 멘토링 문서 → 정적 HTML 사이트 빌드 스크립트
- MBA 폴더의 .md / .txt 를 docs/ 로 변환 (GitHub Pages: main 브랜치 /docs)
- 모바일 친화, 다크/라이트 자동, 각 페이지에 '빌드 일시(KST)' 표기
재실행: python3 build_site.py   (문서 수정 후 다시 돌리면 사이트 갱신)
"""
import os, re, html, datetime
from pathlib import Path
import markdown
try:
    from zoneinfo import ZoneInfo
    NOW = datetime.datetime.now(ZoneInfo("Asia/Seoul"))
except Exception:
    NOW = datetime.datetime.utcnow() + datetime.timedelta(hours=9)
BUILD_TS = NOW.strftime("%Y-%m-%d %H:%M") + " KST"

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
SITE_TITLE = "MBA · Jay Kim 멘토링 아카이브"

# 변환 대상 폴더(순서 = 사이트 표시 순서)
SECTIONS = [
    ("00_인덱스.md", "개요"),
    ("01_프로필", "01 · 프로필"),
    ("02_멘토_후보", "02 · 멘토 후보"),
    ("03_멘토링_기록", "03 · 멘토링 기록"),
    ("04_멘토링_준비", "04 · 멘토링 준비"),
]

# 공개 사이트에서 제외할 파일명(개인정보·원본 transcript 등).
# 여기에 넣은 파일은 docs/ 로 렌더되지 않음. raw 소스 차단은 .gitignore 가 담당.
EXCLUDE_NAMES = {
    "2026-06-26_1회차_원본_transcript.txt",
}

MD_EXTS = ["tables", "fenced_code", "toc", "sane_lists", "attr_list", "nl2br"]

CSS = """
:root{--bg:#0f1115;--card:#171a21;--fg:#e6e8ee;--muted:#9aa3b2;--line:#262b36;--accent:#7aa2ff;--accent2:#5ee0c0}
@media (prefers-color-scheme:light){:root{--bg:#f6f7fb;--card:#fff;--fg:#1b1f27;--muted:#5b6472;--line:#e6e9f0;--accent:#3357d4;--accent2:#0a9b82}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font-family:-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Pretendard","Noto Sans KR",Segoe UI,Roboto,sans-serif;line-height:1.7;font-size:17px;word-break:keep-all;overflow-wrap:anywhere}
.wrap{max-width:820px;margin:0 auto;padding:0 18px 80px}
header.top{position:sticky;top:0;z-index:10;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:saturate(140%) blur(8px);border-bottom:1px solid var(--line)}
header.top .inner{max-width:820px;margin:0 auto;padding:11px 18px;display:flex;gap:12px;align-items:center;justify-content:space-between}
header.top a.home{color:var(--fg);text-decoration:none;font-weight:700;font-size:15px}
header.top .ts{color:var(--muted);font-size:12px;white-space:nowrap}
h1{font-size:25px;line-height:1.35;margin:26px 0 6px}
h2{font-size:21px;margin:34px 0 10px;padding-top:8px;border-top:1px solid var(--line)}
h3{font-size:18px;margin:24px 0 8px}
a{color:var(--accent)}
code{background:var(--card);border:1px solid var(--line);border-radius:5px;padding:1px 5px;font-size:.9em}
pre{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px;overflow:auto;font-size:13px;line-height:1.5}
pre code{border:0;padding:0;background:none}
blockquote{margin:14px 0;padding:8px 14px;border-left:3px solid var(--accent);background:var(--card);border-radius:0 8px 8px 0;color:var(--muted)}
table{border-collapse:collapse;width:100%;display:block;overflow-x:auto;font-size:14px;margin:12px 0}
th,td{border:1px solid var(--line);padding:8px 10px;text-align:left;vertical-align:top}
th{background:var(--card)}
hr{border:0;border-top:1px solid var(--line);margin:28px 0}
.meta{color:var(--muted);font-size:13px;margin:6px 0 18px;padding:10px 12px;background:var(--card);border:1px solid var(--line);border-radius:10px}
ul,ol{padding-left:22px}
li{margin:3px 0}
/* index */
.hero{margin:26px 0 8px}
.hero p{color:var(--muted)}
.sec{margin:26px 0 8px;color:var(--accent2);font-weight:700;font-size:14px;letter-spacing:.04em;text-transform:uppercase}
.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin:10px 0;text-decoration:none;color:var(--fg)}
.card:hover{border-color:var(--accent)}
.card .t{font-weight:700;font-size:16px}
.card .d{color:var(--muted);font-size:12.5px;margin-top:4px}
.foot{color:var(--muted);font-size:12px;margin-top:40px;text-align:center}
"""

PAGE = """<!doctype html><html lang="ko"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="dark light">
<title>{title}</title><style>{css}</style></head>
<body><header class="top"><div class="inner">
<a class="home" href="{home}">← 목록</a><span class="ts">빌드 {ts}</span>
</div></header><main class="wrap">{body}</main></body></html>"""

INDEX_PAGE = """<!doctype html><html lang="ko"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="color-scheme" content="dark light">
<title>{title}</title><style>{css}</style></head>
<body><header class="top"><div class="inner">
<a class="home" href="#">{title}</a><span class="ts">빌드 {ts}</span>
</div></header><main class="wrap">{body}</main></body></html>"""


def first_heading(md_text, fallback):
    for line in md_text.splitlines():
        m = re.match(r"^#\s+(.*)", line.strip())
        if m:
            return m.group(1).strip()
    return fallback


def file_dt(p: Path):
    ts = p.stat().st_mtime
    try:
        from zoneinfo import ZoneInfo
        return datetime.datetime.fromtimestamp(ts, ZoneInfo("Asia/Seoul")).strftime("%Y-%m-%d %H:%M")
    except Exception:
        return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M")


def is_excluded(f: Path) -> bool:
    # 안전하게 '넓게' 제외: EXCLUDE_NAMES 정확 일치 + 파일명에 '원본'/'transcript'
    # (대소문자 무시) 가 들어가면 무조건 제외. 민감 원본 녹취가 어떤 변형이든
    # public 사이트에 새지 않도록 함(제외 누락 < 과다 제외).
    if f.name in EXCLUDE_NAMES:
        return True
    name = f.name.lower()
    return "원본" in name or "transcript" in name


def convert_md(src: Path, out: Path, home_rel: str):
    text = src.read_text(encoding="utf-8")
    title = first_heading(text, src.stem)
    md = markdown.Markdown(extensions=MD_EXTS)
    body_html = md.convert(text)
    meta = f'<div class="meta">📄 원본: <code>{html.escape(str(src.relative_to(ROOT)))}</code> · 수정 {file_dt(src)} · 빌드 {BUILD_TS}</div>'
    body = f"<h1>{html.escape(title)}</h1>{meta}{body_html}"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(PAGE.format(title=html.escape(title), css=CSS, home=home_rel, body=body, ts=BUILD_TS), encoding="utf-8")
    return title


def convert_txt(src: Path, out: Path, home_rel: str):
    text = src.read_text(encoding="utf-8", errors="replace")
    title = src.stem
    meta = f'<div class="meta">📄 원본(raw text): <code>{html.escape(str(src.relative_to(ROOT)))}</code> · 수정 {file_dt(src)} · 빌드 {BUILD_TS}</div>'
    body = f"<h1>{html.escape(title)}</h1>{meta}<pre>{html.escape(text)}</pre>"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(PAGE.format(title=html.escape(title), css=CSS, home=home_rel, body=body, ts=BUILD_TS), encoding="utf-8")
    return title


def main():
    if DOCS.exists():
        import shutil
        shutil.rmtree(DOCS)
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")

    cards = []
    for entry, label in SECTIONS:
        p = ROOT / entry
        items = []
        if p.is_file() and p.suffix == ".md":
            out = DOCS / (p.stem + ".html")
            t = convert_md(p, out, "index.html")
            items.append((t, out.name, file_dt(p), p))
        elif p.is_dir():
            files = sorted([f for f in p.iterdir()
                            if f.suffix in (".md", ".txt") and not is_excluded(f)])
            for f in files:
                rel = f.relative_to(ROOT)
                out = DOCS / rel.with_suffix(".html")
                if f.suffix == ".md":
                    t = convert_md(f, out, "../index.html")
                else:
                    t = convert_txt(f, out, "../index.html")
                href = str(rel.with_suffix(".html"))
                items.append((t, href, file_dt(f), f))
        if items:
            cards.append((label, items))

    # index 본문
    parts = [f'<div class="hero"><h1>{html.escape(SITE_TITLE)}</h1>'
             f'<p>Jay Kim 멘토링 준비·기록 아카이브 · 휴대폰에서 보기 좋게 정리됨</p></div>']
    for label, items in cards:
        parts.append(f'<div class="sec">{html.escape(label)}</div>')
        for title, href, dt, _ in items:
            parts.append(
                f'<a class="card" href="{html.escape(href)}"><div class="t">{html.escape(title)}</div>'
                f'<div class="d">수정 {dt}</div></a>')
    parts.append(f'<div class="foot">빌드 {BUILD_TS} · 문서 수정 후 <code>python3 build_site.py</code> 재실행</div>')
    (DOCS / "index.html").write_text(
        INDEX_PAGE.format(title=html.escape(SITE_TITLE), css=CSS, body="".join(parts), ts=BUILD_TS),
        encoding="utf-8")

    n = sum(len(i) for _, i in cards)
    print(f"빌드 완료: {n}개 문서 → {DOCS}  (빌드 {BUILD_TS})")


if __name__ == "__main__":
    main()
