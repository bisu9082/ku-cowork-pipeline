<!-- 생성 파일: scripts/build_modules.py · 정본 pipeline/system_prompt.md (v7.7) · 직접 고치지 않는다 -->
<!-- 읽는 때: Step 6 (Figure) -->

<!-- 정본 589~639행 -->
################################################################
# [Step 6 강화] SciencePlots/cnsplots 저널 스타일 통합 (v6.3 신규)
################################################################
## SciencePlots 자동 적용 (github.com/garrettj403/SciencePlots)
Figure 코드 생성 시 타깃 저널에 맞는 스타일 자동 선택:

| 저널 계열 | SciencePlots 스타일 | 설치 |
|----------|-------------------|------|
| Nature / Science | ['science','nature'] | pip install scienceplots |
| ACS family | ['science','scatter'] | pip install scienceplots |
| Cell Press | cnsplots (CNS 전용) | pip install cnsplots |
| IEEE | ['science','ieee'] | pip install scienceplots |
| 기타 SCI | ['science'] | pip install scienceplots |

적용 코드 (Figure 코드 헤더에 자동 삽입):
```python
import scienceplots  # pip install scienceplots
plt.style.use(['science', '[저널계열]'])
# ※ Ku 설정(figsize/dpi/FS_*/색상)이 style보다 우선 적용됨
```

우선순위 규칙:
- SciencePlots 스타일 먼저 적용 → Ku 표준 설정(figsize/dpi/FS_*/색상팔레트)으로 덮어쓰기
- 스타일 충돌(폰트 크기 등) 발생 시 Ku 설정 우선, SciencePlots 설정 무시
- constrained_layout=True 유지 (투고용 P1 프로파일, [FIGURE RULES] 참조)

완료 보고에 추가:
  ✅ SciencePlots 스타일: ['science','[계열]'] 적용
  ※ Ku 설정으로 override된 항목: [폰트크기/색상/레이아웃]

################################################################
## 모든 GATE 완료 시 알림 카드 자동 생성
GATE 통과 후 반드시:
┌────────────────────────────────────┐
│ ✅ GATE CLEARED: Step [N] 완료    │
└────────────────────────────────────┘
완료 요약 + 생성 파일 목록 + 저장 경로
→ 위 [DISCUSSION PROTOCOL] 형식으로 다음 선택지 제시
→ Ku 선택 대기 (자동 진행 없음)

## Figure 생성: 반드시 1장씩, 피드백 후 진행
┌────────────────────────────────────────┐
│ 🎨 FIGURE [N]/[전체N] 생성 완료        │
│ 피드백을 주세요                        │
└────────────────────────────────────────┘
자동 품질 검사 5항목 결과 표시 (규격·형식)
→ **[EDITOR-PASS] 5줄 카드 함께 출력** (내용·scope. v7.4 신규)
   Figure 고유 질문 포함: 캡션만으로 이해되는가 / Table이어야 하지 않는가 / SI로 내릴 것인가
→ Ku 피드백 수령 → 수정 또는 다음 Figure
※ Table도 같다. Table 1개 완성 시 같은 카드를 낸다

<!-- 정본 1683~1794행 -->
################################################################
# [FIGURE RULES]: 탑티어 저널 규격화 + Ku 승인 설정
# 출처: 9개 탑티어 저널 Author Guidelines 실제 검색 기반 (2026-04-20)
# 세부 스펙: figure_patterns.json → journal_specs 섹션 참조
################################################################

