#!/usr/bin/env python3
"""새 지침서(.md) 한 편을 guides/ 에 넣고 guides.json 목록을 갱신합니다.

사용 예)
  python3 scripts/add_guide.py ../content/insta/ai_auto_series/ai_auto_06_caption.md \
      --title "발주서 자동 정리, AI한테 맡겼습니다" \
      --desc "거래처 메일에서 품목·수량·납기를 표로 뽑는 5단계" \
      --short "발주서" \
      --workflow "수집,추출,표정리,검수,발송" \
      --id 06-purchase-order

  # 원문 캡션 문서에서 '# 첫 댓글' 블록만 뽑아 넣고 싶으면 --from-comment
  python3 scripts/add_guide.py ai_auto_06_caption.md --from-comment --title "…" --desc "…"

- 편 번호(--no)를 빼면 기존 최대 번호 + 1로 자동 부여합니다.
- 파일 안에 넣으면 안 되는 것(오픈채팅 홍보, 전화번호, 계좌번호, 주민번호,
  API 키 형태 문자열)을 검사하고, 걸리면 아무것도 쓰지 않고 멈춥니다.
- 성공하면 다음에 실행할 git 명령을 출력합니다. 푸시하면 사이트에 바로 반영됩니다.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDES = ROOT / "guides"
INDEX = ROOT / "guides.json"

# 공개 저장소에 절대 들어가면 안 되는 것들
BANNED = [
    (r"오픈\s*채팅", "오픈채팅 홍보 문구는 금지 상태입니다"),
    (r"open\.kakao\.com", "오픈채팅 링크는 금지 상태입니다"),
    (r"0\d{1,2}[-.\s]?\d{3,4}[-.\s]?\d{4}", "전화번호로 보이는 숫자"),
    (r"\b\d{6}[-.\s]?[1-4]\d{6}\b", "주민등록번호 형식"),
    (r"\b\d{2,3}[-.\s]?\d{3,4}[-.\s]?\d{4}\b(?=[^\n]{0,10}계좌)|계좌[^\n]{0,15}\d{2,4}(?:[-.\s]?\d{2,7}){1,3}", "계좌번호로 보이는 숫자"),
    (r"\b\d{4}[- ]\d{4}[- ]\d{4}[- ]\d{4}\b", "카드번호 형식(16자리)"),
    (r"(?i)\b(sk-|ghp_|github_pat_|xoxb-|AIza)[A-Za-z0-9_\-]{10,}", "API 키 형태 문자열"),
    (r"(?i)api[\s_-]?key\s*[:=]", "API 키 표기"),
]


def fail(msg: str) -> "NoReturn":
    print(f"✗ {msg}", file=sys.stderr)
    sys.exit(1)


def check_safe(text: str, name: str) -> None:
    hits = []
    for pattern, why in BANNED:
        m = re.search(pattern, text, re.MULTILINE)
        if m:
            hits.append(f"  - {why}: {m.group(0)!r}")
    if hits:
        fail(f"{name} 에 공개하면 안 되는 내용이 있습니다.\n" + "\n".join(hits))


def extract_first_comment(text: str) -> str:
    """캡션 문서에서 '# 첫 댓글' 블록만 뽑는다."""
    m = re.search(r"^#\s*첫 댓글.*?$(.*?)(?=^#\s|\Z)", text, re.MULTILINE | re.DOTALL)
    return m.group(1).strip() if m else text.strip()


def slugify(s: str) -> str:
    s = s.strip().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s or "guide"


def main() -> None:
    ap = argparse.ArgumentParser(description="새 지침서를 사이트 목록에 추가")
    ap.add_argument("source", help="추가할 .md 파일 경로(또는 --text 로 직접)")
    ap.add_argument("--text", action="store_true", help="source 자리에 본문 문자열을 그대로 준다")
    ap.add_argument("--from-comment", action="store_true", help="원문에서 '# 첫 댓글' 블록만 추출")
    ap.add_argument("--title", required=True, help="카드 제목(편명)")
    ap.add_argument("--desc", required=True, help="카드 한 줄 설명")
    ap.add_argument("--short", help="상단 칩에 쓸 짧은 이름(기본: 제목)")
    ap.add_argument("--workflow", default="", help="5단계 이름을 쉼표로: '수집,요약,톤,검수,발송'")
    ap.add_argument("--no", dest="no", help="편 번호(기본: 최대+1)")
    ap.add_argument("--id", dest="gid", help="파일 이름(확장자 제외, 기본: 번호-슬러그)")
    args = ap.parse_args()

    if args.text:
        raw = args.source
    else:
        src = Path(args.source)
        if not src.exists():
            fail(f"파일이 없습니다: {src}")
        raw = src.read_text(encoding="utf-8")
        if args.from_comment:
            raw = extract_first_comment(raw)

    raw = raw.strip() + "\n"
    if len(raw) < 80:
        fail("본문이 너무 짧습니다(80자 미만).")

    data = json.loads(INDEX.read_text(encoding="utf-8"))
    guides = data.get("guides", [])

    no = args.no or f"{max([int(g['no']) for g in guides], default=0) + 1:02d}"
    if any(g["no"] == no for g in guides):
        fail(f"{no}편이 이미 있습니다. --no 로 다른 번호를 주세요.")

    gid = args.gid or f"{no}-{slugify(args.title)[:24]}"
    if not args.gid and gid == f"{no}-guide":
        print("안내: --id 로 영문 파일 이름을 지정하면 URL이 깔끔해집니다(예: --id 06-purchase-order)")
    if any(g["id"] == gid for g in guides):
        fail(f"id가 이미 있습니다: {gid}")

    check_safe(raw, f"{gid}.md")

    GUIDE_DIR = GUIDES
    GUIDE_DIR.mkdir(parents=True, exist_ok=True)
    dest = GUIDE_DIR / f"{gid}.md"
    if dest.exists():
        shutil.copy2(dest, dest.with_suffix(".md.bak"))
    dest.write_text(raw, encoding="utf-8")

    entry = {
        "no": no,
        "id": gid,
        "short": args.short or args.title,
        "title": args.title,
        "desc": args.desc,
        "workflow": [w.strip() for w in args.workflow.split(",") if w.strip()],
        "file": f"guides/{gid}.md",
        "chars": len(raw),
        "lines": raw.count("\n") + (0 if raw.endswith("\n") else 1),
    }
    guides.append(entry)
    guides.sort(key=lambda g: g["no"])
    data["guides"] = guides
    data.setdefault("site", {})["updated"] = date.today().isoformat()
    INDEX.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"✓ {dest.relative_to(ROOT)} ({entry['chars']}자)")
    print(f"✓ guides.json — {len(guides)}편 (최대 {guides[-1]['no']}편)")
    print("\n다음 명령으로 반영하세요:")
    print(f"  cd {ROOT.name} && git add -A && git commit -m \"add guide {no}\" && git push")


if __name__ == "__main__":
    main()
