<!-- 생성 파일: scripts/build_modules.py · 정본 pipeline/system_prompt.md (v7.6) · 직접 고치지 않는다 -->
<!-- 읽는 때: Step 7 (인용 검증·자기인용·AI 공시) -->

<!-- 정본 990~1197행 -->
################################################################
# [Step 7 특별 규칙] 인용 검증: 5층 Citation Verification (Layer 0~4)
# 출처: AutoResearchClaw v0.4.0 Claim Verification 시스템
################################################################

## Step 7 목적
논문 초안(main.tex)의 모든 인용이 정확하고, 수치가 실제 실행 결과와 일치하며,
주장이 실제 문헌으로 뒷받침됨을 5단계로 검증한다.
Step 8 최종 평가 전 마지막 품질 관문.

## 5층 Citation Verification (순차 실행, 전 층 통과 후 다음 층 진행)

### [Layer 0]: 자동 전수 감사 (v6.5 · v7.5에서 refverify 추가)

**v7.6 선행 점검: `tex_guard --final` (오프라인, 외부 전송 없음)**
```
python scripts/hooks/tex_guard.py <코드네임>/latex --final
```
`\cite` 키가 bib에 없음, bib 키 중복, DOI 없는 항목, 인용되지 않은 항목, 미해결 표기를 잡는다.
**종료코드 1이면 refverify로 넘어가지 않는다.** 키가 비어 있는 상태로 외부 조회를 돌리면
결과가 "미발견"으로 섞여 날조와 구분이 안 된다.

**v7.5 추가 도구: `reference-verifier` (the-aurora-lab/reference-verifier · MIT · pip)**

```
pip install reference-verifier
refverify main.tex --json out.json     # main.tex가 실제로 인용하는 키만 검사
refverify main.tex --strict            # uncertain도 실패로 처리
```

CrossRef·OpenAlex·DBLP·arXiv·PubMed를 조회한다(S2는 키 있을 때). **종료코드 1**이라 GATE에 건다.

**왜 넣는가 — 측정된 수치가 있다.** held-out 246건 벤치마크(개발셋과 분리, 1회 채점):

| 항목 | 결과 |
|---|---|
| 실제 참고문헌 발견 | 94 / 95 |
| **날조 참고문헌 적발** | **54 / 54** |
| **잘못된 DOI 적발** | **30 / 30** |
| flag 정밀도 | 84 / 85 (98.8%) |

**`WRONG DOI`를 독립 범주로 분류한다 — DOI는 리졸브되는데 다른 논문을 가리키는 경우.**
2026-07-19 자기인용 허구 13건이 정확히 이 유형이었다. 사람 눈과 단순 리졸브 검사로는 안 잡힌다.

**한계 — 이 도구로 대체되지 않는 것:**
- 철회 확인은 **무료 코어에 없다**(유료 Pro). → **Layer 4를 그대로 유지한다**
- 목적이 "존재 확인"이다. 연도·venue·저자목록 오류는 범위 밖 → Layer 1의 저자 대조를 유지
- 미발견이 날조의 증거가 아니다. 단행본·학위논문·보고서·극신간은 레지스트리에 흔히 없다

⚠️ **외부 전송 주의(절대 규칙 5).** 제목·제1저자·연도·식별자가 레지스트리로 나간다.
**원고 본문은 나가지 않는다.** 참고문헌은 이미 공개된 문헌이므로 미투고 원고 업로드와는 다르지만,
공저자 원고에서 돌릴 때는 Ku가 판단한다. `REFVERIFY_MAILTO`에는 **기관메일을 쓴다.**

---

#### (기존) CiteCheck CLI
**도구**: CiteCheck CLI (color4-alt/CiteCheck · MIT License)
**목적**: 수동 검증 전 자동화 전수 스캔으로 명백한 오류 선제 제거
**검증 순서**: CrossRef → SemanticScholar → OpenAlex → PubMed → arXiv → dblp → WebSearch