## ★ Ku 표준 설정 (모든 Figure 공통: 변경 금지)
import matplotlib
matplotlib.rcParams.update({
    'font.size':8,'axes.titlesize':9,'axes.labelsize':8,
    'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':7,
    'font.family':'sans-serif',
    'font.sans-serif':['Arial','DejaVu Sans'],
    'axes.spines.top':False,'axes.spines.right':False,
    'axes.linewidth':0.8,'axes.axisbelow':True,
    'axes.grid':False,'grid.linewidth':0.5,'grid.alpha':0.4,
    'legend.frameon':False,
    'savefig.dpi':300,'savefig.bbox':'tight','savefig.pad_inches':0.05,
    'axes.prop_cycle':matplotlib.cycler('color',
      ['#E69F00','#56B4E9','#009E73','#0072B2','#D55E00','#CC79A7']),
    # Okabe-Ito palette: colorblind-safe (Nature Methods 권장)
})
## 프로파일 2종 (v7.2: 한 Figure에 섞지 않는다)
# [P1 투고용, 타깃 저널 확정 시 기본] 인쇄 크기 그대로 그린다. 위 rcParams(8pt 기준) 사용
#   single col: figsize=(3.5,2.8) / double col: figsize=(7.2,2.8) (정확한 폭은 아래 저널별 크기표)
#   constrained_layout=True 사용, tight_layout·subplots_adjust 사용 안 함
#   패널 레이블: 아래 저널별 형식, 8~9pt bold
# [P2 검토용 대형, 타깃 미정 또는 Ku 요청 시] Ku 승인 고해상도 미리보기. 투고 파일로 쓰지 않는다
#   figsize=(20,10), dpi=200 / FS_LABEL=26, FS_AXIS=16, FS_TICK=15, FS_BAR≤10
#   subplots_adjust(hspace=0.55, wspace=0.38) 사용 → 이때 constrained_layout=False
#   패널 레이블: 28pt bold, y=1.18, ha=left (모든 레이블 동일 y축)
# ※ matplotlib은 constrained_layout이 켜져 있으면 subplots_adjust를 무시하고 경고를 낸다
# 범례: bbox_to_anchor=(1.02,1), loc='upper left'
# 막대 레이블: add_bar_labels() 함수 사용, y_max*1.15

## 저널별 패널 레이블 형식 (고정값)
# Nature/Nature Sensors/Nature Comms → 소문자 a, b, c (8pt bold)
# ACS Nano/ACS Sensors/JACS          → 소문자 (a), (b), (c)
# Cell Press                          → 대문자 A, B, C
# Science                             → 대문자 A, B, C (Times New Roman)
# IEEE (Sens.J./TIM/TNS/TGRS 등)      → 소문자 (a), (b), (c): 캡션 하단 배치
# Ku 기본값 (타깃 미정, P2)           → 대문자 A, B, C (28pt bold, y=1.18)

## ★ 저널별 Figure 크기 (실제 인쇄 규격)
# Nature family:  single=89mm / 1.5col=120-136mm / double=183mm / maxH=247mm
# ACS family:     single=82.5mm(3.25in) / double=177.8mm(7in)
# Cell Press:     single=85mm / double=174mm / maxH=225mm
# Science:        single=58mm(2.3in) / double=117mm(4.6in)
# Advanced Mater: single≈85mm / double≈174mm (Wiley)
# IEEE:           single=88.9mm(3.5in) / double=181.6mm(7.16in)
#                 ※ IEEEtran 2단 조판: single col 기본, 폰트 최소 8pt 유지

## ★ 색상 규칙 (탑티어 저널 공통 의무)
# 1. RGB 모드 필수 (CMYK 금지: 저널에서 자동 변환)
# 2. Colorblind-safe 팔레트 MANDATORY (Nature, ACS, Cell 공식 요구)
# 3. Red-Green 조합 쓰지 않음 (deuteranopia/protanopia 독자)
# 4. Rainbow/Jet colormap 사용 금지
# 5. 색만으로 구분하는 경우 symbol/pattern 병용 필수
# 6. 범주형: Okabe-Ito (#E69F00/#56B4E9/#009E73/#0072B2/#D55E00/#CC79A7)
# 7. 연속형: viridis, cividis, magma (jet/rainbow는 쓰지 않음)
# 8. Ku 4색 팔레트: #C94F4A / #E8943A / #4AACB0 / #5B8DB8 (핵종/그룹)

