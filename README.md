# 아힝 AI 자동화 지침서 모음

인스타·틱톡·쓰레드 AI 릴스에 나온 **복붙용 프롬프트·설계도(.md)** 를 한곳에 모은 정적 웹페이지입니다.
GitHub Pages로 배포되며, 방문자는 각 편의 프롬프트를 **복사**하거나 **.md 파일로 내려받을** 수 있습니다.

- 사이트: https://jung880623-beep.github.io/ai-guides/
- 돌아가기 링크: https://litt.ly/ski123a

## 구조

```
index.html              화면 전체(HTML+CSS+JS 한 파일, 모바일 390px 우선)
guides.json             편 목록(제목·설명·5단계·파일 경로) — 화면은 이 파일만 읽습니다
guides/*.md             편별 지침서 원문(복사·다운로드되는 실제 내용)
scripts/add_guide.py    새 편을 넣고 guides.json을 갱신하는 스크립트
```

## 새 편 추가하기

AI 릴스가 새 편을 올릴 때는 **`.md` 하나 추가 + `guides.json` 한 줄 갱신**이면 끝입니다.

```bash
# 1) 원문 캡션 문서에서 '# 첫 댓글' 블록을 그대로 뽑아 넣기
python3 scripts/add_guide.py ../content/insta/ai_auto_series/ai_auto_06_caption.md \
    --from-comment \
    --title "발주서 자동 정리, AI한테 맡겼습니다" \
    --desc "거래처 메일에서 품목·수량·납기를 표로 뽑는 5단계" \
    --short "발주서" \
    --workflow "수집,추출,표정리,검수,발송"

# 2) 반영(푸시하면 1분 안에 사이트에 나타납니다)
git add -A && git commit -m "add guide 06" && git push
```

- 번호(`--no`)를 빼면 기존 최대 번호 + 1로 붙습니다.
- 스크립트는 본문에 **오픈채팅 홍보 문구·전화번호·계좌/주민번호·API 키**가 있으면 아무것도 쓰지 않고 멈춥니다.
- 손으로 추가할 때는 `guides/`에 `.md`를 넣고 `guides.json`의 `guides` 배열에 아래 형식으로 한 칸 추가하면 됩니다.

```json
{
  "no": "06",
  "id": "06-purchase-order",
  "short": "발주서",
  "title": "발주서 자동 정리, AI한테 맡겼습니다",
  "desc": "거래처 메일에서 품목·수량·납기를 표로 뽑는 5단계",
  "workflow": ["수집", "추출", "표정리", "검수", "발송"],
  "file": "guides/06-purchase-order.md",
  "chars": 1234,
  "lines": 60
}
```

## 로컬에서 보기

`file://`로 열면 `guides.json`을 읽지 못하므로 간단한 서버로 확인합니다.

```bash
python3 -m http.server 8080
# http://localhost:8080
```

## 지켜야 할 것

이 저장소는 **공개**입니다. 다음은 절대 넣지 않습니다.

- 실명·전화번호·집/회사 주소·계좌번호·카드번호
- 계정 아이디·비밀번호·API 키·토큰
- 오픈채팅방 홍보 문구·링크(현재 금지 지시 상태)
- 실제 수익·매출 수치(예시가 필요하면 "예시"로 표기)