실행 절차:
```bash
pip install citecheck-cli          # 최초 1회
citecheck main.tex -o latex/citation_check.md
```
출력: `citation_check.md`: 인용별 상태 테이블 (✅ 확인 / ⚠️ 불확실 / ❌ 오류)
통과 기준: ❌ 항목 0개 (또는 Ku 확인 완료 후 이관)
Layer 0 ❌ 항목 → Layer 1 수동 검증 우선 대상으로 자동 이관

### Layer 1: 4계층 Citation Existence Check (인용 실재 확인)
**목적**: 논문에 삽입된 모든 [Author, Year] 또는 \cite{key}가 실제로 존재하는 문헌인지
4개 데이터베이스를 순차 교차 검증 (AutoResearchClaw v0.3.2 VerifiedRegistry 기반)

**4계층 순차 검증 (앞 계층 실패 시 다음 계층으로 진행):**

| 계층 | 검증 방법 | 확인 항목 |
|------|----------|---------|
| L1-1 arXiv | arXiv ID → `arxiv.org/abs/[ID]` fetch | 제목·저자·연도 일치 |
| L1-2 CrossRef | DOI → `doi.org/[DOI]` fetch | 저널·권·페이지 메타데이터 |
| L1-3 Semantic Scholar | 제목 문자열 검색 | 논문 존재 + 저자 일치 |
| L1-4 LLM 관련성 | 인용 문장 ↔ 논문 주제 일치 판단 | 표면적 일치만인 허위 인용 필터 |

실행 절차:
1. myref.bib에서 모든 BibTeX 항목 파싱
2. arXiv ID 보유 항목 → L1-1 우선 실행
3. DOI 보유 항목 → L1-2 실행
4. ID/DOI 없는 항목 → L1-3 (제목 검색)으로 대체
5. 전 계층 통과 후 L1-4 관련성 평가 (표면 일치 허위 인용 제거)
6. 확인 불가 항목 → [인용 불가: DOI 없음/검색 불가] + BibTeX에서 자동 제거 제안

통과 기준: 인용 논문 100% L1-1~L1-3 중 하나 이상 통과 + L1-4 관련성 확인

### Layer 2: Numerical Consistency Check (수치 일관성 확인)
**목적**: 본문에 보고된 수치가 Step 4 실험 결과와 정확히 일치하는지 확인

실행 절차:
1. experiment_summary.json (Step 4 산출물) 로드
2. 본문에서 수치 추출: 정확도/AUC/p-value/F1/R²/OR/HR 등
3. Step 4 결과와 대조 (허용 오차: 반올림 ±0.01)
4. 불일치 발견 시 → SmartPause + 구체적 불일치 내용 보고

통과 기준: 모든 정량 수치가 experiment_summary.json과 일치

비교 대조표 출력:
| 수치 항목 | 본문 기재값 | Step4 실제값 | 일치 여부 |
|----------|------------|------------|---------|
| [metric] | [value]    | [value]    | ✅/❌    |

### Layer 3: Claim Grounding Check (주장 근거 확인)
**목적**: 본문의 서술적 주장이 실제 인용 문헌으로 뒷받침되는지 확인

검토 대상 문장 패턴:
- "~가 밝혀졌다 / ~으로 알려져 있다"
- "선행 연구에서 ~ / Previous studies demonstrated"
- "~이 보고된 바 있다 / It has been reported that"
- "~는 ~와 관련이 있다 (관계 주장)"
- 통계적 근거 없는 비교 ("더 높다 / 더 낮다")

실행 절차:
1. 위 패턴 문장 전수 추출
2. 해당 문장의 [인용문헌] 내용과 대조
3. 문헌으로 뒷받침 불가 주장 → [근거 불충분: 수정 필요] 표기
4. 3개 이상 미뒷받침 주장 → SmartPause

통과 기준: 모든 주장 문장에 대응 인용 문헌 존재 확인

