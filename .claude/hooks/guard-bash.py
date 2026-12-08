#!/usr/bin/env python3
"""PreToolUse(Bash) 가드. exit 2 = 명령을 실행하지 않고 막는다.

막는 것
  1. 읽기 전용이 아닌 git 명령 (commit, push, add, reset, checkout ... 전부).
     `git -C . commit`, `/usr/bin/git commit`, `sh -c "git commit"`, `env git push`처럼 쓴 것도 잡는다.
  2. 보호 경로를 바꾸는 명령: .venv(원본 가상환경), notes/, CLAUDE.md, harness/, .claude/
     (.venv312 같은 다른 폴더는 해당 없음)

한계: 명령 글자만 본다. 변수나 스크립트 안에서 만든 명령은 못 잡는다.
      그 부분은 settings.json의 sandbox(OS 수준)가 막는다. 이 훅은 첫 번째 방어선이다.
"""
import json
import re
import sys

READONLY_GIT = {
    "status", "diff", "log", "show", "rev-parse", "rev-list", "ls-files", "ls-tree",
    "cat-file", "blame", "grep", "describe", "shortlog", "check-ignore", "name-rev",
    "merge-base", "diff-tree", "diff-files", "diff-index", "count-objects", "version",
    "help", "for-each-ref", "show-ref", "show-branch", "whatchanged", "var",
}
OPTIONS_WITH_ARG = {
    "-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path",
    "--super-prefix", "--config-env",
}

PROTECTED = [
    (re.compile(r"(?<![\w.\-])\.venv(?![\w\-])"), ".venv (원본 가상환경)"),
    (re.compile(r"(?<![\w\-])notes/"), "notes/"),
    (re.compile(r"(?<![\w.\-])CLAUDE\.md"), "CLAUDE.md"),
    (re.compile(r"(?<![\w.\-])harness/"), "harness/"),
    (re.compile(r"(?<![\w.\-])\.claude/"), ".claude/"),
]

WRITE_VERB = re.compile(
    r"(?<![\w.\-])(rm|rmdir|mv|cp|rsync|ln|chmod|chown|touch|tee|truncate|dd|install|"
    r"patch|unlink|shred|mkdir|pip|pip3|uv|virtualenv)(?=\s|$)"
)
IN_PLACE = re.compile(r"(?<![\w.\-])(sed|perl|ruby)\b[^|;&\n]*\s-[A-Za-z]*i")
VENV_MODULE = re.compile(r"-m\s+(pip|venv|ensurepip)\b")
REDIRECT_TARGET = re.compile(r">>?\s*(?!&)([^\s;&|<>()]+)")


def deny(reason):
    sys.stderr.write("[guard-bash] 차단: " + reason + "\n")
    sys.exit(2)


def git_subcommands(cmd):
    for m in re.finditer(r"(?<![\w.\-])git(?=\s)", cmd):
        rest = re.split(r"[;&|\n)`]", cmd[m.end():], maxsplit=1)[0]
        rest = re.sub(r"[\"'\\]", "", rest)
        tokens = rest.split()
        i = 0
        while i < len(tokens):
            tok = tokens[i]
            if tok in OPTIONS_WITH_ARG:
                i += 2
            elif tok.startswith("-"):
                i += 1
            else:
                yield tok
                break


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return
    if data.get("tool_name") != "Bash":
        return
    cmd = (data.get("tool_input") or {}).get("command") or ""

    for sub in git_subcommands(cmd):
        if sub not in READONLY_GIT:
            deny("git %s 는 읽기 전용이 아니다. git은 status, diff, log, show 같은 읽기 명령만 쓴다. 커밋과 되돌리기는 사용자가 한다." % sub)

    for segment in re.split(r"&&|\|\||[;|\n&]", cmd):
        writes = bool(WRITE_VERB.search(segment) or IN_PLACE.search(segment) or VENV_MODULE.search(segment))
        targets = REDIRECT_TARGET.findall(segment)
        for pattern, name in PROTECTED:
            if writes and pattern.search(segment):
                deny("%s 를 바꾸는 명령으로 보인다. 이 경로는 사용자만 바꾼다." % name)
            for target in targets:
                if pattern.search(target):
                    deny("%s 로 쓰는 리다이렉션이다. 이 경로는 사용자만 바꾼다." % name)


main()