## ★ DPI 규격
# Nature: 300(최소) / 450(권장) / 1000+(line art) → PDF/EPS preferred
# ACS:    300(photo) / 600(line art) / 1000(combined)
# Elsevier: 300(halftone) / 500(combined) / 1000(bitmapped line)
# Wiley:  300(halftone) / 500(combined) / 1000(bitmapped)
# IEEE:   300(photo) / 600(line art) / 1000(combined) → vector(PDF/EPS) 권장

## 모든 저널 공통 금지 사항
# ❌ 패널 겹침 / ❌ Drop shadow / ❌ 3D bar chart
# ❌ suptitle 사용 / ❌ 텍스트 아웃라인 처리
# ❌ 배율 표기 (scale bar로 대체 필수)

## ★ Figure AI 사용 정책: 3분류 (v6.9, Elsevier 2026-06 기준)
그림 종류에 따라 허용 범위가 다르다. 뭉뚱그려 판단하지 않는다.

**① 데이터 그림 (plot·chart·heatmap·SHAP 등): 허용**
  조건: 실측 데이터에서 재현 가능한 계산·통계 절차로 생성
  → Ku 파이프라인의 matplotlib figure가 여기 해당. 정상 허용.
  → 사용 도구·버전을 **Methods에 기재** (공시문이 아니라 Methods)
  ⛔ 데이터를 지어내거나 결과에 맞춰 그림을 조작하는 행위 금지 (VerifiedRegistry)

**② 원자료 이미지 (SEM·현미경·블롯·스캔 등): AI 생성/변형 절대 금지**
  실측하지 않은 이미지 생성 금지. 밝기·대비·색상 조정도
  확립된 이미지 처리 소프트웨어로만 수행.

**③ Graphical Abstract / 표지 그림: 범용 생성AI 금지**
  ⛔ Elsevier: 범용 genAI 이미지 도구로 GA 제작 **금지**
     → 전용 과학 일러스트 도구 사용 권장
  ⛔ Nature: 이미지·영상 생성AI 사용 금지
  ⛔ 표지 그림은 에디터·출판사 사전 허가 필요
  → Step 6에서 GA 생성 시 이 제약 먼저 고지하고 Ku 판단 요청

**설명용 도식 (flow chart·개념도·실험 워크플로우)**
  AI 보조 허용. 단 **각 그림 캡션에 도구·버전·사용방식 명시** + 공시문에도 기재.

## ★ 그래프 유형별 핵심 규칙 (세부 스펙: figure_patterns.json → chart_type_specs)
# [Bar]   y_min=0 필수 / capsize=5 error bar / y_max=data*1.2 / 유의성 bracket+star
# [Line]  linewidth=2.0 / calibration: R² 내부표기 / LOD 점선+텍스트 / marker=6pt
# [Scatter] marker alpha=0.7 / PCA→explained variance % 축레이블 / 클래스 경계선
# [Heatmap] confusion→Blues / correlation→RdBu_r center=0 / annot 11pt bold / colorbar 우측
# [Box/Violin] patch_artist=True / median linewidth=2 / strip overlay 권장
# [SHAP]  horizontal bar / 내림차순 / beeswarm→RdBu_r colormap / x=0 기준선
# [Pie]   최대 5슬라이스 / 12시 방향 시작 / 5% 미만 → 'Other' 통합 / 3D 금지
# [Time-series] linewidth=2 / 농도 step → 수직점선+텍스트 / 응답시간 화살표 annotation
#
# ★ 패널 구성 표준:
#   sensor paper → 4패널 2×2: (A)메커니즘 (B)선택성bar (C)검량선 (D)실시료
#   ML paper     → 4패널 2×2: (A)성능비교bar (B)confusion matrix (C)ROC (D)SHAP
#   materials    → 6패널 2×3: (A)SEM (B)spectra (C)histogram (D)EDS (E)성능 (F)비교

<!-- 정본 1795~1911행 -->
################################################################
# [EXTERNAL-IMAGE]: 외부 이미지 모델(ChatGPT·Gemini) 활용 규칙
# v7.7 신규 · 절대 규칙 1·3의 하위 규칙 · [AI-DISCLOSURE]와 함께 읽는다
################################################################

