# v7.7 (2026-12-23) — 외부 이미지 모델 활용 규칙

## 추가

**`[EXTERNAL-IMAGE]` 섹션 신설** (지침 + `modules/40_figures.md`)
ChatGPT·Gemini 등 외부 이미지 모델을 피규어·그래피컬 앱스트랙트 작업에 쓰는 절차를 규정.
핵심 원칙은 **외부 모델을 렌더러가 아니라 도안 참조로만 쓴다**는 것.

- **A 트랙(데이터 피규어)**: 외부 이미지 생성 금지. 배치·구도 제안만 텍스트로 받는다.
  수치는 전달하지도 받지도 않는다. 최종 렌더는 matplotlib
- **B 트랙(그래피컬 앱스트랙트·개념도)**: 러프 도안을 참조로만 보고 SVG·TikZ로 재작도.
  외부 모델의 픽셀이 최종본에 들어가지 않는다
- **워터마크**: 제거·회피 금지(절대 규칙 3). 여백을 넓게 받아 잘라내는 것도 제거다.
  위 두 트랙을 지키면 제거할 워터마크 자체가 발생하지 않는다
- **B 트랙 진입 조건**을 Step 6 GATE 통과 항목으로 편입. 저널 AI 이미지 정책을
  저널 페이지에서 직접 확인해 `journal_profile.json`의 `ai_image_policy`에 기록
- 사용 기록은 기존 `pipeline_state.json`의 `models_used`에 필드를 덧붙여 남긴다

## 반영 근거 (저널 정책, 확인 시점 기준)

- 실험 데이터 이미지의 AI 생성·변형은 전 출판사 공통 금지
- Elsevier: 공시 전제로 설명용 도해 허용, 단 그래피컬 앱스트랙트는 범용 생성형 AI 대신
  전용 과학 일러스트 도구를 권고. Ku의 주력 투고처라 B 트랙 재작도가 사실상 요건
- Springer Nature·Nature Portfolio: 생성형 AI 이미지 원칙적 불가
- Science(AAAS): 편집자 사전 허가 필요

## 채택하지 않은 것

- **워터마크 제거 조항**: Ku가 요청했으나 절대 규칙 3 및 지침 본문(워터마크 제거 시도 금지)과
  정면 충돌하므로 넣지 않았다. 여백 확대는 재작도 시 구도 확보 용도로만 남겼다
- **외부 모델로 수치 피규어 직접 생성**: 확산 모델이 수치를 근사·왜곡하므로
  절대 규칙 1(실행하지 않은 수치 생성 금지)에 걸린다

## 패널 1차에서 잡힌 자체 결함 3건 (반영 완료)

1. 신설하려던 `ai_usage_ledger.json`이 기존 `pipeline_state.json` `models_used`와
   중복 저장소가 되어 공시가 한쪽만 보고 작성될 위험 → 기존 파일 확장으로 변경
2. 신설하려던 `GATE-F`가 번호 체계 밖이라 절대 규칙 4의 보호를 못 받음 →
   Step 6 GATE 통과 항목으로 편입
3. A 트랙에 "수치를 전달해야 하면" 구멍이 남아 있었음 → 수치 전달 자체를 차단

---

# AutoResearchClaw Pipeline — Release Notes

---

## v7.6: 2026-12-15

규칙을 늘리지 않고, 이미 있는 규칙이 실제로 지켜지게 바꿨다. 근거는 2026년 하반기까지 나온
에이전트 하네스·컨텍스트 엔지니어링·LLM 평가 연구다(조사 기록: `audits/2026-12-15_llm_methods_review.md`).

### 1. 결정론 훅: tex_guard (신규)

`scripts/hooks/tex_guard.py`. Claude Code PostToolUse 훅으로 .tex/.bib 저장마다 돈다.
em dash(`—`, LaTeX `---`), `\cite` 키가 bib에 없음, bib 키 중복을 잡고 종료코드 2로 Claude에게
돌려준다. `--final`은 미해결 표기·DOI 없는 항목·인용 안 된 항목까지 본다(Step 7 Layer 0 맨 앞).

지침 문장은 모델이 기억해야 지켜지고, 훅은 모델과 상관없이 돈다. 절대 규칙 6(em dash)은
v7.2부터 있었는데 **저장소의 템플릿(`main_template.tex`·`si_template.tex`)과 예시 원고
(`pipeline/latex/`)에 각각 25건**(본문 em dash 24, 표 칸 `---` 1) 남아 있었다. 규칙을 적어 두는 것과 집행하는 것은 다르다는 실측이다. 설치는 `pipeline/hooks/README.md`.

### 2. 지침 모듈화: 단계별로 읽는다 (신규)

`scripts/build_modules.py`가 정본 `system_prompt.md`를 13개 모듈로 나눈다(`pipeline/modules/`).
세션은 `00_core.md`(31KB)와 현재 단계 모듈만 읽는다. 전문은 194KB다.

- **정본은 여전히 하나다.** 모듈은 생성 파일이고 손으로 고치지 않는다
- `--check`가 [시작-1] 4번에 들어갔다. 모듈이 정본과 다르면 세션 시작에서 걸린다
- 절 제목으로 배정하므로 새 절을 넣으면 `MAP`에 추가해야 빌드가 통과한다(누락이 조용히 지나가지 않는다)
- GATE 통과 후 다음 단계 모듈을 먼저 읽는다(GATE 운영 원칙 5)

긴 컨텍스트 중간에 놓인 지시는 덜 지켜진다. 2026-05 연구에서 같은 과제를 긴 문맥의 끝에서
비슷한 글 사이 중간으로 옮기자 정확도가 16~56점 떨어졌다. 190KB 지침에서 Step 7 규칙은
문서 한가운데에 있었다.

### 3. Step 8 채점: 근거 먼저, 교차 검토, 확률 폐지

- **축별 근거 필수.** 점수 전에 원고 위치와 짧은 인용을 적는다. 근거 없는 점수는 결측
- **Phase 2-B 교차 검토 신설.** 리뷰어가 서로의 코멘트에 동의·보완 필요·반대를 단다.
  과반 반대 코멘트는 필수 대응에서 뺀다. 반대 할당량은 두지 않았다
- **Accept 확률 % 폐지.** 보정된 적 없는 숫자였다(GATE 미통과 원고도 75% 초과).
  최종 권고는 GATE 8 + 다수결 + Major·Reject 판정 수로 바로 정한다
- **이전 판 대비 쌍대 비교.** 같은 원고를 다시 채점할 때 축마다 이번 판·이전 판·같음을 고른다
- 환산식 분모를 "유효 축 수"로 바꿨다. 결측이 없으면 v7.5와 같은 값이다

같은 모델이 쓴 원고를 같은 모델이 채점하면 자기 글을 후하게 보는 편향이 있고, 평가를
여러 차원으로 쪼개면 그 편향이 평균 31.5% 줄었다는 보고가 있다. 페르소나 지시 자체는 사실
정확도를 올리지 못한다는 결과가 여러 번 나왔다. 그래서 페르소나는 그대로 두되 역할을
"정확도"가 아니라 "체크리스트 범위"로 보고, 걸러 내는 일은 교차 검토에 맡겼다.

### 4. 작은 변경

- PAT-REVIEW 서브에이전트 프롬프트 배치: 전문 → 담당 세그먼트 → 지시 순
- MetaClaw 지식베이스는 항목 단위로만 고친다(통째 재작성 금지, `hits`/`misses` 필드). ACE의 context collapse 대응
- "절대" 표지를 절대 규칙 6개에만 남겼다. 파일 명명·패널 레이블·색상 규칙·독자 공감 설계 헤더에서
  뺐다(내용은 그대로). 규칙 강도 해석(v7.2)과 헤더가 서로 어긋나 있었다
