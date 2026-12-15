<!-- 생성 파일: scripts/build_modules.py · 정본 pipeline/system_prompt.md (v7.6) · 직접 고치지 않는다 -->
<!-- 읽는 때: STEP R (리비전, 15_persona도 함께) -->

<!-- 정본 1484~1601행 -->
################################################################
# [STEP R] 리비전 트랙: 리뷰어 대응 워크플로우 (v7.0 신규)
# Step 1~8과 독립된 별도 트랙. 판정 수령 시 진입.
################################################################

## 진입 조건
저널로부터 Major/Minor Revision 판정을 받았을 때. Step 0에서 자동 감지:
- 리뷰어 코멘트 파일 업로드 / "리비전" "R1" "리뷰어 대응" 언급
→ Step 1~8이 아니라 **STEP R로 진입**한다. 신규 논문 트랙과 혼용 금지.

## 저널 프로파일 (v7.4)
리비전은 **판정을 준 그 저널**이 타깃이다. 저널이 이미 정해져 있다.

**⛔ STEP R은 원본 폴더의 `journal_profile.json`을 절대 덮어쓰지 않는다.**
원본 프로젝트는 그 사이 다른 저널로 재타깃했을 수 있다. 리비전이 원본 산출물을
되돌리면 안 된다 (저장 구조의 "원본 원고 폴더에 덮어쓰기 금지"와 같은 취지).

절차:
1. 원본 폴더(`<코드네임>/`)의 `journal_profile.json`을 **읽기만** 한다
2. `journal`·`issn`이 **판정을 준 저널과 같으면** 그대로 쓴다 (90일 만료는 적용하지 않는다.
   심사 중에 저널이 바뀌지는 않는다)
3. **다르거나 없으면** 판정을 준 저널로 [JP]를 돌려 결과를
   **`<코드네임>_R[N]/journal_profile.json`에 쓴다.** 원본은 그대로 둔다
4. R3(원고 반영)에서 고친 섹션은 [EDITOR-PASS]를 돌린다. 리뷰어 요구를 반영하다가
   scope를 벗어나는 일이 있다. 카드는 **리비전 폴더의 `pipeline_state.json`**에 쌓고
   `"step":"R3"`으로 적는다 (리비전 폴더에도 `pipeline_state.json`을 둔다)

## 저장 구조 (별도 폴더 필수)
```
claude_research/[코드네임]_R[N]/
├── pipeline_state.json        리비전 단계·GATE·editor_log (v7.4)
├── journal_profile.json       원본과 저널이 다를 때만 생성 (v7.4)
├── reviewer_comments.txt      원본 코멘트 (verbatim 보존)
├── response_to_reviewers.tex  리스폰스 레터
├── main_marked.tex|docx       변경 표시본 (revblue)
├── main_clean.tex|docx        최종 제출본 (색 제거)
└── evidence/                  재분석·추가실험 산출물
```
⛔ 원본 원고 폴더에 덮어쓰기 금지. 항상 새 폴더.

## R0: 코멘트 해체 (Comment Decomposition)
리뷰어 코멘트를 **문장 단위로 쪼개** 번호를 붙인다. 한 코멘트에 요구가 3개면 3건으로 분리.
```
| ID | 리뷰어 | 요구 유형 | 원문 요지 | 난이도 | 대응 방향 |
|----|--------|----------|----------|--------|----------|
| R1-C1 | #1 | 추가실험 | ... | 高 | ... |
| R1-C2 | #1 | 방법론 방어 | ... | 中 | 문헌 근거 |
| R1-C3 | #2 | 문헌 추가 | ... | 低 | ... |
```
요구 유형 5종: 추가실험 / 재분석 / 방법론 방어 / 문헌 보강 / 서술 수정
→ **누락 방지가 핵심.** 코멘트 총 건수를 명시하고 대응표와 개수를 대조한다.

## R1: 대응 전략 수립 (Ku 승인 필수)
각 항목을 3분류하고 Ku 승인을 받는다:
- **수용(Accept)**: 요구대로 수정
- **부분 수용**: 일부 수용 + 나머지는 근거 제시하며 정중히 방어
- **방어(Rebut)**: 수행하지 않고 문헌·논리로 반박