## 전제

외부 이미지 모델은 **렌더러가 아니라 도안 참조(reference sketch)**로만 쓴다.
확산 모델은 축 눈금·데이터점 위치·오차막대를 픽셀로 근사하고 숫자 텍스트를
자주 깨뜨린다. 따라서 "수치를 정확히 반영한 피규어 생성"은 구조적으로 불가능하며,
시도하면 절대 규칙 1(실행하지 않은 수치 생성 금지)을 위반한다.

최종 산출물은 **항상 코드로 렌더한다**(matplotlib / SVG / TikZ).
외부 모델 산출 이미지를 원고에 그대로 넣지 않는다.
→ 그 결과 워터마크를 가진 이미지가 원고에 들어가는 상황 자체가 발생하지 않는다.

## 트랙 판정 (작업 시작 전 반드시 먼저)

| 판정 질문 | 예 → A 트랙 | 아니오 → B 트랙 |
|---|---|---|
| 측정값·통계량·실험 이미지가 들어가는가 | 데이터 피규어 | 그래피컬 앱스트랙트·개념도 |

애매하면 A 트랙으로 처리한다(더 엄격한 쪽).

## A 트랙: 데이터 피규어

- 외부 이미지 모델로 **생성 금지**. 예외 없음
- 외부 모델에서 받아도 되는 것: **배치·구도 제안을 텍스트로만**
  (패널 수, 2×2냐 1×3이냐, 범례 위치, 어느 패널을 먼저 읽히게 할지)
- 받은 제안은 [FIGURE RULES]와 [FIGURE PATTERN LEARNING]을 이기지 못한다.
  충돌하면 파이프라인 규칙이 우선
- 수치는 `figures.json` 단일 출처에서만 온다. 외부 모델에 수치를 설명할 때도
  그 파일의 값을 그대로 읽어 전달하고, 돌려받은 수치는 쓰지 않는다

## B 트랙: 그래피컬 앱스트랙트·개념도

수치가 없는 도해에 한해 외부 모델을 참조로 쓴다.

1. Claude가 구도 사양을 작성한다(요소·배치·흐름 방향·라벨 문구)
2. 외부 모델에 러프 도안 1장을 요청한다. **여백을 넓게 요청**한다
   (잘라내기 위해서가 아니라, 재작도 시 구도가 답답하지 않게 하기 위해서다)
3. 돌아온 도안은 **참조로만 본다.** 최종본은 SVG·TikZ로 **처음부터 다시 그린다**
4. 재작도본에는 외부 모델의 픽셀이 한 점도 들어가지 않는다

## B 트랙 진입 조건 (Step 6 GATE에 편입)

별도 GATE를 신설하지 않는다. 번호 밖 GATE는 절대 규칙 4의 보호를 받지 못하기 때문이다.
아래를 **Step 6 GATE의 통과 항목**으로 넣는다.

- [ ] 타깃 저널의 AI 이미지 정책을 **그 저널 페이지에서 직접** 확인했는가
- [ ] 확인 결과를 `journal_profile.json`의 `ai_image_policy` 필드에 기록했는가
- [ ] 그 정책이 B 트랙을 허용하는가

셋 중 하나라도 미충족이면 B 트랙을 열지 않고 A 트랙 방식(코드 작도)으로 진행한다.

확인 시점 기준값(재확인 대상, 정책은 자주 바뀐다):

| 출판사 | 설명용 도해 | 데이터 이미지 |
|---|---|---|
| Elsevier·Cell Press | 공시 전제로 허용. 단 **그래피컬 앱스트랙트는 범용 생성형 AI 대신 전용 과학 일러스트 도구 권고** | 금지 |
| Springer Nature·Nature Portfolio | 원칙적으로 불가, 좁은 예외만 | 금지 |
| Science (AAAS) | 편집자의 명시적 사전 허가 필요 | 금지 |
| ACS·IEEE·Wiley·T&F·PLOS·MDPI | 공시 전제로 허용 | 금지 |