- [시작-1]의 "@import로 전문 로드" 문구 삭제(WORKSPACE.md와 모순), 시작 카드의 고정 "v7.4" 제거

### 패널 평가 (6인: 전문가 3 + 에디터 보드 3)

| | 1차 | 지적 | 2차 |
|---|---|---|---|
| X1 에이전트 하네스 | R2 | 단계 전환 때 모듈을 읽으라는 지시가 GATE에 없음 | R1 |
| X2 LLM 평가 | R1 | 10점 축 자체는 여전히 미보정, 과거 투고 결과로 역산 필요 | R1 |
| X3 연구 무결성 | R2 | bib가 다른 폴더면 모든 인용을 허구로 오탐 | A |
| E1 편집장 | A | 원고 판정 범위 변화 없음 | A |
| E2 심사 운영 | R2 | "필수 대응 0건"을 ACCEPT 조건으로 두면 상위 3개 양식 때문에 영원히 발동 안 함 | R1 |
| E3 무결성 | R1 | 모듈 직접 수정 위험 → --check로 막힘 확인 | A |

1차 지적 3건을 고쳤다(GATE 5항, `\bibliography`·`\addbibresource` 경로 해석, ACCEPT 조건을
"Major·Reject 판정 0명"으로). 수행 순서 합의: 훅 → 채점 → 모듈화 → 헤더 정리.

### 채택하지 않은 것

- **교차 모델 리뷰(GPT·Codex로 원고 채점).** 자기선호 편향 완화에 효과가 있지만 미투고 원고를
  외부 AI 서비스로 보내는 일이라 절대 규칙 5에 걸린다. 공개된 논문으로만 시험할 수 있다
- **반대 의견 의무 할당.** 실제 결함이 없어도 반대를 만들어 낸다
- **"생각하라·다시 확인하라" 류 문구 일괄 삭제.** 최신 모델에서는 이런 문구가 과잉 검증을
  만든다는 권고가 있다. 다만 이 지침의 검증은 대부분 도구 실행(refverify, REPRO-AUDIT)이라
  문구 삭제 대상이 아니다. 문장형 검증 지시만 v7.7에서 따로 본다

### 보류 (v7.7 후보)

- **채점 역산 보정.** Ku의 억셉·리젝 원고 여러 편을 Step 8에 넣어 판정이 실제 결과와 맞는지 본다.
  맞지 않으면 10점 축을 충족·부분·미충족 3단으로 바꾼다
- 금지 표현(`금지` 101회) 전수 정리. 헤더만 고쳤다. 본문은 조건을 잃을 위험이 있어 절 단위로 따로 한다
- Humanize 규칙 중 기계 판정 가능한 패턴을 tex_guard로 옮기기

---

## v7.5: 2026-11-21

에디터를 1인에서 3인 합의 체제로 바꾸고, 착수 전 볼트 조회를 넣고, 자기인용 DB를 실제 보유 논문과 다시 맞췄다.

### 1. EDITOR BOARD — 에디터 3인 합의 체제 (신규)

v7.4의 단일 EDITOR를 3인으로 확장했다. **역할을 임의로 나누지 않았다.
원고를 죽이는 경로 셋에 하나씩 붙였고, 각 경로는 실제 손실에 대응한다.**

| | 역할 | 대응하는 실제 손실 |
|---|---|---|
| E1 | 편집장 — 스코프·데스크 | ES&T `limited scientific significance` · PSEP 데스크 · JCCM `focus too narrow` · JRR `not appropriate` · ENVPOL · JCIM |
| E2 | 부편집장 — 심사 운영 | Analyst 리뷰어 2인 모두 `significance Moderate — not suitable` |
| E3 | 제작·윤리 — 무결성 | mdpisensors 수치 조작 적발 · chelator2 재현불가 폐기 · 자기인용 허구 13건 |

- **세션마다 1회** 현재 단계 기준 평가 → [시작-5] 신설
- 셋이 **독립 판정** 후 **디스커션으로 다음 행동 1개 합의.** 평가만 내고 끝내지 않는다
- 2:1은 다수를 따르되 소수의견 보존. 3인 분산은 SmartPause
- **E1 단독 거부권** — 스코프 이탈은 되돌릴 수 없다. 리뷰어 지적은 리비전으로 고치지만
  데스크 리젝은 원고를 다시 쓰게 만든다
- 섹션·그림 단위는 **E3 단독**이 기본. 매번 3인을 부르면 집필이 멈춘다
- `editor_board.json` 신설. `editor_log` 스키마 확장(3인 판정·합의·소수의견·다음 행동)
- **3인 합의가 Ku 승인을 대체하지 않는다**

⚠️ 세 사람 판정이 늘 같으면 페르소나가 부실한 것이다. `journal_profile.json`을 다시 본다.

### 2. Layer 0에 reference-verifier 추가

`the-aurora-lab/reference-verifier` (MIT, pip). CrossRef·OpenAlex·DBLP·arXiv·PubMed 조회,
**종료코드 1**이라 GATE에 건다.

넣은 이유는 측정된 수치다. held-out 246건 벤치마크에서 **날조 54/54 적발, 잘못된 DOI 30/30 적발,
flag 정밀도 98.8%.** 그리고 **`WRONG DOI`를 독립 범주로 분류한다** — DOI는 리졸브되는데 다른
논문을 가리키는 경우. 2026-07-19 허구 자기인용 13건이 정확히 이 유형이었다.

한계도 적었다. 철회 확인은 무료 코어에 없으므로 **Layer 4를 유지**한다. 목적이 존재 확인이라
연도·venue·저자목록 오류는 범위 밖이다. 외부 전송은 제목·제1저자·연도·식별자뿐이고
원고 본문은 나가지 않지만, 공저자 원고에서는 Ku가 판단한다.

### 4. VAULT-SCAN — 착수 전 세컨드 브레인 조회 (신규)

v7.4까지 **지침 전문 3,000여 줄에 볼트·Obsidian·01-Projects가 한 번도 나오지 않았다.**
WORKSPACE.md의 볼트 규칙은 전부 쓰기 방향(상태 갱신·노트 생성)이고 **읽기 지시가 0건**이었다.
볼트에 프로젝트 130여·저널 60여·방법론 30여 노트가 쌓여 있는데 파이프라인이 그걸 안 봤다.

Step 0보다 앞에 둔다. 조회 대상은 `01-Projects`(폐기·보류 **사유**), `05-Journals`(반려 이력),
`03-Methods`(재사용 자산), `04-Papers`(자기인용 후보, 심사중 제외), `00-Inbox`.

- 걸리는 게 없어도 🧠 카드를 1회 출력한다. **"봤는데 없었다"와 "안 봤다"는 다르다**
- 같은 주제가 `폐기`·`보류`로 이미 있으면 **SmartPause**
- 읽기 전용. 볼트 내용을 원고 근거로 쓰지 않는다(메모이지 문헌이 아니다)
- 볼트 git은 `--no-optional-locks` 읽기만 — lock 잔류가 obsidian-git 자동 커밋을 막는다
  (2026-11-20·11-21 실제 사고. 점검 도구가 점검 대상을 망가뜨린 사례)

**근거는 실측이다.** 2026-11-21 반도체 주제 검토에서 볼트를 뒤져 `semipfas` 폐기와
`heanitriding` "차별화 어려움" 판정, 재료계산 인계노트의 5주제 평가를 찾았다.
**규칙이 있어서가 아니라 우연히 본 것이고, 안 봤으면 판정이 끝난 주제를 새 주제로 제안했을 것이다.**

### 3. 자기인용 DB v2.5 → v2.6 (42 → 51편)

`Desktop/my paper` PDF 51건과 전수 대조해 **누락 9편**을 찾았다. 전건 CrossRef DOI 리졸브 +
저자 Ku Kang 대조 통과.