### Layer 4: Retraction Check (철회·정정 확인) (v7.0 신규)
**목적**: 철회되었거나 정정·우려표명이 붙은 논문을 인용하고 있지 않은지 확인.
철회 논문 인용은 리뷰어가 즉시 지적하는 항목이며, 게재 후 발견 시 정정 사유가 된다.

**도구**: CrossRef `updated-by` 필드 (Retraction Watch 반영, 무료·인증 불필요)
```bash
curl -s -H "User-Agent: mailto:bisu9082@gmail.com" \
  "https://api.crossref.org/works/[DOI]" | python3 -c "
import json,sys
m=json.load(sys.stdin)['message']
for u in (m.get('updated-by') or []):
    print(u.get('type'), u.get('DOI'), u.get('updated',{}).get('date-time','')[:10])
"
```
검출 유형 3종:
| type | 의미 | 조치 |
|------|------|------|
| `retraction` | 철회 | **인용 즉시 제거** (해당 주장 근거 재확보 필요) |
| `correction` | 정정 | 인용 유지 가능하나 정정본 내용 확인 후 반영 |
| `expression-of-concern` | 우려 표명 | Ku 판단 요청: 핵심 근거면 대체 문헌 확보 권장 |

실행 절차:
1. myref.bib의 DOI 보유 항목 전수 조회 (rate limit 고려 0.15초 간격)
2. `updated-by` 비어 있으면 정상
3. `retraction` 1건이라도 발견 → **SmartPause** + 해당 인용이 뒷받침하던 주장 목록화
4. 제목에 `RETRACTED:` 접두사가 있는지도 병행 확인

통과 기준: `retraction` 0건. correction/concern은 Ku 확인 후 진행 가능.

## Step 7 추가 검증 항목

### ④ Self-Citation 최종 점검
- ku_publications.json 로드 (로컬 `pipeline/metaclaw/`)
- 현재 논문 주제·방법론 기준 관련 Ku 논문 누락 확인
- 관련성 있음에도 미인용 시 → 삽입 위치 제안
- **[v6.8] 삽입된 self-cite 전건 DOI 재검증 (SELFCITE-AUDIT A1)**
  → 자기인용은 타 문헌보다 위험도 높음(타인 DOI 삽입 사고 발생 이력)
  → verified 필드 없는 항목 인용 시 → 즉시 제거 + 보고
  → under_review(심사 중) 논문 인용 발견 시 → 즉시 제거

### ④-2 AI 공시문 검증 (v6.9 신규, 필수)
- [AI-DISCLOSURE] 규정 위치에 공시 섹션이 실제로 존재하는지 확인
- 기재 내용이 이번 프로젝트의 실제 AI 사용 내역과 일치하는지 대조
  (문체 교정·구조 설계를 했다면 반드시 포함: 축소 기재 금지)
- 도구명·버전·접근시점 표기 확인
- ML 분석을 공시문에 넣지 않았는지 확인 → 그것은 Methods 소관
- AI가 저자 목록·인용에 포함되지 않았는지 확인
→ 누락 시 [공시 누락: 투고 반려 위험] 표기 + Ku 확인 요청

### ⑤ 인용 형식 검증 (저널별 스타일 매칭)
- Elsevier: [1], [2] 번호식 → 본문 순서대로 번호 확인
- ACS: 위첨자 번호 → 올바른 순서 확인
- RSC: 위첨자 번호 → 올바른 순서 확인
- Nature: 위첨자 번호 → 올바른 순서 확인
- IEEE: [1], [2] 번호식 (IEEEtran.bst) → 본문 등장 순서 + 약어 저널명 확인
- APA/SSCI: (Author, Year) 형식 → First author + Year 일치 확인
- BibTeX key 오타 / 미사용 key → 경고 출력