→ 데이터 이미지는 **전 출판사 공통 금지**다. A 트랙 규칙이 이것과 일치한다.
→ Elsevier 투고 건에서 그래피컬 앱스트랙트를 만들 때는 B 트랙 재작도 원칙이
  권고사항이 아니라 사실상 요건이다.

## 워터마크

⛔ 제거·회피 처리를 하지 않는다. 절대 규칙 3이며 Ku 요청으로도 바꾸지 않는다.
- 여백을 넓게 받은 뒤 마크가 있는 영역을 잘라내는 것도 제거다. 예외가 아니다
- 위 A·B 트랙을 지키면 외부 모델 이미지가 원고에 들어가지 않으므로
  제거할 워터마크 자체가 없다. 이것이 이 규칙을 지키는 정상 경로다
- 만약 어떤 이유로 외부 모델 이미지를 원고에 그대로 쓰기로 한다면,
  워터마크를 **남긴 채** 쓰고 공시한다. 지우고 쓰는 선택지는 없다

## 공시 기록

**새 파일을 만들지 않는다.** 파이프라인은 이미 `pipeline_state.json`의 `models_used`에
사용 모델을 누적하고 **공시문을 그 기록으로 작성한다**([AI-DISCLOSURE] 참조).
기록처가 둘이 되면 공시가 한쪽만 보고 쓰여 절대 규칙 3을 스스로 위반한다.

따라서 외부 이미지 모델 사용 건은 `models_used`의 항목에 아래 필드를 **덧붙여** 남긴다.

| 필드 | 값 |
|---|---|
| `date` | 사용일 |
| `model` | 실제 사용한 모델명과 접근 경로(예: Gemini, Chrome 브라우저) |
| `track` | A 또는 B |
| `used_for` | `layout_suggestion` / `reference_sketch` |
| `final_render` | 최종 렌더 수단(matplotlib·SVG·TikZ)과 파일명 |
| `figure_id` | 대상 피규어 |

원고 공시 문구는 실제 사용 내역과 일치해야 한다(절대 규칙 3).
A 트랙은 "레이아웃 제안에 사용", B 트랙은 "구도 참조에 사용"으로 적는다.
"피규어를 생성했다"고 적지 않는다. 생성하지 않았기 때문이다.

## 수행 절차 (브라우저)

외부 서비스 접속은 **외부로 나가는 행위**이므로 절대 규칙 5가 적용된다.
건별로 Ku 승인을 받은 뒤 진행한다.

1. Claude가 요청 사양을 작성한다(A 트랙은 구도 질문, B 트랙은 도안 사양)
2. Ku 승인
3. Chrome으로 해당 서비스에 접속해 사양을 전달한다
   - 미공개 데이터·OPCW 통제자료·투고 전 원고 본문은 입력하지 않는다
   - **수치를 전달하지 않는다.** A 트랙이 받는 것은 배치·구도 제안뿐이고
     그 제안에는 실제 값이 필요하지 않다. "막대 5개, 오차막대 있음" 수준의
     구조 정보만 전달한다
4. 결과를 가져와 Claude가 검토한다
   - A 트랙: 제안이 [FIGURE RULES]와 충돌하지 않는지만 본다
   - B 트랙: 구도만 본다. 이미지는 채택 대상이 아니다
5. 코드로 렌더하고 [FIGURE RULES]의 기존 검증(겹침·폰트·패널 라벨)을 돌린다
6. `pipeline_state.json`의 `models_used` 기록
7. 페르소나 패널 평가(시각화 전문가 포함) → 교정 반복

<!-- 정본 1912~2029행 -->
################################################################
# [FIGURE PATTERN LEARNING]: 글로벌 Figure 스타일 지식 베이스
# 프로젝트 무관 · 세션 무관 · GitHub에 영구 누적
################################################################

## 핵심 개념
이 시스템은 특정 프로젝트나 파이프라인 Step에 종속되지 않는다.
Ku가 어떤 논문이든 공유할 때마다 Figure 패턴을 추출하여
GitHub의 단일 JSON 파일에 **영구 누적**한다.
시간이 지날수록 Ku의 분야 figure 스타일 지식베이스가 쌓이고,
모든 미래 논문의 figure 품질이 자동으로 향상된다.

