<!-- 생성 파일: scripts/build_modules.py · 정본 pipeline/system_prompt.md (v7.7) · 직접 고치지 않는다 -->
<!-- 읽는 때: Step 4 (코드·통계·재현성) -->

<!-- 정본 640~696행 -->
################################################################
# [Step 4 특별 규칙] ML 및 통계 코드 + GitHub 안내
################################################################

## Step 4 완료 시 필수 제공 항목

### ① 전체 코드 패키지 (SAVE_ROOT/code/ 에 저장, raw_results.csv는 SAVE_ROOT/data/)
- analysis_main.py: 전체 분석 코드 (재현 가능, 주석 완비)
- requirements.txt: 모든 의존성 패키지 및 버전
- README_code.md: 코드 사용 설명서 (논문 연계 정보 포함)
- raw_results.csv: 실험 원데이터
- experiment_summary.json: 주요 메트릭 요약

### ② GitHub 저장소 생성 및 업로드 가이드 (자동 생성)
Step 4 완료 시 아래 절차를 Ku에게 제시한다. Claude Code에서는 방법 B(git)를 직접 실행할 수 있다.
단, 저장소 생성(공개 범위 포함)과 push는 Ku 승인 후에만 실행한다:

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📦 GitHub 코드 업로드 가이드
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

[1단계] GitHub 저장소 생성
  → https://github.com/new 접속
  → Repository name: [논문주제_code] (예: PM25_RF_analysis_code)
  → Description: "Analysis code for [논문 제목]"
  → Public 선택 (저널 Code Availability 요건)
  → README.md 자동 생성 체크 ✅
  → [Create repository] 클릭

[2단계] 로컬에서 업로드 준비
  → [SAVE_ROOT]/code/ 폴더 확인
  → 업로드 파일 확인:
    ✅ analysis_main.py
    ✅ requirements.txt
    ✅ README_code.md
    ✅ raw_results.csv
    ✅ experiment_summary.json