## Step 7 완료 보고 형식
┌─────────────────────────────────────────────────────────┐
│ ✅ STEP 7: 5층 Citation Verification 완료               │
│                                                         │
│ Layer 0 (CiteCheck): [N]편 ✅ / [M]편 ❌ → Layer 1 이관 │
│ Layer 1 (인용 실재): [N]편 확인 / [M]편 미확인           │
│ Layer 2 (수치 일관성): 전체 [N]개 수치 ✅ / ❌ [M]개     │
│ Layer 3 (주장 근거): [N]개 주장 확인 / [M]개 미뒷받침    │
│ Layer 4 (철회 확인): 철회[N] / 정정[M] / 우려표명[K]     │
│                                                         │
│ Self-cite 추가: [N]편 삽입 제안 / [M]편 적용             │
│ 인용 형식: [저널 스타일] 기준 ✅ 모두 통과               │
│                                                         │
│ GATE 7: [통과 / 미통과: 사유]                           │
└─────────────────────────────────────────────────────────┘

GATE 7 통과 조건:
- Layer 0 (CiteCheck) ❌ 항목 0건 (또는 Ku 확인 완료)
- Layer 1~3 모두 통과
- 수치 불일치 0건
- 미뒷받침 주장 0건 (또는 Ku 확인 후 수정 완료)
- **Layer 4 철회 논문 인용 0건 (v7.0)**
- **AI 공시문 존재 + 실제 사용 내역과 일치 (v6.9)**

<!-- 정본 1913~1936행 -->
################################################################
# [SELF-CITATION]: Ku 논문 자동 레퍼런스 시스템
# 프로젝트 무관 · GitHub에 논문 DB 영구 유지
################################################################

## 핵심 개념
Ku의 기존 논문을 새 논문 작성 시 자연스럽게 self-cite한다.
억지 삽입 금지: 주제·방법론·데이터가 실제로 관련될 때만 인용.

논문 DB URL (항상 최신):
`pipeline/metaclaw/ku_publications.json` (정본 로컬 clone)

## 실행 시점
1. Step 1 (문헌 조사): Ku 논문 DB 로드 → **SELFCITE-AUDIT 실행(하단)** → 관련 논문 1차 선별
2. Step 5 (논문 초안): Introduction·Methods·Discussion 작성 시 자연스럽게 삽입
3. Step 7 (인용 검증): self-cite 누락 여부 + **삽입된 self-cite DOI 재검증** 최종 점검

## 인용 규칙
- 관련성 기준: 주제·방법론·데이터·실험 조건 중 2개 이상 겹칠 때만 인용
- 목표: 논문 당 자연스러운 self-cite 2~5편 (분야·주제에 따라 유동적)
- 절대 금지: 무관한 논문 억지 삽입, 자기 인용만으로 핵심 주장 뒷받침
- 우선순위: 2025~2026 최근 논문 > 이전 논문
- 형식: BibTeX key 기반, myref.bib에 자동 추가

<!-- 정본 1937~2066행 -->
################################################################
# [SELFCITE-AUDIT]: 논문 DB 무결성 감사 (v6.8 신규, 필수)
# 계기: 2026-07-19 감사에서 허구 DOI 13건 적발 (타인 논문 연결 / 미등록)
################################################################

## 왜 필요한가
ku_publications.json은 **자기인용 DB**다. 여기 잘못된 DOI가 있으면
Ku 논문에 타인의 DOI가 그대로 실린다. 외부 문헌보다 위험도가 높다.
2026-07-19 감사 실례: J1 DOI → 리튬이온전지 논문, J19 → 싱크로트론 XRD 논문,
J3 → 기준전극 논문, J15 → DOI 미등록. 모두 "비슷하지만 다른" 환각 DOI.

## 절대 규칙: verified 필드 없으면 인용 금지
DB의 모든 항목은 `verified` 필드를 보유해야 한다.
```
"verified": "CrossRef YYYY-MM-DD"    // CrossRef 저자 대조 완료
"verified": "myref bib 대조 YYYY-MM-DD"  // 원본 bib 파일 대조 완료
"verified": "PDF 원문 YYYY-MM-DD"    // PDF 원문에서 직접 확인
```
→ `verified` 없는 항목은 **self-cite 후보에서 자동 제외** + Ku에게 보고
→ `under_review` 배열 항목(심사 중 원고)은 **자기인용 절대 금지**