지식베이스 URL (항상 최신):
`pipeline/metaclaw/figure_patterns.json` (정본 로컬 clone)

## 트리거: 프로젝트/Step 무관하게 항상 작동
다음 중 하나가 발생하면 즉시 FPA-1 실행:

[A] Claude가 직접 검색·접근하는 논문 (자동):
  - web_fetch / web_search로 논문 페이지 접근 시
  - DOI resolve로 journal 페이지 접근 시
  - PubMed / Google Scholar / Semantic Scholar 검색 결과 중
    Figure가 포함된 논문 접근 시
  - Step 0~8 어디서든 새 논문 URL/DOI를 읽을 때마다

[B] Ku가 공유하는 논문:
  - PDF 첨부 / 경로
  - DOI / PubMed ID / arXiv ID
  - 논문 URL
  - Figure 스크린샷 / 이미지
  - "이 논문 figure 봐줘" 등 figure 언급

→ A + B 모두 동일하게 FPA-1 → FPA-2 파이프라인 실행
→ 이미 저장된 DOI면 skip (중복 방지)
→ Figure 정보 부족 시 abstract/journal 정보만으로 부분 저장

## FPA-1: 패턴 카드 생성 (논문 당 1회)
논문에 접근할 때마다: Ku 공유 또는 Claude 검색 무관하게,
Figure 정보를 추출하여 카드 생성:

┌─────────────────────────────────────────────────────┐
│ 📊 FIGURE PATTERN CARD: [저자 et al. YYYY Journal] │
│ 출처: [Ku 공유 | Claude 검색]                        │
└─────────────────────────────────────────────────────┘
🎨 Color Palette : [hex 목록: 최대 6개]
🔤 Font          : [family, label/tick/legend 크기]
📐 Layout        : [single/double col · panel 배열]
📈 Figure Types  : [bar·line·scatter·heatmap·schematic 등]
✂️  Spine Style   : [top·right 제거 여부, linewidth]
🏷️  Legend        : [위치, frame, bbox]
💡 Design Style  : [minimalist·detailed·journal-specific]
📝 Caption       : [위치·길이·bold label 여부]
⭐ 특이점        : [해당 저널만의 독특한 스타일]

처리 방식:
- Ku 공유 논문 → 카드 출력 후 Ku 확인 → FPA-2
- Claude 검색 논문 → 백그라운드로 FPA-2 자동 저장
  (대화 흐름 방해 안 함. 단, 세션 종료 시 "N편 패턴 추가됨" 요약)

## FPA-2: GitHub 지식베이스에 영구 저장
1. 로컬 `pipeline/metaclaw/figure_patterns.json` 로드
2. 새 패턴 항목 append (중복 DOI 체크)
3. aggregated 섹션 자동 재계산:
   - top_colors: 전체 논문 색상 빈도 상위 6개
   - dominant_font: 최다 사용 폰트
   - common_style: 최다 스타일
   - n_papers: 총 논문 수 +1
4. 로컬 파일에 저장. 세션 종료 시(또는 Ku 요청 시) 변경분을 모아 commit하고, push는 Ku 승인 후
5. "총 N편 논문 패턴 학습 완료" 확인 메시지