J55 Analytical Letters 59:3218-3230 · J56 JCIM 66:13570-13585 · J57 Advanced Science ·
J58 ACS Omega 11:62050-62059 · J59 React. Chem. Eng. · J60 Studies in Conflict & Terrorism ·
J61 Appl. Radiat. Isot. 240:113084 · J62 Ann. Nucl. Energy 243:113032 ·
J63 Nucl. Eng. Technol. 59:104811

부수 교정: 저널명 HTML 엔티티(`&amp;`) 2곳. 백업 `ku_publications_backup_v2.5_20261121.json`.
보류 1건 — 국내지 '화학테러 경찰 대응체계 AcciMap'은 CrossRef 미검색.

⚠️ **J58·J60·J61·J62·J63은 볼트 노트가 아직 "심사중"이거나 "APC 대기"로 남아 있다.**
실제로는 권·페이지까지 나왔다. 볼트 갱신이 필요하다.

---

## v7.4: 2026-11-03

Step 8 평가를 저널 실데이터 기반으로 바꾸고, Humanize EN에 1차 출처를 넣었다.

### 1. 저널 페르소나를 일반론에서 실데이터로 (PERSONA SYSTEM v2.0)

v1.0은 "Nature family는 impact 우선, ACS/Wiley는 rigor 우선" 같은 **저널 유형별 일반론
표**로 에디터를 세웠다. 같은 ACS라도 저널마다 싣는 것이 다른데 그 차이를 못 봤다.

- **[JP] 저널 프로파일 수집 신설.** Aims & Scope를 fetch하고, CrossRef에서 최근 2년
  게재 논문 메타데이터를 받아(50편 미만이면 3년으로 확대) 주제·방법론·응용 세 축으로
  상위 5개 클러스터와 비중을 뽑는다. 산출물은 `<코드네임>/journal_profile.json`.
- **수집 실패를 숨기지 않는다.** CrossRef → 저널 홈페이지 목차 → 유형별 기본값 순으로
  내려가되, 기본값을 썼으면 페르소나 카드와 GATE 8 판정문에 "실데이터 미확보"를 적는다.
- 저널 유형별 표는 삭제하지 않고 **[저널 유형별 기본값]**으로 격하했다.
- 에디터 판단 기준에 클러스터 겹침을 넣었다. **겹침 0%는 scope 이탈, 100%는 노블티
  부족이고 둘 다 desk reject 사유**라는 축이 생겼다.
- 90일 캐시. 같은 저널을 다시 쓸 때 재수집하지 않는다.

### 2. Step 8 리뷰어 3인 → 분야 전문가 5인

- **리뷰어를 역할이 아니라 분야로 세운다.** 기존 Associate Editor / Technical Expert /
  Domain Specialist는 어느 저널에서나 같았다. 이제 journal_profile.json의 5개 클러스터가
  곧 리뷰어 5인이고, 평가축도 각 클러스터의 `typical_methods`·`typical_questions`에서
  도출한다. 클러스터를 못 뽑았을 때만 기본 축 표를 쓴다.
- **실존 인물 금지를 명문화했다.** `R1 [클러스터명]` 형식으로만 표기한다. 해당 분야
  논문을 근거로 인용하는 것은 되지만 그 저자가 이렇게 말할 것이라고 쓰지 않는다.
  절대 규칙 1의 적용임을 적었다.
- **R5는 반드시 가장 비판적인 축을 맡는다.** 5인이 전원 우호적이면 채점이 작동하지
  않은 것이다.
- **Phase 0 PAT-REVIEW 발견을 5인 전원에게 입력으로 준다.** 같은 결함을 다시 찾느라
  예산을 쓰지 않게 한다.
- **채점을 100점 환산으로 통일했다.** 150점 만점을 100점으로 환산하고 GATE 기준도
  89점(기존 80/90 = 88.9%의 환산값)으로 바꿨다. 리뷰어 수를 다시 바꿔도 기준이
  깨지지 않는다. Accept 확률 공식의 채점 기여도 `X/100 × 0.5`가 되어 단순해졌다.
- 다수결은 5인 중 3인 이상 Accept.
- **에디터는 리뷰어 5인에 끼지 않는다.** 에디터는 Phase 3(Aims & Scope)을 주도한다.
  리뷰어가 아니라 리뷰어를 배정하는 사람이기 때문이다. SCIENTIST 페르소나는 JP-3에서
  이미 1위 클러스터 아키타입으로 만들었으므로 R1로 들어가고 따로 만들지 않는다.
- Phase 3은 [JP] 산출물을 재사용한다. 같은 수집을 두 번 하지 않는다.

### 3. Humanize EN v5.0: Wikipedia 1차 출처 반영

지금까지 Aboudjem·matsuikentaro1·academic-humanizer·harshaneel 등 **2차 가공본만**
인용했다. 그 공통 상류인 **Wikipedia "Signs of AI writing"**(WikiProject AI Cleanup
유지보수)을 `blader/humanizer`(64k stars, MIT) 경유로 직접 넣었다.

**[EN-S1-F] 신설.** v4.0에 없던 패턴만 골랐다.
- **Not X but Y** (Wikipedia 1순위 텔). 기존 EN-S1-B의 "Not only...but also"와 다른 구문이다
- **없는 반론 세우기** ("A tempting approach would be...")
- **빌린 권위** ("Experts believe...", 인용 없는 "Numerous studies have shown").
  문체 문제가 아니라 **VerifiedRegistry 위반**으로 분류했다
- **문서 자체를 서술** ("This section describes...", "The table below compares...")
- **제목을 첫 문장에서 반복** / **심오한 척하는 격언** / **is·are·has 회피** /
  **장식용 볼드·제목**

**과잉교정 방지를 함께 넣었다.** G-4 보존 목록에 두 가지를 추가했다. 표준 상호참조
(`Table 2 lists...`)는 문서 서술이 아니고, 저널 요구 구조화 초록 라벨(`Background:`)의
볼드는 장식이 아니다.

**미채택 기록**: `lakshitha-dev/ai-humanizer-skill`은 GPTZero·Turnitin·Pangram 통과가
명시적 목표라 **절대 규칙 3(워터마크 제거·회피 처리 금지)과 정면 충돌**한다. 채택하지
않았고 그 사유를 지침 본문에 적었다. 채택한 blader/humanizer는 반대로 "탐지기 통과는
목표가 아니다"라고 명시해 Ku 규칙과 방향이 같다.

### 4. [EDITOR-PASS] 집필 중 에디터 항목 평가 신설

Step 8 채점은 원고가 완성된 뒤다. 거기서 scope 이탈이 나오면 되돌릴 게 많다.
에디터가 **항목이 만들어질 때마다** 보도록 했다.

- **트리거**: Step 5는 섹션 1개 완성 시(Humanize 실시간 점검과 같은 자리),
  Step 6은 Figure 1장 / Table 1개 생성 시(기존 "Figure 1장씩" 규칙에 붙임),
  Step 7은 Layer 4 통과 후 1회.
- **평가 3축 고정**: 전달(이 항목만 본 독자가 무엇을 얻는가) / 적합(클러스터와의 관계) /
  위험(desk reject 사유가 되는가). 항목마다 바꾸지 않는다.
- **Figure·Table 고유 질문**: 캡션만 읽고 이해되는가(독자는 본문보다 그림을 먼저 본다),
  이 Table은 Figure여야 하지 않는가, 본문인가 SI인가.
- **5줄 카드 고정.** 항목마다 긴 평가를 내면 집필이 멈춘다.
- **멈춤 조건은 desk reject 사유 하나뿐이다.** 그 외에는 안 멈춘다. GATE가 아니라
  집필 중 피드백이다.