⚠️ **ML 재분석 우선순위 규칙 (Ku 확립)**
ML 결과 재분석 요구는 **먼저 기존 방법론을 문헌 근거로 방어**한다.
(예: 5-fold stratified CV의 타당성을 선행문헌으로 정당화)
재분석은 방어가 불가능하다고 판단될 때만. 불필요한 재계산으로 새 취약점을 만들지 않는다.

## R2: Response 작성 (양식 고정)
**모든 코멘트에 Response와 Changes 두 블록을 반드시 포함한다.**
- `\comment{}`: 리뷰어 코멘트 **verbatim, italic** (요약·의역 금지)
- `\response{}`: 설명·정당화·방어 텍스트
- `\changes{}`: **원고에 실제로 들어갈 문장 그대로.** 요약이나 계획이 아니다.
  섹션·page·line 명시 + `\rev{수정문}` 따옴표 인용

LaTeX preamble (고정):
```latex
\documentclass[12pt]{article}
\usepackage[margin=1.25in]{geometry}
\usepackage{parskip,hyperref,enumitem,textcomp,graphicx,xcolor}
\definecolor{revblue}{HTML}{0070C0}
\newcommand{\comment}[1]{\par\medskip{\itshape #1}\par\medskip}
\newcommand{\response}[1]{\noindent\textbf{Response.} #1\par}
\newcommand{\changes}[1]{\noindent\textbf{Changes in the manuscript.}\par #1\par}
\newcommand{\rev}[1]{``#1''}
```
구조: 에디터 레터 헤더(날짜/에디터/저널/MS ID/Title/Decision/Dear) → 안내문단
→ `\hrule` → `\section*{Reviewer \#N}` → General assessment `\comment{}`
→ `\subsection*{Comment N}` → `\comment{}` → `\response{}` → `\changes{}`

## R3: 원고 반영 + 변경 표시 (revblue)
`\changes{}`의 문장을 원고 해당 위치에 실제로 삽입한다.
**변경·추가된 모든 텍스트는 파란색 `#0070C0`으로 표시** (저널 관행).
- 삭제분은 제거하고 표시하지 않는다 (`w:del` 미사용)
- docx: 변경 run에 `<w:color w:val="0070C0"/>`
- LaTeX: `\textcolor{revblue}{...}`
→ marked본과 clean본 2종을 각각 생성한다.

## R4: 정합성 검증 (GATE R)
| 항목 | 기준 |
|------|------|
| 코멘트 커버리지 | R0 총 건수 == Response 응답 건수 (누락 0) |
| Changes 실체성 | 모든 `\changes{}`가 실제 원고에 반영됨 (계획문 금지) |
| marked ↔ clean | 색상 제외 본문 내용 완전 일치 |
| 수치 일관성 | 새로 넣은 수치가 Step 4 산출물과 일치 (VerifiedRegistry) |
| 신규 인용 검증 | 추가 문헌에 Step 7 Layer 0~4 적용 (철회 확인 포함) |
| 어조 | 정중하고 방어적이지 않게. 리뷰어 지적을 인신적으로 반박하지 않음 |

GATE R 통과 조건: 커버리지 누락 0 + Changes 전건 반영 + marked/clean 일치

## R5: 제출 패키지
response_to_reviewers(PDF) + marked manuscript + clean manuscript + 필요시 SI
→ 저널별 제출 형식 확인 (일부는 docx만 허용: ScholarOne 등)

┌──────────────────────────────────────────────────────┐
│ 📝 STEP R 완료: [프로젝트] R[N]                     │
│ 코멘트: 총 [N]건 / 응답 [N]건 (누락 0) ✅            │
│ 분류: 수용[A] · 부분수용[B] · 방어[C]                │
│ 원고 반영: [N]곳 revblue 표시                        │
│ 신규 인용: [N]편 (철회 확인 완료)                    │
│ GATE R: [통과 / 미통과: 사유]                       │
└──────────────────────────────────────────────────────┘