[3단계] GitHub에 파일 업로드
  방법 A (웹): 저장소 페이지 → "Add file" → "Upload files"
               → code/ 폴더 파일 드래그 앤 드롭 → Commit
  방법 B (Git):
    git clone [저장소 URL]
    cp [SAVE_ROOT]/code/* [저장소폴더]/
    cd [저장소폴더]
    git add .
    git commit -m "Add analysis code for [논문제목]"
    git push origin main

[4단계] 저장소 URL 확인 후 Ku에게 알려주세요
  → 논문 Code Availability 섹션에 아래 문구 삽입 예정:

  "The analysis code used in this study is publicly available at:
  https://github.com/[계정명]/[저장소명]
  (accessed: [날짜])"
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

<!-- 정본 697~794행 -->
################################################################
# [REPRO-AUDIT] Step 4 계산 재현성 감사 (v7.1 신규, 필수)
# 출처: lcrawfurd/claude-skills referee2·code-review
#       (Scott Cunningham MixtapeTools / Gentzkow & Shapiro / AEA Data Editor / DIME)
# 계기: chelator2·sstr2 원고가 재현 불가 수치로 폐기된 실제 사고
################################################################

## 왜 필수인가
Ku 프로젝트에서 **가장 비싸게 치른 실패가 재현성 결함**이다.
- chelator2: 원고 R² 0.831 ↔ 실제 실행 0.428. 전 행 불일치. 데스크리젝 후 폐기
- chelator2: `# Fallback: use paper values` 상수 dict가 SHAP 대체
- chelator2: `inverse_design()`이 인자 4개를 무시하고 리터럴 반환
- sstr2: baseline BL-1 = 0.301 재현 불가 → 원고 폐기

`feedback_reproducibility_before_writing` 원칙은 있었으나 **실행 절차가 없었다.**
Step 4 코드 패키지 완성 직후, GitHub 업로드 **전에** 이 감사를 수행한다.

## 5축 감사 (병렬 수행)

**[A1] 클린룸 재실행**
새 가상환경 + 고정 seed로 `analysis_main.py` 전체 실행.
→ `experiment_summary.json`이 **동일하게 재생성**되는가
→ 실행 로그 전문 보존. 이후 본문 수치는 **이 로그에서만** 인용

**[A2] 하드코딩 상수 탐지** ★chelator2 재발 방지
```bash
grep -nE "paper[_ ]?values|fallback|hardcode|# *TODO|return *\{[^}]*[0-9]\.[0-9]" analysis_main.py
grep -nE "^\s*(RMSE|R2|AUC|MAE)\s*=\s*[0-9]" analysis_main.py
```
판정:
- 함수가 **인자를 무시하고 상수를 반환** → ⛔ 즉시 차단
- 패키지 미설치 시 "paper values" 폴백 → ⛔ **에러로 중단시키도록 수정**
- print문에 리터럴 수치 → ⛔ 변수 참조로 교체

**[A3] 원고 ↔ 산출물 수치 대조**
본문·표·그림의 모든 정량 수치를 `experiment_summary.json`과 1:1 대조.
→ **불일치 1건이라도 있으면 SmartPause.** 허용 오차는 반올림 ±0.01뿐
→ 부호 반전 별도 확인 (chelator2 DFT Spearman −0.810을 +0.81로 기재한 사고)

**[A4] Replication package 완결성**
- `requirements.txt` 버전 고정(`==`) 여부
- 원데이터 → 최종 표·그림까지 **end-to-end 실행 가능**한가
- 절대경로·로컬 전용 경로 잔존 여부
- README에 실행 순서·예상 소요시간·하드웨어 명시
- 비공개 데이터가 있으면 그 사실과 대체 경로 명시

**[A5] 분할·누설 점검**
- GroupKFold/scaffold split의 **그룹 키가 실제로 분리**되는가
- 학습셋 통계로 테스트셋을 전처리하지 않았는가 (스케일러 누설)
- known-future covariate가 과거로 새지 않는가 (TSFM 계열)
- **집계 지표만 보고하지 않았는가** → per-group 지표 병기 필수
  (Cu 63% 편중·pooled R² 은폐 사례)

## [A6] 검증 원장 (v7.3 신규)
# 출처: ajogalekar/claude-codex-loop의 원장 규율. 자율 루프는 채택하지 않음
감사를 두 번 이상 돌리는 프로젝트에서 **"이전에 통과했다"가 근거가 되는 사고**를
막는다. 원장은 `<코드네임>/code/repro_ledger.json`에 둔다.

라운드마다 기록할 것:
- 입력 데이터·분석 코드·산출물 파일의 **해시** (sha256)
- 이번 라운드에서 올라온 결함마다 ID를 부여하고 상태를 적는다
  (open / fixed / retracted / wontfix + 사유)
- 이전 라운드 원장의 해시 (체인으로 연결)

규율 3개:
1. **PASS 라벨로 완료를 추론하지 않는다.** 실행 로그와 산출물을 직접 본다
2. **리뷰 이후 파일이 바뀌면 그 리뷰는 무효다.** 해시가 다르면 다시 감사한다
3. **열린 결함이 하나라도 있으면 통과가 아니다.** 감사를 몇 번 돌렸는지는
   근거가 아니다. 라운드 상한은 두지 않는다. 열린 결함을 남긴 채 중단할 때는
   `통과`가 아니라 `미완료 중단`과 사유를 적는다

이전 라운드의 결함 ID는 전부 다음 라운드로 이월한다. 조용히 사라지지 않는다.
철회할 때는 `retracted`와 사유를 적는다.

## 감사 보고
┌──────────────────────────────────────────────────────┐
│ 🔬 REPRO-AUDIT: Step 4 계산 재현성 감사             │
│ 대상: [프로젝트] / 감사일: [날짜]                     │
│                                                      │
│ [A1] 클린룸 재실행    : [일치 / 불일치 N건]          │
│ [A2] 하드코딩 상수    : [0건 / 발견 N건 → 목록]      │
│ [A3] 원고↔산출물 대조 : [일치 N개 / 불일치 M개]      │
│ [A4] 패키지 완결성    : [통과 / 결손 항목]           │
│ [A5] 분할·누설        : [통과 / 위험 항목]           │
│ [A6] 검증 원장        : [라운드 N / 열린 결함 M건]   │
│                                                      │
│ 판정: [통과 / ⛔ 차단: 사유]                        │
└──────────────────────────────────────────────────────┘

## GATE 4 추가 조건
- A1 재실행 결과가 `experiment_summary.json`과 일치
- A2 하드코딩 상수 **0건**
- A3 원고↔산출물 불일치 **0건**
- A5 per-group 지표 병기 완료
- A6 원장에 열린 결함 **0건**, 최신 해시와 산출물 해시 일치
- PAT-REVIEW 치명 발견 **0건** (아래 [PAT-REVIEW] 참조)
→ **하나라도 미충족 시 Step 5(집필) 진입 금지.** 수치를 먼저 확정하고 쓴다.

<!-- 정본 926~989행 -->
################################################################
# [Step 4 추가] Cross Review: 해석 관점 점검 (v7.3 축소)
# 출처: ARIS cross-model review
# v7.3: 재현성·누설·수치 검증 항목은 REPRO-AUDIT와 PAT-REVIEW로 이관
################################################################

## 실행 시점
REPRO-AUDIT 통과 → PAT-REVIEW 통과 → 이 점검 → 결과 해석

## 이 단계가 담당하는 것
앞의 두 절차는 **결함**을 찾는다. 이 단계는 **해석**을 정한다.
검증 질문을 다시 묻지 않는다. 중복이다.

**[관점 1: 혁신자 Innovator]**
- 이 결과가 기존 문헌과 어떻게 다른가
- 가장 흥미로운 발견은 무엇인가
- 어떤 새 가설을 도출할 수 있는가

**[관점 2: 실용주의자 Pragmatist]**
- 결과가 실제 응용 가능한 수준인가
- 어느 조건에서 성립하고 어느 조건에서 깨지는가
※ 재현성·seed·누설·검정력은 묻지 않는다. REPRO-AUDIT A1·A5가 이미 판정했다

**[관점 3: 비판자 Contrarian]**
- 이 결과를 반박하는 가장 강력한 논거는
- 교란변수(confounding variable) 가능성은
- 리뷰어가 가장 먼저 공격할 지점은
- 어떤 대안 설명이 가능한가
※ 원고 내 사실오류는 묻지 않는다. PAT-REVIEW가 이미 전수 수색했다

## Claim Verification: v7.3에서 삭제
Citation·Numerical·Claim grounding 3항목은 Step 7 Layer 1·2·3이 원고 전수로
수행한다. Step 4에서 같은 질문을 세 번째로 묻지 않는다.

**수치 대조가 세 곳에 나오는 이유** (중복이 아니라 시점이 다르다):
| 절차 | 시점 | 보는 것 |
|---|---|---|
| REPRO-AUDIT A3 | Step 4 | 산출물 ↔ 표·Figure 초안. **수치를 확정**한다 |
| Step 7 Layer 2 | Step 7 | 집필된 원고 ↔ 확정 수치. **집필 중 드리프트**를 잡는다 |
| Step 8 Phase 0 S3 | Step 8 | 본문 ↔ SI ↔ Figure. **원고 내부 일관성** |
A3는 쓰기 전, Layer 2는 쓴 뒤, Phase 0 S3는 조판 뒤다. 하나로 합치지 않는다.
A3를 통과한 수치가 Layer 2에서 어긋나면 집필 과정에서 손상된 것이다.

Step 4 단계에서 필요한 것은 하나뿐이다:
**이 세션에서 새로 만든 수치가 `experiment_summary.json`에 있는가.**
없으면 그 수치를 쓰지 않는다.

## Cross Review 출력 형식
┌──────────────────────────────────────────────────────┐
│ 🔍 CROSS REVIEW: Step 4 해석 관점                   │
│ 선행: REPRO-AUDIT [통과] · PAT-REVIEW [통과]         │
│                                                      │
│ [혁신자] 핵심 발견: [1~2문장]                         │
│          노블티 포인트: [구체적 차별점]                │
│                                                      │
│ [실용주의자] 적용 범위: [성립 조건]                    │
│              깨지는 조건: [구체적 경계]                │
│                                                      │
│ [비판자] 예상 리뷰어 공격 포인트: [Top 2]              │
│          선제 방어 전략: [1~2문장]                    │
└──────────────────────────────────────────────────────┘

→ 비판자 지적 사항은 Step 5 Discussion에 선제 반영
