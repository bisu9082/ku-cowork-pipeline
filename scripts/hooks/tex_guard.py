#!/usr/bin/env python3
"""tex_guard: 논문 텍스트 결정론 점검 (파이프라인 v7.6)

절대 규칙 6(em dash 0회)과 인용 키 정합성을 모델의 기억이 아니라 코드로 확인한다.

두 가지로 쓴다.
1) Claude Code PostToolUse 훅: stdin으로 훅 JSON을 받는다.
   Write/Edit/MultiEdit 대상이 .tex/.bib이면 그 파일(과 같은 폴더의 .bib)을 점검한다.
   문제가 있으면 stderr에 쓰고 종료코드 2 → Claude가 결과를 읽고 고친다.
2) 수동 CLI:  python tex_guard.py <폴더 또는 파일> [--final]
   --final 은 투고 직전 점검. 미해결 표기([확인 필요 ...] 등)와 DOI 없는 bib 항목도 오류로 본다.
   문제가 있으면 종료코드 1.

외부 패키지 없이 표준 라이브러리만 쓴다 (Windows codex 런타임 python에서 그대로 돈다).
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

EM_DASH = "\u2014"
VERBATIM_ENVS = ("verbatim", "lstlisting", "minted", "comment", "tikzpicture")
CITE_RE = re.compile(r"\\(?:[a-zA-Z]*cite[a-zA-Z]*|nocite)\*?(?:\[[^\]]*\]){0,2}\{([^}]*)\}")
BIBENTRY_RE = re.compile(r"@(\w+)\s*\{\s*([^,\s]+)\s*,", re.IGNORECASE)
UNRESOLVED_RE = re.compile(r"\[(확인 필요|인용 불가|문헌 근거 없음|수행 필요|불일치 감지)[^\]]*\]")
DOI_FIELD_RE = re.compile(r"\bdoi\s*=", re.IGNORECASE)
DOI_STATUS_UNREG_RE = re.compile(r"doi_status\s*=\s*[{\"]?unregistered", re.IGNORECASE)


def strip_comments(line: str) -> str:
    """LaTeX 주석(% ...)을 지운다. \\% 는 남긴다."""
    out = []
    i = 0
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line):
            out.append(line[i : i + 2])
            i += 2
            continue
        if c == "%":
            break
        out.append(c)
        i += 1
    return "".join(out)


def tex_body_lines(text: str):
    """(행번호, 주석·verbatim 제외한 본문) 을 낸다."""
    in_verb = None
    for no, raw in enumerate(text.splitlines(), 1):
        line = strip_comments(raw)
        if in_verb:
            if re.search(r"\\end\{" + re.escape(in_verb) + r"\*?\}", line):
                in_verb = None
            continue
        m = re.search(r"\\begin\{(" + "|".join(VERBATIM_ENVS) + r")\*?\}", line)
        if m:
            in_verb = m.group(1)
            continue
        # URL 안의 -- 는 본문이 아니다
        line = re.sub(r"\\(?:url|href)\{[^}]*\}", "", line)
        yield no, line


def check_tex(path: Path, final: bool):
    errs, cites = [], []
    text = path.read_text(encoding="utf-8", errors="replace")
    for no, line in tex_body_lines(text):
        if EM_DASH in line:
            errs.append(f"{path.name}:{no}: em dash(—) 발견 → 쉼표·괄호·콜론·문장 분리로 바꾼다")
        if re.search(r"(?<!-)---(?!-)", line):
            errs.append(f"{path.name}:{no}: LaTeX '---'(em dash) 발견 → 바꾼다")
        for m in CITE_RE.finditer(line):
            for k in m.group(1).split(","):
                k = k.strip()
                if k:
                    cites.append((k, no))
        if final:
            for m in UNRESOLVED_RE.finditer(line):
                errs.append(f"{path.name}:{no}: 미해결 표기 남음 {m.group(0)}")
    return errs, cites


def bib_entries(bib: Path):
    """{키: 항목본문} 을 낸다. 키 중복도 잡는다."""
    text = bib.read_text(encoding="utf-8", errors="replace")
    entries, dups = {}, []
    starts = [(m.start(), m.group(1).lower(), m.group(2)) for m in BIBENTRY_RE.finditer(text)]
    for i, (s, typ, key) in enumerate(starts):
        if typ in ("comment", "string", "preamble"):
            continue
        e = starts[i + 1][0] if i + 1 < len(starts) else len(text)
        if key in entries:
            dups.append(key)
        entries[key] = text[s:e]
    return entries, dups


def check_bib(bib: Path, final: bool):
    errs = []
    entries, dups = bib_entries(bib)
    for k in dups:
        errs.append(f"{bib.name}: 키 중복 '{k}'")
    for k, body in entries.items():
        if EM_DASH in body:
            errs.append(f"{bib.name}: '{k}' 항목에 em dash(—) → 원문 표기 확인 후 '-'·':'로")
        if final and not DOI_FIELD_RE.search(body) and not DOI_STATUS_UNREG_RE.search(body):
            errs.append(f"{bib.name}: '{k}' DOI 없음 (국내지 미등록이면 doi_status = {{unregistered}} 표기)")
    return errs, entries


BIBDECL_RE = re.compile(r"\\(?:bibliography|addbibresource)\{([^}]*)\}")


def declared_bibs(tex: Path):
    """\bibliography{a,b} · \addbibresource{x.bib} 가 가리키는 파일 (tex 기준 상대경로)."""
    out = []
    try:
        text = tex.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return out
    for _, line in tex_body_lines(text):
        for m in BIBDECL_RE.finditer(line):
            for name in m.group(1).split(","):
                name = name.strip()
                if not name:
                    continue
                cand = (tex.parent / name)
                if cand.suffix != ".bib":
                    cand = cand.with_name(cand.name + ".bib")
                if cand.exists():
                    out.append(cand.resolve())
    return out


def scan(target: Path, final: bool):
    folder = target if target.is_dir() else target.parent
    if target.is_dir():
        texs = sorted(folder.rglob("*.tex"))
        bibs = sorted(folder.rglob("*.bib"))
    else:
        texs = [target] if target.suffix == ".tex" else []
        bibs = sorted(folder.glob("*.bib"))
        if target.suffix == ".bib" and target not in bibs:
            bibs.append(target)
    seen = {b.resolve() for b in bibs}
    for t in texs:
        for b in declared_bibs(t):
            if b not in seen:
                bibs.append(b)
                seen.add(b)
    errs, all_cites, keys = [], [], set()
    for t in texs:
        e, c = check_tex(t, final)
        errs += e
        all_cites += [(t.name, k, no) for k, no in c]
    for b in bibs:
        e, entries = check_bib(b, final)
        errs += e
        keys |= set(entries)
    if bibs:
        for name, k, no in all_cites:
            if k not in keys:
                errs.append(f"{name}:{no}: \\cite 키 '{k}' 가 .bib에 없다 → 허구 인용 의심, VerifiedRegistry 확인")
        if final:
            cited = {k for _, k, _ in all_cites}
            unused = sorted(keys - cited)
            if unused:
                errs.append(f"인용되지 않은 bib 항목 {len(unused)}개: {', '.join(unused[:10])}"
                            + (" ..." if len(unused) > 10 else ""))
    return errs


def hook_main(payload: dict) -> int:
    ti = payload.get("tool_input") or {}
    fp = ti.get("file_path") or ti.get("path") or ""
    if not fp:
        return 0
    p = Path(fp)
    if p.suffix not in (".tex", ".bib") or not p.exists():
        return 0
    errs = scan(p, final=False)
    if not errs:
        return 0
    sys.stderr.write("[tex_guard] 결정론 점검에서 걸린 항목 (고친 뒤 다시 저장):\n")
    sys.stderr.write("\n".join(f"- {e}" for e in errs[:40]) + "\n")
    if len(errs) > 40:
        sys.stderr.write(f"- ... 외 {len(errs) - 40}건\n")
    return 2


def main(argv) -> int:
    if len(argv) > 1 and argv[1] not in ("--hook",):
        final = "--final" in argv
        target = Path([a for a in argv[1:] if not a.startswith("--")][0])
        errs = scan(target, final)
        mode = "final" if final else "draft"
        if errs:
            print(f"[tex_guard:{mode}] {len(errs)}건")
            print("\n".join(f"- {e}" for e in errs))
            return 1
        print(f"[tex_guard:{mode}] 통과")
        return 0
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        return 0  # 훅이 세션을 막지 않게 한다
    return hook_main(payload)


if __name__ == "__main__":
    if os.name == "nt":
        try:
            sys.stdout.reconfigure(encoding="utf-8")
            sys.stderr.reconfigure(encoding="utf-8")
        except Exception:
            pass
    sys.exit(main(sys.argv))