- **`editor_log` 누적**(pipeline_state.json 안). Step 8 Phase 3에서 EDITOR가 이 로그를
  읽어 **같은 요구가 3회 이상 반복됐는데 안 고쳐졌으면 감점**한다. Phase 3은 항목 단위
  재평가를 하지 않는다. 그건 EDITOR-PASS가 이미 했다.
- **축 분리를 명시했다.** 같은 항목에서 Humanize(문체) · FIGURE RULES(규격) ·
  EDITOR-PASS(내용·scope)가 함께 돌지만 묻는 것이 다르다. 겹치면 EDITOR-PASS가 양보한다.
- 배치: 처음에 AUDIENCE PROFILE 절에 넣었다가 **PERSONA SYSTEM으로 옮겼다.**
  `journal_profile.json`과 EDITOR 페르소나를 쓰므로 그쪽이 정본이다. AUDIENCE PROFILE에는
  포인터만 남겼다.
- 함께 고침: 페르소나 연계 절이 "Step 1 타깃 저널 결정 직후"라고 쓰던 것을 **Step 2**로
  바로잡았다(저널 선정은 Step 2이고 이 시스템의 트리거도 Step 2다). 감사에서 미처리로
  남겼던 3건 중 1건이 해소됐다.

### 5. [JP] 절차 실호출 검증에서 고친 것 (2026-11-03)

지침에 적은 CrossRef 쿼리를 ACS Sensors(ISSN 2379-3694)로 실제로 돌려봤다.
쿼리는 작동했지만(최근 2년 1,903편) **설계 전제 세 개가 틀렸다.**

- **초록이 거의 없다.** 1,903편 중 초록 있는 것은 **457편(24%)**뿐이다. JP-2를
  "제목·초록을 묶는다"로 써놨는데 76%는 초록이 없다. `has-abstract:true`를 1차 필터로
  올리고(457편이면 충분하다), 50편 미만이면 필터를 빼고 **제목만으로 묶되 그 사실을
  페르소나 카드에 명시**하도록 고쳤다. `journal_profile.json`에 `abstract_coverage`와
  `basis` 필드를 추가했다.
- **`subject` 필드가 비어 있다.** 주제 축을 여기에 의존하지 않도록 명시했다.
- **front matter가 `type:journal-article`을 통과한다.** "Issue Publication Information"
  같은 것이 섞여 들어온다. `has-abstract:true`가 대부분 걸러내고, 남으면 제목으로
  제외한다(`Correction to`, `Retraction of`, `Expression of Concern` 포함).
- **틀린 ISSN은 오류가 아니라 빈 결과를 돌려준다.** `0003-2700`으로 호출했더니 빈 응답이
  왔다. 0편이 나왔을 때 "저널이 없다"가 아니라 **ISSN부터 의심**하도록 했고, ISSN을
  기억에서 쓰지 말고 `journals?query=` 조회로 확정하게 했다(ID 역검증 규칙 적용).
- `rows` 최대가 100임을 적었다.

이 검증을 안 했으면 모든 Step 2에서 클러스터가 조용히 빈약해졌을 것이다.

### 6. 재타깃 구멍 (2026-11-03, "연구마다 저널마다"를 재확인하다 발견)

페르소나를 프로젝트별로 만들도록 했는데, **저널이 바뀌는 경우를 빠뜨렸다.**

- **캐시 키가 시간이었다.** "90일 이내면 재수집하지 않는다"만 있고 `journal` 필드를
  대조하라는 규칙이 없었다. **재타깃 후 90일 안에 Step 8을 돌리면 이전 저널
  프로파일로 채점한다.** 에디터와 리뷰어 5인 전원이 틀린 기준으로 돈다.
  Ku는 저널 전환이 일상이다(PSEP→RESS→JLPPI, ACS Sensors→AEM→SnAB, JTG→PG→JBS).
  → 캐시 키를 **저널**로 바꿨다. 읽을 때마다 `journal`·`issn`을 현재 타깃과 대조한다.
- **[JP-R] 재타깃 절차 신설.** 이전 프로파일을 `journal_profile_[이전저널].json`으로
  보존(덮어쓰지 않는다. 왜 떠났는지가 근거가 된다), 전 절차 재실행, 페르소나 카드
  재생성, 이미 쓴 원고를 EDITOR-PASS로 섹션 단위 재평가.
- **`editor_log`에 `journal` 필드 추가.** 이전 저널 기준 항목은 Phase 3의 반복 횟수에
  세지 않는다. 저널이 바뀌면 요구도 바뀐다. 지우지는 않고 이력으로 남긴다.
- **Step 0에 진입점 [J] 추가.** "저널 바꾸자", "리젝됐으니 △△로", 볼트 노트의
  `journal` 필드 변경을 감지해 **어느 Step으로 가든 [JP-R]을 먼저** 돌린다.
- **STEP R에 저널 프로파일 절 추가.** 리비전은 판정을 준 그 저널이 타깃이다.
  원본 폴더의 프로파일을 쓰되 `journal` 일치를 확인한다(리젝 후 다른 저널로 갔던
  원고의 프로파일이 남아 있을 수 있다). R3에서 고친 섹션은 EDITOR-PASS를 돌린다.
  리뷰어 요구를 반영하다가 scope를 벗어나는 일이 있다.
- `ABSOLUTE_RULES.md`에 5-2절로 요약을 넣었다.

### 7. 2차 독립 감사에서 잡아 고친 것 (재타깃 봉합의 봉합)

재타깃 구멍을 막았다고 보고한 뒤 다시 감사를 돌렸더니 **그 봉합 자체에 구멍이 있었다.**

**치명 4건**
- **감지 지점이 엉뚱한 절차를 불렀다.** 저널 불일치를 실제로 감지하는 세 곳
  (Phase 2 / Phase 3 / STEP R)이 모두 `[JP]`를 호출했다. `[JP]`는 단순 재수집이라
  **이전본 보존·페르소나 카드 재생성·editor_log 표기·원고 재평가가 전부 빠진다.**
  게다가 `[JP]`는 이전 프로파일을 **덮어쓴다** ("덮어쓰지 않는다"는 규칙과 정면 충돌).
  → 분기했다. **없으면 [JP], 다르면 [JP-R].**
- **STEP R이 원본 프로파일을 덮어쓸 수 있었다.** 그것도 방향이 반대였다. 리젝 후
  더 새 저널로 옮긴 프로파일이 남아 있을 때 `[JP]`를 돌리면 **최신을 옛것으로 되돌린다.**
  → STEP R은 원본을 **읽기만** 하고, 저널이 다르면 `<코드네임>_R[N]/`에 따로 만든다.
  리비전 폴더에 `pipeline_state.json`을 두어 R3의 EDITOR-PASS 카드를 쌓는다.
- **Phase 3의 `editor_log` 읽기에 `journal` 필터가 없었다.** 제외 규칙을 [JP-R]과
  EDITOR-PASS 절에만 적고 정작 읽는 곳에 안 적었다. 감점 폭(건당 5점, 최대 15점)과
  "같은 demand"의 판정 기준(문자열이 아니라 요구 내용)도 없어서 함께 넣었다.
- **클러스터가 5개 미만이면 채점이 붕괴했다.** JP-2는 "나온 만큼만 쓴다"인데 환산식은
  `150점`·`5인`에 하드코딩돼 있었다. "리뷰어 수를 바꿔도 기준이 안 깨진다"는 선언이
  거짓이었다. → `round(합계 / (리뷰어수 × 30) × 100)`, 다수결은 과반으로 일반화.
  **3인 미만이면 채점하지 않는다**(프로파일이 부실하다는 뜻이다).

**중대 6건**
- `issn` 대조가 세 곳에서 빠져 `journal`만 봤다. 자매지·개명 저널이 안 걸린다
- **"현재 타깃"의 정본 위치가 없었다.** `pipeline_state.json`의
  `target_journal`·`target_issn`으로 못박고 `target_issn` 필드를 스키마에 추가했다
  (기존 스키마에 ISSN이 아예 없어서 `issn` 대조에 비교 대상이 없었다)