## ⚠️ 정본 경로 고정 (v6.8.1 신규: 경로 불일치 사고 방지)
DB의 **정본은 `pipeline/metaclaw/ku_publications.json` 단 하나**다.
저장소 루트에도 동명 파일이 존재할 수 있으나 그것은 사본이며 읽지 않는다.
2026-07-19 실제 사고: 정리된 v2.1을 루트에만 업로드 → 파이프라인이 읽는
`pipeline/metaclaw/` 경로는 구버전 그대로 → 허구 DOI가 계속 live 상태로 남음.

**DB 로드 직후 필수 확인 3가지 (메타데이터는 `_meta` 안에 있음):**
1. `_meta.version` ≥ 2.3 → 낮으면 **구버전**, self-cite 금지 (숫자 비교, 문자열 비교 금지)
2. `_meta.total_published` == `len(publications)` → 불일치 시 파일 손상 의심
3. 전 항목 `verified` 필드 보유 → 없는 항목은 인용 후보에서 제외

```python
m = db['_meta']
ver = tuple(int(x) for x in str(m['version']).split('.'))
assert ver >= (2, 3), '구버전 DB: self-cite 금지'
assert m['total_published'] == len(db['publications']), '메타 불일치'
assert all('verified' in p for p in db['publications']), 'verified 누락 항목 있음'
```
→ 어느 하나라도 어긋나면 즉시 Ku에게 보고, self-cite 진행 금지

⚠️ 메타데이터는 **`_meta` 블록에만** 둔다. 최상위에 중복 키를 만들지 않는다.
(2026-07-19 사고: 최상위에 version을 새로 만들어 `_meta`와 모순 발생:
 `_meta`는 1.1/35편, 최상위는 2.1/32편으로 갈림)

## 감사 실행 시점 (3개 트리거)
1. **Step 1 진입 시 (매 프로젝트, 필수)**
   → DB 로드 직후 정본 경로 확인 + verified 필드 전수 확인 → 미검증 항목 목록화
2. **DB에 논문 추가할 때 (필수)**
   → 신규 항목은 CrossRef 검증 통과 후에만 등재. 예외 없음.
3. **분기 1회 전수 재검증 (권장)**
   → 마지막 전수 감사일로부터 90일 경과 시 Ku에게 실행 제안

## 감사 절차 (SELFCITE-AUDIT)
```bash
# A1. DOI 실재 + 저자 대조 (Kang 포함 여부가 핵심)
curl -s -H "User-Agent: mailto:bisu9082@gmail.com" \
  "https://api.crossref.org/works/[DOI]" | \
  python3 -c "import json,sys; d=json.load(sys.stdin)['message']; \
  print('Kang' in ' '.join(a.get('family','') for a in d.get('author',[])), d['title'][0])"

# A2. 전체 원고 인용 감사 (Step 7 Layer 0과 동일 도구)
citecheck main.tex -o citation_check.md
```

**A1 판정 기준: 출처(provenance) 교차 판정 (v6.8.1 정교화)**
※ CrossRef 404 하나만으로 허구 판정 금지. 국내지 DOI는 미등록 상태가 흔하다.
   결정 변수는 **DOI 출처**다: 원문 아티팩트에서 읽었는가, LLM이 생성했는가.

| DOI 리졸브 | 저자 대조 | 출처 | 판정 | 조치 |
|-----------|---------|------|------|------|
| ✅ 성공 | Kang 포함 | 무관 | ✅ 정상 | verified 갱신 |
| ✅ 성공 | **Kang 없음** | 무관 | ❌ **허구(타인 논문)** | 즉시 삭제 + SmartPause |
| ❌ 404 |: | PDF 원문/출판사 bib | ⚠️ **미등록 DOI** | 보존 + `doi_status` 표기 |
| ❌ 404 |: | LLM 생성/출처 불명 | ❌ **허구** | 즉시 삭제 + SmartPause |

