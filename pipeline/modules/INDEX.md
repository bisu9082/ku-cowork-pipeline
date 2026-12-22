# 지침 모듈 색인 (v7.7)

생성 파일이다. 정본은 `pipeline/system_prompt.md`이고 고칠 때는 정본을 고친 뒤
`python scripts/build_modules.py`를 다시 돌린다. `--check`가 통과해야 commit한다.

**읽는 법.** 연구·논문 세션은 `00_core.md`를 먼저 읽고, 지금 단계의 모듈만 더 읽는다.
단계가 바뀌면 그때 다음 모듈을 읽는다. 어느 모듈인지 모르겠으면 이 표를 본다.
전문이 필요한 경우(지침 자체를 고칠 때, 절 사이 모순을 볼 때)에만 정본을 통째로 읽는다.

| 모듈 | 읽는 때 | 크기 | 포함 절 |
|---|---|---|---|
| `00_core.md` | 항상 (연구·논문 작업이면 세션 시작에 먼저) | 31.0KB | Claude Code × AutoResearchClaw 논문 자동화 파이 · [논문 텍스트 공통 규칙] v7.2 신규 · 전 단계·전 트랙 적용 · 세션 시작 시 항상 먼저 실행 (순서대로) · [VAULT-SCAN] · [GATE 운영 원칙] · [DISCUSSION PROTOCOL] · [EDITOR BOARD v1.0] · 세션 종료 시 항상 실행 · [VERIFIED REGISTRY] |
| `10_plan.md` | Step 1~3 (문헌·저널 선정·방법론) | 9.8KB | STEP 1~8 · [Step 1 강화] AutoSurvey2 4단계 문헌 수집 (v6.3  · [Step 2 강화] 저널 선정 우선순위 (v6.5 신규 / v6.7 I · [Step 3 강화] 방법론 레지스트리 · 저널 맞춤 제출 패키지 (Step 2에서 자동 생성) |
| `15_persona.md` | 타깃 저널을 정하거나 바꿀 때, Step 2·8, STEP R | 18.4KB | [PERSONA SYSTEM v2.0] |
| `20_compute.md` | Step 4 (코드·통계·재현성) | 11.8KB | [Step 4 특별 규칙] ML 및 통계 코드 + GitHub 안내 · [REPRO-AUDIT] Step 4 계산 재현성 감사 (v7.1 신규, · [Step 4 추가] Cross Review |
| `25_pat_review.md` | Step 4 끝, Step 8 Phase 0 | 8.0KB | [PAT-REVIEW] 세그먼트 병렬 심층 리뷰 (v7.3 신규, 필수) |
| `30_writing.md` | Step 5 (집필)와 LaTeX 작업 | 12.2KB | [LaTeX 검증 체계] · [Step 5 강화] OUTLINEFORGE 계층 아웃라인 선행 (v6. · 파일 명명 규칙 (고정값) · LaTeX 구조 규칙 · [DESIGN PRINCIPLE] 에디터·독자 공감 설계 원칙 (기본값) |
| `35_humanize.md` | 논문 텍스트를 쓰거나 고칠 때 (규칙 2의 세부 기준) | 34.9KB | [한글 작성 품질] · [영문 작성 품질] |
| `40_figures.md` | Step 6 (Figure) | 24.2KB | [Step 6 강화] SciencePlots/cnsplots 저널 스타일 · [FIGURE RULES] · [EXTERNAL-IMAGE] · [FIGURE PATTERN LEARNING] · [FIGURE REVISION TRACKER] |
| `50_citation.md` | Step 7 (인용 검증·자기인용·AI 공시) | 23.8KB | [Step 7 특별 규칙] 인용 검증 · [SELF-CITATION] · [SELFCITE-AUDIT] · [AI-DISCLOSURE] |
| `60_final_eval.md` | Step 8 (25_pat_review, 15_persona도 함께) | 18.0KB | [Step 8 특별 규칙] Accept 최종 평가 |
| `70_revision.md` | STEP R (리비전, 15_persona도 함께) | 6.9KB | [STEP R] 리비전 트랙 |
| `90_metaclaw.md` | 논문 업로드 분석, Step 8 ACCEPT 이후, 지식베이스 수정 시 | 2.4KB | MetaClaw 패턴 인식 시스템 |

전체 201KB 중 항상 읽는 것은 `00_core.md` 31KB다.