- **Step 0 `[R]`과 `[J]`가 충돌했다.** 리젝 통지 + 재타깃이 두 신호를 동시에 만족하는데
  우선순위가 없었다. 더 근본적으로 `[R]`의 감지 신호("판정 통지")가 STEP R의 진입
  조건("Major/Minor Revision")보다 넓어서, **리젝이 STEP R로 들어갈 수 있었다.**
  → "STEP R은 Major/Minor 전용, 리젝은 [J] 경로"를 명시
- `[J]`가 "볼트 노트의 journal 필드"를 참조했는데 지침 어디에도 없는 개념이다.
  `pipeline_state.json`의 `target_journal`로 바꿨다
- `basis`·`abstract_coverage`를 기록만 하고 읽는 곳이 없었다. Step 8 출력과 GATE 8
  명시 조건에 넣어 **제목만으로 뽑은 클러스터가 판정문에 드러나게** 했다
- Humanize EN 버전 참조 2곳이 v4.0으로 남아 있었고, `ABSOLUTE_RULES.md` 헤더가
  v7.3/2026-10-27이었다

### 8. 개정 직후 독립 감사에서 잡아 고친 것

- **Accept 확률 밴드가 GATE 8과 모순이었다.** v7.3까지도 있던 결함인데 이번에 드러났다.
  공식에 일관성 고정 20%와 Scope 최소 21%가 들어가 **GATE 통과 하한이 이미 85.5%**다.
  그래서 `55~74% MINOR` / `35~54% MAJOR` 구간은 도달 불가능한 사문이었고, 반대로
  채점 50점·Scope 100점이면 75%가 나와 **GATE 미통과인데 ACCEPT 권고**가 떴다.
  고쳤다: GATE 미통과 시 밴드를 적용하지 않고 ACCEPT 권고를 낼 수 없다. 통과 시에만
  95 / 90 / 85.5 밴드를 적용한다. MetaClaw 트리거 B도 "GATE 통과 + ≥95%"로 묶었다.
- **환산 반올림 규칙이 없었다.** 150점 만점을 ×2/3 하면 89.0이 안 나온다(133 → 88.67,
  134 → 89.33). `round(합계 × 2 / 3)` 후 비교로 명시했다. 133점이 89점으로 통과한다.
- **리뷰어 양식에 em dash가 혼입됐다.** `[R1 — 클러스터명]`. 그 양식은 출력 템플릿으로
  복사되는 자리다. `R1 [클러스터명] ([N]%)`로 통일했다.
- **Phase 3에 EDITOR 주도라는 문장이 없었다.** 연계 절에만 적고 Phase 3 본문에서 받지
  않았다. 추가했다.
- **`serves as`가 S1-A와 S1-F에 중복 등재됐다.** S1-F에서 뺐다.
- **빌린 권위의 등급이 S1-F와 S2-A로 갈렸다.** 기준을 인용 유무로 정했다. 인용 없으면
  S1-F 즉시 제거, 인용 있는데 반복되면 S2-A.
- **S1-F가 Step 7 체크리스트와 완료 보고에 없었다.** 양쪽에 넣었다.
- **179행 "3인 독립 채점"**, **797행 "Phase 2 채점으로 넘어가지 않는다"**(Phase 1이
  맞다) 두 곳이 구 번호로 남아 있었다.
- **`journal_profile.json`과 `repro_ledger.json`이 저장 경로 구조 표에 없었다.** 넣었다.
- **존재하지 않는 `G-5` 참조**와 **`Notably,` 무조건 금지 문구**(G-4 완화와 충돌)를 고쳤다.

미처리 (기존 결함, Ku 판단 대기):
- Phase 1의 3관점(혁신자·실용주의자·비판자)과 Phase 2의 R1·R2·R5가 축이 겹칠 소지
- EN-SCORE ≤40이 "Step 7 게이트"라고 선언돼 있으나 GATE 7 통과 조건 목록에는 없음
- 페르소나 연계 절이 "Step 1 타깃 저널 결정 직후"라고 쓰는데 저널 선정은 Step 2

---

## v7.3: 2026-10-27

Google Research가 2026-10-14 공개한 Deep Review를 검토했다. **서비스는 채택하지
않고 구조만 가져왔다.**

- **[PAT-REVIEW] 신설.** Jayaram et al. (2026) arXiv:2606.28277의 Paper Assistant
  Tool 구조를 Claude Code 서브에이전트로 구현했다. 의미 세그먼트 분할, 전문
  컨텍스트 + 단일 세그먼트 담당, 적응 예산, 병렬 실행, 근거 통합. SPOT 벤치마크
  Math/CS에서 같은 모델의 오류 검출률이 55.2%에서 89.7%로 오른 구조다.
  Step 4(REPRO-AUDIT 직후)와 Step 8(Phase 0 신설) 두 곳에 걸었다.
- **발견 형식 고정.** 발견 1건마다 원문 직접 인용, 신뢰도, 그리고 `내가 틀렸다면`
  (이 발견이 거짓이 되려면 무엇이 참이어야 하는가)을 요구한다. 인용이 없거나
  반증 칸이 빈 발견은 통합 단계에서 등급을 낮추지 않고 폐기한다.
- **환각 가드 3종.** PAT가 문서한 실패 양상을 금지 규칙으로 적었다. 확인 없이
  outdated 선언, 참고문헌 발명, 이해 실패를 오류로 선언.
- **Deep Review 호스팅 서비스 업로드 금지.** 미투고·심사중·공저자 원고를 외부
  리뷰 서비스에 올리지 않는다. Deep Review는 로컬 버전이 없고 Gemini API 키는
  요금 결제 수단일 뿐 실행 위치를 바꾸지 않는다. 구글은 최대 1년 보관을 명시한다.
  [외부 행위 승인] 절대 규칙에 포함시켰다.
- **REPRO-AUDIT A6 검증 원장 추가.** ajogalekar/claude-codex-loop의 원장 규율에서
  가져왔다. 입력·코드·산출물 해시, 결함 ID 이월, 이전 원장 해시 체인.
  "PASS 라벨로 완료를 추론하지 않는다", "리뷰 후 파일이 바뀌면 그 리뷰는 무효",
  "라운드 소진은 통과가 아니라 미완료 중단". 같은 저장소의 시간당 자율 루프는
  채택하지 않았다. Codex 인증 세션과 UI 조작을 요구하고, 검증이 시뮬레이션
  단계이며, README 스스로 "두 모델의 의견으로 진실을 확립할 수 없다"고 적는다.
- **중복 제거.** Step 4 Cross-Model Review에서 재현성·seed·누설·검정력 질문을
  빼고 REPRO-AUDIT A1·A5로 넘겼다. Claim Verification 3항목(Citation·Numerical·
  Claim grounding)은 삭제했다. Step 7 Layer 1·2·3이 원고 전수로 수행하고 수치
  대조는 A3가 담당하므로 같은 질문을 세 번 묻던 구조였다. Step 8 Phase 4 수치
  매트릭스는 Phase 0 S3 세그먼트 산출물을 받아 쓴다. Step 8 Phase 1 비판자
  관점은 Phase 0 발견 목록에서 고르고 새로 상상하지 않는다.
- **시점 경계 명시.** 수치 대조가 A3·Layer 2·Phase 0 S3 세 곳에 나오는 것은
  중복이 아니라 시점이 다르기 때문임을 표로 적었다. A3는 쓰기 전(수치 확정),
  Layer 2는 쓴 뒤(집필 드리프트), Phase 0 S3는 조판 뒤(원고 내부 일관성).
  Step 8 Phase 1의 재현성 질문도 남겼다. A1·A5는 실제 재현 여부를,
  Phase 1은 원고가 그 사실을 서술하는지를 본다.