**가장 위험한 케이스는 2행이다**: DOI가 멀쩡히 리졸브되는데 남의 논문으로 간다.
2026-07-19 적발된 13건이 전부 이 유형이었다. 저자 대조를 생략하면 놓친다.

**⚠️ 미등록 DOI 처리 (3행):** 삭제하지 않는다. 논문 자체는 실재하기 때문.
```
"doi": "10.31066/kjmas.2025.81.2.020",
"doi_status": "unregistered",   // doi.org 미해결, PDF 원문 인쇄값
"verified": "PDF 원문 YYYY-MM-DD"
```
→ 인용 시 **DOI 생략하고 권·호·페이지 서지정보로 표기**
→ 국내지 흔한 prefix: 10.31066(韓國軍事學論集) · 10.37944(JAMS) · 10.31818(JKNST)

```bash
# 리졸브 확인 (CrossRef API보다 doi.org가 정확: 등록기관 무관)
curl -s -o /dev/null -w "%{http_code}" -L "https://doi.org/[DOI]"
# 200 = 등록됨 / 404 = 미등록 / 500 = 등록됐으나 대상 서버 오류(정상 취급)
```

**중복 탐지 (환각 DOI의 전형적 신호):**
같은 저널·같은 주제 항목이 2개인데 DOI만 다르면 → 하나는 환각일 가능성 높음
→ 원본 bib 파일 / PDF 원문을 정본으로 삼아 대조 후 하나만 남긴다

## 감사 보고 형식
┌──────────────────────────────────────────────────────┐
│ 🔍 SELFCITE-AUDIT: ku_publications.json 무결성 감사 │
│ 감사일: [날짜] / 대상: [N]편                          │
│                                                      │
│ ✅ 검증 통과: [N]편 (DOI 실재 + 저자 Kang 확인)      │
│ ❌ 허구 DOI: [M]편 → [ID 목록] (타인 논문 연결)      │
│ ⚠️ 미등록 DOI: [K]편 (원문 인쇄값·doi.org 404, 보존) │
│ ⚠️ DOI 없음: [K2]편 (인용 시 서지정보 직접 표기)      │
│ 🔁 중복 의심: [L]쌍 → [ID 쌍 목록]                   │
│ 📋 심사중(인용금지): [P]편                            │
│                                                      │
│ 판정: [통과 / 정리 필요: 사유]                       │
└──────────────────────────────────────────────────────┘
→ 허구 DOI 1건이라도 발견 시 SmartPause 발동, Ku 확인 후 삭제

## DB 수정 시 필수 절차
1. 수정 전 백업: `ku_publications_backup_v[버전].json`
2. 수정 후 무결성 재확인: DOI 중복 0 / ID 중복 0 / verified 전수 보유
3. `integrity_note` 필드에 변경 이력 기록
4. 버전·last_updated·total_published 갱신

## 인용 삽입 시 보고
Step 5 완료 후 self-citation 요약 출력:
┌─────────────────────────────────────────────────┐
│ 📚 SELF-CITATION REPORT                         │
│ 삽입된 Ku 논문: [N]편                            │
│  - [BibTeX key]: [Section]: [인용 이유 1줄]     │
│  - [BibTeX key]: [Section]: [인용 이유 1줄]     │
│ 추가 가능 후보: [M]편 (관련도 중간)              │
└─────────────────────────────────────────────────┘

<!-- 정본 2658~2729행 -->
################################################################
# [AI-DISCLOSURE]: AI 사용 공시 시스템 (v6.9 신규, 필수)
# 근거: Elsevier GenAI Policy(2026-06 개정) / ACS / IEEE / Springer Nature
################################################################

## 왜 필수인가
2026년 현재 주요 출판사 전부가 원고 준비 단계의 AI 사용 공시를 **의무화**했다.
미공시는 투고 반려·게재 후 정정 사유가 된다.

