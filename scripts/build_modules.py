#!/usr/bin/env python3
"""build_modules: 지침 전문을 단계별 모듈로 나눈다 (파이프라인 v7.6)

정본은 여전히 pipeline/system_prompt.md 하나다. 모듈은 거기서 **생성**되고 손으로 고치지 않는다.
세션은 00_core와 현재 단계 모듈만 읽는다. 전문(약 190KB)을 매번 다 읽지 않게 하려는 것이다.

  python scripts/build_modules.py          # pipeline/modules/ 재생성
  python scripts/build_modules.py --check  # 모듈이 정본과 같은지 검사 (다르면 종료코드 1)

절 경계는 '#'*64 배너 + '# 제목' 줄이다. 절 제목의 앞부분으로 모듈을 배정하므로
행번호가 바뀌어도 동작한다. 배정되지 않은 절이 생기면 실패한다(새 절을 넣으면 MAP에 추가).
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "pipeline" / "system_prompt.md"
OUT = ROOT / "pipeline" / "modules"
BANNER = "#" * 64

# (모듈 파일명, 언제 읽나, 절 제목 접두어 목록)
MAP = [
    ("00_core.md", "항상 (연구·논문 작업이면 세션 시작에 먼저)", [
        "# Claude Code × AutoResearchClaw", "# [논문 텍스트 공통 규칙]", "# 세션 시작 시",
        "# [VAULT-SCAN]", "# [GATE 운영 원칙]", "# [DISCUSSION PROTOCOL]",
        "# [EDITOR BOARD", "# 세션 종료 시", "# [VERIFIED REGISTRY]"]),
    ("10_plan.md", "Step 1~3 (문헌·저널 선정·방법론)", [
        "# STEP 1~8", "# [Step 1 강화]", "# [Step 2 강화]", "# [Step 3 강화]", "# 저널 맞춤 제출 패키지"]),
    ("15_persona.md", "타깃 저널을 정하거나 바꿀 때, Step 2·8, STEP R", [
        "# [PERSONA SYSTEM"]),
    ("20_compute.md", "Step 4 (코드·통계·재현성)", [
        "# [Step 4 특별 규칙]", "# [REPRO-AUDIT]", "# [Step 4 추가] Cross Review"]),
    ("25_pat_review.md", "Step 4 끝, Step 8 Phase 0", [
        "# [PAT-REVIEW]"]),
    ("30_writing.md", "Step 5 (집필)와 LaTeX 작업", [
        "# [Step 5 강화]", "# [LaTeX 검증 체계]", "# 파일 명명 규칙", "# LaTeX 구조 규칙", "# [DESIGN PRINCIPLE]"]),
    ("35_humanize.md", "논문 텍스트를 쓰거나 고칠 때 (규칙 2의 세부 기준)", [
        "# [한글 작성 품질]", "# [영문 작성 품질]"]),
    ("40_figures.md", "Step 6 (Figure)", [
        "# [Step 6 강화]", "# [FIGURE RULES]", "# [EXTERNAL-IMAGE]", "# [FIGURE PATTERN LEARNING]", "# [FIGURE REVISION TRACKER]"]),
    ("50_citation.md", "Step 7 (인용 검증·자기인용·AI 공시)", [
        "# [Step 7 특별 규칙]", "# [SELF-CITATION]", "# [SELFCITE-AUDIT]", "# [AI-DISCLOSURE]"]),
    ("60_final_eval.md", "Step 8 (25_pat_review, 15_persona도 함께)", [
        "# [Step 8 특별 규칙]"]),
    ("70_revision.md", "STEP R (리비전, 15_persona도 함께)", [
        "# [STEP R]"]),
    ("90_metaclaw.md", "논문 업로드 분석, Step 8 ACCEPT 이후, 지식베이스 수정 시", [
        "# MetaClaw"]),
]


def split_sections(lines):
    starts = [0]
    for i in range(1, len(lines) - 1):
        if lines[i] == BANNER and lines[i + 1].startswith("# ") and not lines[i - 1].startswith("# "):
            starts.append(i)
    starts = sorted(set(starts))
    out = []
    for k, s in enumerate(starts):
        e = starts[k + 1] if k + 1 < len(starts) else len(lines)
        title = lines[s + 1] if lines[s] == BANNER else lines[s]
        out.append((title, s, e))
    return out


def assign(sections):
    plan = {name: [] for name, _, _ in MAP}
    unassigned = []
    for title, s, e in sections:
        hits = [name for name, _, prefixes in MAP if any(title.startswith(p) for p in prefixes)]
        if len(hits) != 1:
            unassigned.append((title, hits))
        else:
            plan[hits[0]].append((title, s, e))
    return plan, unassigned


def render(lines, plan, version):
    files = {}
    for name, when, _ in MAP:
        parts = [f"<!-- 생성 파일: scripts/build_modules.py · 정본 pipeline/system_prompt.md ({version}) · 직접 고치지 않는다 -->",
                 f"<!-- 읽는 때: {when} -->", ""]
        for title, s, e in plan[name]:
            parts.append(f"<!-- 정본 {s + 1}~{e}행 -->")
            parts.extend(lines[s:e])
        files[name] = "\n".join(parts).rstrip("\n") + "\n"
    idx = [f"# 지침 모듈 색인 ({version})", "",
           "생성 파일이다. 정본은 `pipeline/system_prompt.md`이고 고칠 때는 정본을 고친 뒤",
           "`python scripts/build_modules.py`를 다시 돌린다. `--check`가 통과해야 commit한다.", "",
           "**읽는 법.** 연구·논문 세션은 `00_core.md`를 먼저 읽고, 지금 단계의 모듈만 더 읽는다.",
           "단계가 바뀌면 그때 다음 모듈을 읽는다. 어느 모듈인지 모르겠으면 이 표를 본다.",
           "전문이 필요한 경우(지침 자체를 고칠 때, 절 사이 모순을 볼 때)에만 정본을 통째로 읽는다.", "",
           "| 모듈 | 읽는 때 | 크기 | 포함 절 |", "|---|---|---|---|"]
    for name, when, _ in MAP:
        kb = len(files[name].encode("utf-8")) / 1024
        titles = " · ".join(t.lstrip("# ").split(":")[0][:40] for t, _, _ in plan[name])
        idx.append(f"| `{name}` | {when} | {kb:.1f}KB | {titles} |")
    total = sum(len(v.encode("utf-8")) for v in files.values()) / 1024
    core = len(files["00_core.md"].encode("utf-8")) / 1024
    idx += ["", f"전체 {total:.0f}KB 중 항상 읽는 것은 `00_core.md` {core:.0f}KB다."]
    files["INDEX.md"] = "\n".join(idx) + "\n"
    return files


def main(argv):
    text = SRC.read_text(encoding="utf-8")
    lines = text.split("\n")
    version = next((l.split("파이프라인")[-1].strip() for l in lines[:5] if "파이프라인 v" in l), "v?")
    sections = split_sections(lines)
    plan, unassigned = assign(sections)
    if unassigned:
        for t, hits in unassigned:
            print(f"배정 실패: {t!r} → {hits or '없음'} (MAP에 추가하거나 겹침을 없앤다)")
        return 1
    covered = sorted((s, e) for v in plan.values() for _, s, e in v)
    pos = 0
    for s, e in covered:
        if s != pos:
            print(f"누락·중복 구간: {pos}~{s}")
            return 1
        pos = e
    if pos != len(lines):
        print("끝부분 누락")
        return 1
    files = render(lines, plan, version)
    if "--check" in argv:
        bad = [n for n, c in files.items() if not (OUT / n).exists() or (OUT / n).read_text(encoding="utf-8") != c]
        extra = [p.name for p in OUT.glob("*.md") if p.name not in files] if OUT.exists() else []
        if bad or extra:
            print("모듈이 정본과 다르다:", ", ".join(bad + extra), "→ python scripts/build_modules.py")
            return 1
        print(f"모듈 {len(files)}개가 정본({version})과 일치")
        return 0
    OUT.mkdir(parents=True, exist_ok=True)
    for n, c in files.items():
        (OUT / n).write_text(c, encoding="utf-8")
    print(f"모듈 {len(files)}개 생성 ({version})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