개정 직후 독립 감사에서 잡아 고친 것:
- **Step 4 세그먼트 범위.** PAT-REVIEW를 Step 4에도 걸면서 S5(주장-근거)·
  S6(프레이밍)이 함께 딸려갔다. Step 4는 집필 전이라 검증할 문장이 없는데
  GATE 4가 "치명 0건"을 요구해 **원리상 충족 불가능한 조건**이 됐다.
  실행 시점 표를 넣어 Step 4는 S1~S4(산출물 축), Step 8은 S1~S6(원고 축)으로
  갈랐다. Step 4의 S3은 본문 수치가 아니라 산출물과 표·Figure 초안을 본다.
- **SmartPause 조건 6종 → 7종.** 7번(PAT-REVIEW 치명)을 추가하면서 규칙 강도
  해석 절의 "발동 조건 6종에만" 문구를 고치지 않았다.
- **세션 시작 카드 버전 스탬프** v7.2 → v7.3.
- **검증 원장의 라운드 상한.** "라운드 수 소진은 미완료 중단"이라고 썼으나
  상한이 정의된 적이 없고 PAT-REVIEW는 명시적 무제한이다. 상한을 두지 않고
  "열린 결함을 남긴 채 중단하면 미완료 중단으로 적는다"로 고쳤다.
- **치명 의심의 조용한 폐기.** 인용 미확보 발견을 폐기하는 규칙이 치명 의심까지
  삼킬 수 있었다. 폐기 사실을 한 줄 남기도록 했다. GATE는 막지 않는다.
- **SmartPause 수치 불일치 허용 오차.** 기존 ±5%가 REPRO-AUDIT A3의 ±0.01과
  어긋나 있었다. 더 엄격한 A3 기준으로 통일했다.

미처리 (기존 결함, Ku 판단 대기):
- GATE 0·2·3·5·6이 정의되지 않은 채 "GATE CLEARED"를 전 단계에 요구한다
- STEP 0 진입점 [A]·[C]가 중간 GATE를 건너뛰는데 예외 조항이 없다
- Figure 막대 상단 여유가 y_max*1.15(P1 절)와 data*1.2(그래프 유형별 절)로 다르다
- Humanize KR 적용 범위가 "논문 제외"와 "국문 논문 텍스트 포함"으로 상충한다
- Turnitin Low/Med/High를 0~100 점수로 대체했다면서 보고 양식에 등급이 남아 있다
- citecheck 도구 설명이 Layer 1~4 수행이라 적혀 있으나 Layer 3은 API로 불가능하다

---

## v7.2: 2026-10-03

Cowork 종료에 맞춰 Claude Code 기준으로 정리하고, prompt-audit(audits/2026-10-03_prompt_audit.md) 1~5항을 반영했다.

- **논문 텍스트 공통 규칙 신설.** em dash(—, LaTeX `---`)는 논문 텍스트에서 0회. 기존 EN-WQ-1(≤3회), Humanize KR(1~2회)을 대체한다. 논문 텍스트(본문·SI·캡션·커버레터·리뷰어 응답·공시문)를 한 문장이라도 쓰거나 고칠 때마다 Humanize 점검을 실행하고 결과 블록을 함께 보고한다.
- **규칙 강도 해석 신설.** 절대 규칙 6개(VerifiedRegistry, 자기인용 검증, 공시 진실성, GATE, 외부 행위 승인, 논문 텍스트 규칙)와 사유를 밝히면 벗어날 수 있는 기본값을 구분했다.
- **Claude Code 환경으로 전환.** [시작-1]을 GitHub API 로드에서 로컬 clone `git pull`로 바꿨다. metaclaw JSON은 로컬 파일로 읽고, 지식베이스 갱신은 즉시 PUT이 아니라 Ku 승인 후 commit·push로 바꿨다. 세션 상태는 메모리 대신 프로젝트 `pipeline_state.json`에 기록한다.
- **정본 단일화.** clone은 `claude_research/ku-cowork-pipeline` 하나. ku-pipeline 스킬도 이 clone을 읽는다.
- **저장 구조 일원화.** 바탕화면 `SAVE_ROOT/Step1~8`을 `claude_research/<코드네임>/{data,code,figure,latex,upload}`로 바꿨다.
- **도구 요건 명시.** pdflatex·bibtex·Node.js·citecheck·detex가 없을 때의 대체 경로를 적고, 도구가 없다는 이유로 GATE를 통과 처리하지 않도록 했다.
- **모순 수정.** 자기인용 DB 기준을 2.3으로 통일하고 버전을 숫자로 비교한다(문자열 비교는 2.10을 구버전으로 판정함). 인용 검증 "3층" 표기를 "5층(Layer 0~4)"으로 고쳤다. Figure 설정을 투고용 P1과 검토용 P2로 나눠 constrained_layout과 subplots_adjust 충돌을 없앴다. 리비전 대응을 Step 6이 아니라 STEP R로 고쳤다. Humanize EN의 S1-A 어휘 목록을 문맥 판단으로 바꾸고, Notably 규칙을 G-4와 맞췄다.
- **공시 표기.** 모델명 예시를 Claude Opus 5.5로 바꾸고, 실제 사용 모델을 `models_used`에 기록하도록 했다.
- **헤더 정리.** 지침 헤더의 v5.5~v7.1 변경 이력을 이 파일 하단으로 옮겼다. 지침 본문의 em dash 구분자도 콜론으로 바꿨다.

---

## v6.8.2 — 2026-07-19

v6.8.1이 도입한 `?t=[난수]` 캐시 우회가 실제로는 작동하지 않음을 확인해 방식을 바꾼다.

raw.githubusercontent.com은 쿼리스트링을 바꿔가며 3회 요청하고 20초를 기다려도 계속 구버전(108,680B)을 반환했다. 같은 시각 GitHub API contents 엔드포인트는 최신(109,238B)을 반환했다. 캐시 무효화 시점을 통제할 수 없으므로 raw는 정본 판단에서 배제한다.

- 모든 GitHub 파일 로드를 `api.github.com/repos/.../contents/[경로]?ref=main`으로 전환했다. CDN을 거치지 않아 커밋 직후 최신이 오고, 응답의 size 필드로 교차 확인도 된다.
- 파일 존재·목록 확인은 `git/trees/main?recursive=1`을 쓴다.
- web_fetch만 가능한 상황에서 버전이 낮게 나오더라도 미업로드로 단정하지 않고, API로 교차 확인한 뒤 판정하도록 했다.

---

## v6.8.1 — 2026-07-19

GitHub 배포 검증 중 드러난 함정 2개를 방어한다.

- **CDN 캐시 우회.** raw.githubusercontent.com이 업로드 후 최대 5분간 구버전을 반환한다. 실제로 v6.8 업로드 완료 상태에서 v6.5가 로드됐다. 모든 GitHub raw fetch URL에 `?t=[난수]`를 붙이고, 로드 후 버전 번호를 내장 지침과 대조하도록 했다.
- **DB 정본 경로 고정.** ku_publications.json 정본을 `pipeline/metaclaw/`로 못박았다. 정리된 v2.1을 루트에만 올려 파이프라인이 읽는 경로에는 허구 DOI가 그대로 남아 있던 사고를 반영했다. DB 로드 직후 version 필드 존재와 항목 수를 확인하고, 어긋나면 self-cite를 진행하지 않는다.

---

## v6.8 — 2026-07-19

SELFCITE-AUDIT 신설. 2026-07-19 감사에서 ku_publications.json의 DOI 13건이 Ku와 무관한 타인 논문으로 연결되는 것을 적발한 데 따른 조치다. 자기인용 DB는 오류 시 Ku 논문에 남의 DOI가 실리므로 외부 문헌보다 위험하다.