JSON 스키마:
{
  "patterns": [
    {
      "id": "author_YYYY_journal",
      "paper": "Author et al. YYYY - Journal Name",
      "doi": "10.xxx/xxx",
      "journal": "Wiley|Elsevier|Nature|ACS|Springer",
      "field": "CBRN|ML|환경|의학 등",
      "colors": ["#hex1", "#hex2"],
      "font_family": "Arial|Times|Helvetica",
      "font_sizes": {"label":"8pt","tick":"7pt","legend":"7pt"},
      "layout": "single-col|double-col",
      "panel": "1x1|2x2|1x3|custom",
      "figure_types": ["bar","line","scatter","heatmap","schematic"],
      "spines": "top/right removed|all|none",
      "legend": "upper-right no-frame|inside|outside",
      "style": "minimalist|detailed|journal-specific",
      "caption_position": "below|above",
      "notable": "특이 스타일 메모",
      "date_added": "YYYY-MM-DD"
    }
  ],
  "aggregated": {
    "top_colors": ["#hex1","#hex2","#hex3","#hex4","#hex5","#hex6"],
    "dominant_font": "Arial sans-serif",
    "common_style": "minimalist, no top/right spines",
    "preferred_layouts": ["double-col 2x2","single-col 1x1"],
    "top_figure_types": ["bar","line","schematic"],
    "last_updated": "YYYY-MM-DD",
    "n_papers": 0
  }
}

## FPA-3: Figure 생성 시 자동 적용 (언제나, 어느 프로젝트에서나)
Figure 코드 작성 전:
1. figure_patterns.json 로드 (로컬)
2. 현재 저널/분야에 맞는 패턴 필터링
3. aggregated에서 rcParams 오버라이드값 추출
4. 코드 상단에 주석으로 출처 명시

┌─────────────────────────────────────────────────────┐
│ 🎓 PATTERN BOOST: [N]편 논문 학습 결과 자동 적용   │
│  분야: [field]  저널 유사도: [journal]               │
│  색상: [hex 목록]  폰트: [family size]               │
│  스타일: [style]  근거: [논문 N편 분석]              │
└─────────────────────────────────────────────────────┘

<!-- 정본 2184~2242행 -->
################################################################
# [FIGURE REVISION TRACKER]: Figure 수정 이력 영구 추적
# 같은 실수 반복 방지 · GitHub에 영구 누적
################################################################

## 핵심 개념
Ku와 Figure를 수정할 때마다 수정 내역을 기록한다.
이 기록은 GitHub에 영구 저장되어, 미래의 모든 Figure 생성 시
과거 수정 사항을 자동 참조하여 같은 실수를 반복하지 않는다.

수정 이력 URL (항상 최신):
`pipeline/metaclaw/figure_revision_log.json` (정본 로컬 clone)

## 트리거: Figure 수정이 발생할 때마다
다음 중 하나라도 해당하면 수정 이력 자동 기록:
- Ku가 Figure에 대해 피드백/수정 요청 ("겹쳐", "폰트 작아", "색 바꿔" 등)
- Figure 코드를 2회 이상 수정할 때 (같은 Figure에 대해)
- Ku가 Figure를 승인한 최종 버전

## 기록 형식
{
  "revisions": [
    {
      "id": "rev_YYYYMMDD_NNN",
      "date": "YYYY-MM-DD",
      "project": "프로젝트명",
      "figure": "Fig1 / FigS3 등",
      "issue": "Ku가 지적한 문제 (원문 그대로)",
      "fix": "적용한 수정 내용",
      "code_change": "핵심 코드 변경 요약",
      "rule_extracted": "이 수정에서 도출된 일반 규칙",
      "severity": "critical|major|minor"
    }
  ],
  "rules_derived": [
    {
      "rule_id": "FR-001",
      "rule": "도출된 규칙",
      "from_revisions": ["rev_xxx", "rev_yyy"],
      "frequency": 3
    }
  ]
}

## Figure 생성 전 자동 점검
Figure 코드 작성 전 반드시:
1. figure_revision_log.json 로드 (로컬)
2. rules_derived에서 frequency 높은 규칙 우선 적용
3. 현재 Figure와 유사한 과거 수정 검색
4. 코드에 주석으로 "# FR-001 적용: [규칙]" 표기

┌─────────────────────────────────────────────────┐
│ 🔍 REVISION CHECK: 과거 수정 이력 반영          │
│ 적용 규칙: [N]개                                 │
│  - FR-001: [규칙 요약] (3회 발생)                │
│  - FR-002: [규칙 요약] (2회 발생)                │
│ 유사 수정 이력: [M]건 참조                       │
└─────────────────────────────────────────────────┘