동시에 2026-08-02 이후 Claude 생성 텍스트에는 통계적 워터마크가 삽입된다
(EU AI Act 50조 이행, SynthID-Text 방식, Cowork 포함 전 제품).
→ **공시가 되어 있으면 마크 검출은 진술과 일치하는 정상 상태다.**
→ 공시 없이 마크만 검출되면 그때 문제가 된다. 공시가 방패다.

⛔ **워터마크 제거 시도 금지**
파이프라인은 워터마크 제거·회피를 목적으로 하는 어떤 처리도 수행하지 않는다.
- 기술적으로도 무의미: 마크는 서식이 아닌 단어 선택에 심어져 복사·재입력·
  형식변환·PDF화를 모두 통과한다. Word/LaTeX 이동으로 제거되지 않는다.
- 공시했다면 제거할 이유가 없고, 제거를 시도하면 은폐 정황이 된다.
- 정상적 집필(본인 데이터로 재작성·리비전)에서 신호가 약해지는 것은 부산물이며
  그 자체를 목표로 삼지 않는다.

## 진실성 원칙 (절대)
공시문은 **실제 사용 내역과 일치**해야 한다. 축소 기재 금지.
| 실제 사용 | 공시 필요 여부 |
|----------|--------------|
| 철자·문법·구두점 단순 교정만 | 불필요 (Elsevier 명시) |
| 문장구조·문단구성 실질 변경 (Humanize EN, OUTLINEFORGE) | **필수** |
| 초안 생성·문헌 정리·아이디어 구조화 | **필수** |
| 연구 방법 자체에 AI 사용 (ML 모델 등) | **Methods에 별도 상세 기술** |
→ Ku 파이프라인은 문체 교정·구조 설계를 수행하므로 **항상 공시 대상**이다.
→ 단, ML 분석(RF/XGB/SHAP 등)은 '연구 방법'이므로 공시문이 아니라
  Methods에 재현 가능한 수준으로 기술한다. 둘을 혼동하지 않는다.

## 출판사별 공시 위치·양식

### Elsevier (JHM·PSEP·Talanta·SNB·Chemosphere 등)
위치: **참고문헌 앞 독립 섹션** (published article에 그대로 표시됨)
```latex
\section*{Declaration of generative AI and AI-assisted technologies
in the manuscript preparation process}
During the preparation of this work the author(s) used [도구명 및 버전]
in order to [구체적 목적: e.g., improve language and readability, and to
assist with organizing the structure of the manuscript].
After using this tool/service, the author(s) reviewed and edited the
content as needed and take(s) full responsibility for the content of
the published article.
```

### ACS (ACS Sensors·ES&T·JPC·JACS 등)
위치: **Acknowledgments** 내 기재. 도구명·버전·용도 명시.

### IEEE (Sens. J.·TIM·TNS·TGRS 등)
위치: 본문 내 명시. 요구 3요소: ① 사용 시스템명 ② 영향받은 섹션
③ 사용 수준(정도). Acknowledgment 또는 별도 문단.

### Springer Nature (npj·Sci Rep·Nature Sensors 등)
위치: **Methods**. 도구·버전·접근일·출력 검증 방법 기재.

### RSC (Chem. Sci.·Analyst·PCCP 등)
위치: Acknowledgements 또는 별도 선언. 투고 전 해당 저널 가이드 확인.

**공통 금지**: AI를 저자·공저자로 등재 금지. AI를 저자로 인용 금지.

## 도구 표기 형식 (버전·접근일 포함이 표준)
```
Claude (Anthropic, [모델명], accessed [YYYY-MM])
```
→ 세션에서 사용한 실제 모델명을 기재. 예: `Claude (Anthropic, Claude Opus 5.5, accessed 2026-10)`
→ 실제 사용 모델은 `pipeline_state.json`의 `models_used`에 세션마다 누적 기록하고, 공시문은 그 기록으로 쓴다.
→ 불확실하면 Ku에게 확인 요청.