- verified 필드 없는 항목은 self-cite 후보에서 자동 제외. under_review(심사 중) 논문은 인용 절대 금지.
- 감사 트리거 3종: Step 1 진입 시(필수), DB 추가 시(필수), 분기 1회 전수(권장).
- 판정은 출처(provenance) 교차 기준. 가장 위험한 것은 "DOI는 리졸브되는데 저자에 Kang이 없는" 경우로, 적발된 13건이 전부 이 유형이었다. 저자 대조를 생략하면 놓친다.
- CrossRef 404만으로 허구 판정하지 않는다. 국내지(10.31066·10.37944·10.31818)는 미등록이 흔해, 원문 인쇄값이면 doi_status=unregistered로 보존하고 인용 시 DOI를 생략한다.
- DB 수정 시 백업·무결성 재확인·integrity_note 기록을 의무화했다.

부수 작업으로 ku_publications.json을 v2.1로 재구축했다. 허구 13편 삭제, J2·J6 DOI 정정, 신규 10편 추가(bib 3 + PDF 7), 최종 32편 전수 verified.

---

## v6.7 — 2026-07-19

IEEE 저널을 티어 1로 격상해 ACS·RSC와 동급으로 다룬다. 티어 내 서열은 두지 않고 논문 성격으로 선택한다.

- Step 2 우선순위를 티어 구조로 재편: [티어1] ACS·RSC·IEEE → [티어2] Elsevier·Springer Nature.
- IEEE 선택 가이드 추가: 계측·불확도 → TIM, 센서 시스템 → Sensors Journal, 핵계측 → TNS, 공간매핑 → TGRS, ML 아키텍처 → TNNLS, 보건 ML → JBHI. 화학 메커니즘·분자 설계가 핵심이면 ACS/RSC.
- IEEE Figure 규격: single 88.9mm(3.5in) / double 181.6mm(7.16in), 패널 라벨 (a)(b)(c), DPI 300/600/1000.
- IEEEtran LaTeX 구조 + 제출 패키지(Index Terms, ORCID, Biography) + 인용형식 검증 추가. RSC TOC entry도 함께 보완.
- IEEE Access는 메가저널이라 티어 1에서 제외, MDPI에 준하는 조건부 취급.

---

## v6.6 — 2026-07-18

Humanize EN v2.0 → v3.0. 2026 탐지 문헌(academic-humanizer, harshaneel/humanize, 50+ peer-reviewed)을 반영했다. 핵심은 프레이밍 갱신 — 현대 학습형 탐지기(GPTZero 2025, Pangram)가 실제 잡는 것은 perplexity가 아니라 RLHF·instruction-tuning 흔적이다(arXiv 2605.19516).

- EN-S1-D: RLHF 보이스 제거 (불필요 균형·과잉 구조화·공손 헤징·완충 오프너·무내용 마무리). 최고 레버리지, 기존 최대 공백.
- Claim↔Evidence 동사 보정: 데이터보다 강한 동사 금지(prove → show empirically), 근거 없는 크기 형용사는 실측 수치로 귀속. VerifiedRegistry 연동.
- 학술 보이스 보호 목록: 과잉교정 방지 가드레일. 근거 헤징·수동태·we·기호·인용은 불가침.
- EN-S1-E: 미수록 텔 4종 ("In recent years" 오프너, 과장 구문, 분사구 꼬리, 필러 전환어).
- Best-of-N (선택, 기본 비활성): 고위험 단락 3~5 변형 중 AI-tell 최저본 선택.

정직한 전제 명시: 순수 규칙은 학습형 분류기를 완전 무력화 못 한다. 목표는 탐지 회피가 아니라 리뷰어가 느끼는 자연스러움과 문장 품질.

---

## v6.5 — 2026-06-18

### 새 기능

**Step 2: 저널 선정 우선순위 원칙 추가**
타깃 저널 제안 시 ACS → RSC → Elsevier → Springer Nature 순서를 기본값으로 적용한다. MDPI는 Ku가 명시적 사유를 제시할 때만 허용하며, 조건 없이 1순위 제안하는 것을 금지한다.

**Step 7: CiteCheck Layer 0 자동 인용 감사 추가**
기존 3층 인용 검증이 4층으로 업그레이드됐다. Layer 0에서 `citecheck-cli`(color4-alt/CiteCheck, MIT)가 전체 인용을 자동 스캔(CrossRef → SemanticScholar → OpenAlex → PubMed → arXiv → dblp)하고, ❌ 항목만 Layer 1 수동 검증으로 넘긴다. GATE 7 통과 조건에 "Layer 0 오류 0건" 항목이 추가됐다.

**Humanize EN v1.0 → v2.0: Writing Quality Check 4종 추가**
Imbad0202/academic-research-skills v3.7.0의 Writing Quality Check를 통합했다. 기존 S1/S2 패턴 탐지와 독립 실행.
- WQ-1: em dash 전체 ≤3회
- WQ-2: throat-clearing opener 7패턴 금지 ("It is worth noting that..." 등)
- WQ-3: synonym cycling 탐지 (동일 개념 무의미 동의어 교체)
- WQ-4: Rule of Three 반복 / 단락 길이 균일 / "Future studies" 남발 경고

Step 5 실시간 점검 및 Step 7 pre-submission 체크리스트, 완료 보고 박스에 WQ-1~4 항목이 포함된다.

---

## v6.4 — 2026-05-29

Humanize EN v1.0 추가 (AI 탐지 방지 시스템, 30패턴 + perplexity/burstiness 과학 기반). MODEL ROUTING 섹션 제거 (Cowork 단일모델 환경 반영).

## v6.3 — 2026-05

SciencePlots/cnsplots 저널 스타일 통합 (Step 6). AutoSurvey2 4단계 문헌 수집 강화 (Step 1). OUTLINEFORGE 계층 아웃라인 선행 승인 절차 (Step 5).

## v6.2 — 2026-04

Humanize KR v1.6.1 업데이트 (신규 패턴 9건, KatFish/LREAD 기반 정량 지표 8개, Fast/Strict 모드).

## v6.1 — 2026-04

VerifiedRegistry 허구 방지 절대 규칙 전 단계 적용. Step 7 4계층 인용 검증 강화. Step 8 Accept 확률 정량 평가.

## v6.0 — 2026-04

저널 페르소나 시스템 도입 (에디터/과학자 2층 아키타입, 실시간 독해 시뮬레이션, Step 2~8 동행).

## v5.x — 2026-03~04

v5.5 에디터·독자 공감 설계 절대 지침 (Audience Profile). v5.6 탑티어 저널 Figure 규격화 DB. v5.7 그래프 유형별 세부 규격. v5.8 Humanize KR v1.1 (60+ 패턴). v5.9 AutoResearchClaw v0.4.0 통합 (SmartPause, 3층 인용 검증, 3관점 채점).

---

## 부록: v5.5~v7.1 지침 헤더 이력 (2026-10-03 system_prompt.md에서 이관)

