# 결정론 훅 (v7.6)

지침 문장으로 지키던 규칙 중 **코드로 판정할 수 있는 것**을 Claude Code 훅으로 옮긴다.
훅은 모델이 기억하거나 판단하지 않는다. 파일이 저장될 때마다 돌고, 걸리면 그 결과를
Claude에게 돌려준다(종료코드 2). 지침 본문의 해당 규칙은 그대로 두고, 집행만 훅이 맡는다.

| 훅 | 무엇을 막나 | 대응 규칙 |
|---|---|---|
| `scripts/hooks/tex_guard.py` | em dash(`—`, LaTeX `---`), `\cite` 키가 .bib에 없음, bib 키 중복, bib 안의 em dash | 절대 규칙 1·6, Step 7 Layer 0 |

## 설치 (Windows PC, 1회)

`%USERPROFILE%\.claude\settings.json`의 `hooks`에 아래를 넣는다 (사용자 단위라
`claude_research` 아래 모든 프로젝트에 적용된다). 이미 `hooks`가 있으면 `PostToolUse`
배열에 항목만 추가한다.

```json
{
  "hooks": {
    "PostToolUse": [
      {
        "matcher": "Write|Edit|MultiEdit",
        "hooks": [
          {
            "type": "command",
            "command": "\"C:/Users/kkaan/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe\" \"C:/Users/kkaan/Downloads/claude_research/ku-cowork-pipeline/scripts/hooks/tex_guard.py\"",
            "timeout": 30
          }
        ]
      }
    ]
  }
}
```

python 경로는 README의 Quick Start와 같은 런타임이다. 다른 python을 쓰면 그 경로로 바꾼다.
표준 라이브러리만 쓰므로 설치할 패키지는 없다.

확인: 아무 프로젝트에서 `latex/main.tex`에 `a --- b`를 넣고 저장하게 하면 Claude가
`[tex_guard]` 메시지를 받고 고쳐야 한다. 메시지가 안 오면 `/hooks`에서 등록 여부를 본다.

## 수동 실행

```powershell
python scripts\hooks\tex_guard.py <코드네임>\latex            # 집필 중 점검
python scripts\hooks\tex_guard.py <코드네임>\latex --final    # 투고 직전 (GATE 7·8 조건)
```

`--final`은 미해결 표기(`[확인 필요 …]` 등), DOI 없는 bib 항목, 인용되지 않은 bib 항목까지
오류로 본다. 국내지처럼 DOI가 원래 없는 항목은 bib에 `doi_status = {unregistered}`를 적는다.

## 범위와 한계

- 주석(`%`), `verbatim`·`lstlisting`·`minted`·`comment`·`tikzpicture` 환경, `\url{}`·`\href{}`는 보지 않는다
- 표 칸의 `---`(값 없음 표시)도 em dash로 렌더되므로 잡는다. `n/a`나 `--`로 바꾼다
- **존재 확인은 하지 않는다.** 키가 bib에 있는지만 본다. DOI 실재·저자 대조는 여전히
  Step 7 Layer 0~4(refverify, SELFCITE-AUDIT)가 한다
- Cowork에서는 훅이 돌지 않는다. 그때는 수동 실행을 GATE 조건으로 쓴다
- 2026-12-15 저장소의 예시 원고(`pipeline/latex/main.tex`·`si.tex`)와 템플릿
  (`pipeline/upload/main_template.tex`·`si_template.tex`)에 돌린 결과 각각 25건이 나왔다
  (본문 em dash 24건, 표 칸 `---` 1건). 둘 다 v7.2(em dash
  규칙) 이전 산출물이라 고치지 않았다. **`main_template.tex`를 새 원고 틀로 복사하면 위반을
  그대로 물려받는다.** 복사한다면 복사 직후 tex_guard를 먼저 돌린다