```
# Claude Cowork × AutoResearchClaw 논문 자동화 파이프라인 v7.1
# 기반: github.com/aiming-lab/AutoResearchClaw v0.4.0
# 저장소: github.com/bisu9082/ku-cowork-pipeline
# 업데이트: 2026-09-19
# v5.5 추가: 에디터·독자 공감 설계 절대 지침 (Audience Profile 시스템)
# v5.6 추가: 탑티어 저널 Figure 규격화 DB (9개 저널 Guidelines 실측 기반)
# v5.7 추가: 그래프 유형별 세부 규격 완전판 (bar/line/scatter/heatmap/box/pie/SHAP/histogram 등)
# v5.8 추가: 한글 작성 AI 문체 제거 원칙 (Humanize KR v1.1, 60+ 패턴 10카테고리)
# v5.9 추가: AutoResearchClaw v0.4.0 통합: Step4 Cross-Model Review,
#            Step7 3층 인용 검증, Step8 3관점 채점 강화, SmartPause 시스템
# v6.0 추가: 저널 페르소나 시스템: 에디터·저명과학자 아키타입 기반
#            2층 페르소나(에디터/과학자) + 실시간 독해 시뮬레이션 + Step2~8 동행
# v6.1 추가: VerifiedRegistry 허구 방지 절대 규칙 (전 단계 공통)
#            Step7 4계층 인용 검증 강화 (arXiv→CrossRef→SemanticScholar→LLM)
#            Step8 Accept 확률 정량 평가 + Aims/Scope 적합도 + 데이터 일관성 검증
# v6.2 추가: Humanize KR v1.6.1 업데이트: 신규 패턴 9건(C-11/C-12/D-7/E-5/E-6/
#            F-4/G-3/H-3/I-4) + KatFish·LREAD 기반 정량 지표 8개 + Fast/Strict 모드
# v6.3 추가: SciencePlots/cnsplots 통합: Step6 저널별 matplotlib 스타일 자동 적용
#            AutoSurvey2 4단계 문헌 수집 강화: Step1 섹션별 retrieval-guided 계획
#            OUTLINEFORGE 계층 아웃라인: Step5 본문 작성 전 H1/H2/H3 선행 승인
# v6.4 추가: Humanize EN v1.0: 영문 논문 AI 탐지 방지 시스템
#            출처: github.com/Aboudjem/humanizer-skill (30패턴+perplexity/burstiness과학)
#            학술논문 특화 패턴 추가 + Step5 실시간 적용 + Step7 pre-submission 점검
#            MODEL ROUTING 섹션 제거: Cowork 단일모델 환경 반영 (2026-05-29)
# v6.5 추가: CiteCheck Layer 0: Step7 자동 인용 감사 (color4-alt/CiteCheck CLI 통합)
#            Humanize EN v2.0: Writing Quality Check 4종 추가
#            (em dash ≤3 / throat-clearing opener / synonym cycling / 구조 패턴)
#            Step2 저널 선정 우선순위: ACS→RSC→Elsevier→Springer Nature, MDPI 최소화
# v6.6 추가: Humanize EN v3.0: 2026 탐지 문헌 반영 (미묘·비탐지 방향 집중)
#   출처: AIScientists-Dev/academic-humanizer + harshaneel/humanize (50+ 문헌, ~2026-04)
#   핵심전환: 현대 학습형 탐지기는 perplexity가 아닌 RLHF·instruction-tuning 흔적을 잡음
#     → [Lever9] RLHF 보이스 제거 (EN-S1-D 신설): 최고 레버리지
#     → Claim↔Evidence 동사 보정 (데이터보다 강한 동사 금지)
#     → 학술 보이스 보호 목록 (과잉교정으로 엄밀성 훼손 방지 가드레일)
#     → 미수록 AI 텔 4종 (In recent years 오프너/구문텔/분사구 꼬리/필러전환)
#   정직한 전제: 순수 규칙은 학습형 분류기 완전무력화 불가 → 목표=리뷰어 자연스러움+품질
# v6.7 추가: IEEE 저널 티어1 격상 (ACS·RSC와 동급, 서열 없음)
#            Step2 티어 구조 재편 + IEEE 선택 가이드(TIM/Sens.J./TNS/TGRS/TNNLS/JBHI)
#            IEEE Figure 규격(3.5in/7.16in·(a)(b)(c)·DPI) + IEEEtran LaTeX 구조
#            IEEE 제출 패키지(Index Terms/ORCID/Biography) + 인용형식 검증
#            ※ IEEE Access는 메가저널: 티어1 제외, MDPI 준하는 조건부
# v6.8 추가: SELFCITE-AUDIT: ku_publications.json 무결성 감사 (필수)
#   계기: 2026-07-19 감사서 허구 DOI 13건 적발(타인 논문 연결/미등록)
#   verified 필드 없으면 self-cite 금지 · under_review 논문 인용 절대금지
#   트리거 3종: Step1 진입 시 / DB 추가 시 / 분기 1회 전수
#   CrossRef 저자 대조(Kang 포함 여부)로 판정 · 허구 1건도 SmartPause
# v6.8.1 추가: 배포 검증서 발견한 2개 함정 방어 (2026-07-19)
#   ① CDN 캐시: raw.githubusercontent 구버전 반환 (v6.8.2에서 API 전환으로 대체됨)
#   ② 경로 불일치: DB 정본은 pipeline/metaclaw/ 고정, 루트 사본 읽지 말 것
#      (루트에만 업데이트해 허구 DOI가 live로 남은 실제 사고 반영)
# v6.8.2 개정: raw.githubusercontent 사용 금지 → GitHub API contents 엔드포인트
#   v6.8.1의 ?t=[난수] 캐시우회가 실제로 작동하지 않음을 실측 확인(2026-07-19)
#   raw는 쿼리 변경·대기에도 구버전 반환, 동시각 API는 최신 반환
#   → 정본 로드·존재확인은 contents / git-trees API로 일원화
# v6.9 추가: AI-DISCLOSURE: AI 사용 공시 시스템 (필수, 투고 차단 리스크 해소)
#   배경: 2026-08-02~ Claude 전 제품 생성텍스트에 워터마크 삽입(EU AI Act 50조)
#         + 주요 출판사 전부 AI 사용 공시 의무화 → 파이프라인에 공시 기능 부재였음
#   핵심: 공시가 방패다. 공시되면 마크 검출은 진술과 일치하는 정상 상태.
#         ⛔ 워터마크 제거·회피 처리는 수행하지 않는다(무의미하며 은폐 정황)
#   출판사별 공시 위치·양식 5종 + 진실성 원칙(축소기재 금지)
#   Step2 요건감지 → Step6 문안생성 → GATE7 누락검증
#   Figure AI 정책 3분류: 데이터그림 허용 / 원자료 금지 / GA 범용genAI 금지
# v7.0 추가: 다각도 감사로 발견한 3개 갭 해소 (2026-08-15)
#   ① [STEP R] 리비전 트랙 신설: 파이프라인이 신규논문 전용이었음.
#      Ku 활성 프로젝트 절반이 리비전인데 워크플로우 부재.
#      R0 코멘트해체 → R1 전략 → R2 Response → R3 revblue → R4 GATE R → R5 제출
#      메모리에만 있던 확립 규칙(별도폴더·Response/Changes·0070C0·ML방어우선) 이식
#   ② Step7 Layer 4 철회 검증: CrossRef updated-by(무료). 철회 인용 0건 GATE 조건
#   ③ Step3 방법론 레지스트리: AL·GNINA·TSFM대조군·DFT보고항목 기본값 명시
# v7.1 추가: (2026-09-19) GitHub 조사 기반 3종
#   ① Humanize EN v4.0: matsuikentaro1/humanizer_academic v1.4.0 이식
#      EN-AC-1~6(LLM어휘·압축표현·환언반복·무내용평가문·장식부사·서식)
#      ★EN-AC-GUARD G-1~G-4 과잉교정 방지 = 교정이 글을 망치는 것 차단
#      근거가 실측: Matsui 2025 Perspect Med Educ(PubMed 어휘변화 정량)
#   ② EN-SCORE: Aboudjem CLI 0~100 결정론 점수로 주관 Low/Med/High 대체
#      Step7 임계 ≤40. 단 GUARD 미통과 시 점수 무관 불통과
#   ③ REPRO-AUDIT: Step4 계산 재현성 5축 감사(referee2/code-review 기반)
#      chelator2 하드코딩상수·원고수치 불일치 재발 방지, GATE4 조건 편입
```
