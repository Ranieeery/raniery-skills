#!/usr/bin/env python3
"""Checks study guides against the code they cite. Standard library only.

usage: python check.py docs/learning [other.md ...] [--root .] [--labels "..."]

Reports paths, symbols, links and anchors that do not exist, incomplete choices and broken <details>
blocks, and lists what is marked as inferred or suggested. Exits with code 1 if anything fails.

Labels are recognized in English and Portuguese. For guides in another language, give the eight labels
in this order: where, evidence, why, tradeoff, alternatives, short answer, inferred, suggestion. Example:
  --labels "Dónde,Prueba,Por qué,Coste,Alternativas,Respuesta corta,inferido,sugerencia"
"""
import argparse
import io
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

LABELS = {
    "where": ["Where", "Onde está", "Onde"],
    "evidence": ["Evidence", "Prova no código", "Prova"],
    "why": ["Why", "Por quê"],
    "tradeoff": ["Tradeoff", "Tradeoffs", "Trade-off", "Trade-offs"],
    "alternatives": ["Alternatives", "Alternativas", "Alternativas viáveis"],
    "short answer": ["Short answer", "Resposta curta"],
    "inferred": ["inferred", "inferido", "inferida"],
    "suggestion": ["suggestion", "sugestão"],
}
CHOICE = ("where", "why", "tradeoff", "alternatives")
BACKTICKS = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
BOLD_LABEL = re.compile(r"^\s*[-*]\s+\*\*[^*]+\*\*", re.MULTILINE)


def label(*kinds):
    names = "|".join(re.escape(n) for k in kinds for n in LABELS[k])
    return re.compile(rf"^\s*(?:[-*]\s+)?\*\*(?:{names})(?:\s*\([^)]*\))?\s*:?\*\*\s*:?", re.MULTILINE | re.IGNORECASE)


def project_files(root):
    """Exact names, case included: on Windows the disk accepts `Readme.md`, but GitHub does not."""
    try:
        out = subprocess.run(["git", "-C", str(root), "ls-files", "-co", "--exclude-standard", "-z"],
                             capture_output=True, check=True).stdout.decode("utf-8", "replace")
        files = [n for n in out.split("\0") if n and (root / n).is_file()]
    except (OSError, subprocess.CalledProcessError):
        skip = {".git", "node_modules", "target", "dist", "build", ".venv"}
        files = [p.relative_to(root).as_posix() for p in root.rglob("*")
                 if not skip & set(p.relative_to(root).parts) and p.is_file()]
    folders = {parent.as_posix() for n in files for parent in Path(n).parents}
    return set(files), folders


def without_code(text):
    """Blanks code blocks and comments, keeping line numbers."""
    lines, fence = [], None
    for line in re.sub(r"<!--.*?-->", lambda m: "\n" * m[0].count("\n"), text, flags=re.DOTALL).split("\n"):
        m = re.match(r"\s*(`{3,}|~{3,})", line)
        if fence:
            if m and m[1].startswith(fence):
                fence = None
            lines.append("")
        elif m:
            fence = m[1]
            lines.append("")
        else:
            lines.append(line)
    return "\n".join(lines)


def anchors(text):
    seen, out = {}, set()
    for line in without_code(text).split("\n"):
        if m := HEADING.match(line):
            name = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", m[2]).lower()
            name = "".join(c for c in name if c in "-_ " or unicodedata.category(c)[0] in "LMN").replace(" ", "-")
            n = seen.get(name, 0)
            seen[name] = n + 1
            out.add(f"{name}-{n}" if n else name)
    return out


def looks_like_path(s):
    if re.search(r"[\s*?<>{}$|=()\"',;]|://|\.\.\.|…", s) or s[0] in "/@~-#" or "/" not in s:
        return False
    return s.endswith("/") or bool(re.search(r"\.[A-Za-z][A-Za-z0-9]{0,9}$", s.rsplit("/", 1)[1]))


def appears(name, source):
    """Whole name only: `reserve` must not pass because of `reserveItems`."""
    return re.search(rf"(?<!\w){re.escape(name)}(?!\w)", source) is not None


def sections(text):
    """(line, title, body) of each level 3 section."""
    current, out = None, []
    for i, line in enumerate(text.split("\n"), 1):
        m = HEADING.match(line)
        if m and len(m[1]) <= 3:
            current = [i, m[2], []] if len(m[1]) == 3 else None
            if current:
                out.append(current)
        elif current:
            current[2].append(line)
    return [(i, t, "\n".join(b)) for i, t, b in out]


def main():
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("guides", nargs="+", type=Path, help="folders or .md files")
    p.add_argument("--root", type=Path, default=Path("."), help="root of the studied project (default: current folder)")
    p.add_argument("--labels", help="the eight labels, comma-separated, for guides in another language")
    o = p.parse_args()
    if o.labels:
        given = [x.strip() for x in o.labels.split(",")]
        if len(given) != len(LABELS) or not all(given):
            p.error(f"--labels needs {len(LABELS)} names, in this order: {', '.join(LABELS)}")
        for kind, name in zip(LABELS, given):
            LABELS[kind].append(name)
    choice = {k: label(k) for k in CHOICE}
    cites, answer = label("where", "evidence"), label("short answer")
    marks = "|".join(re.escape(n) for k in ("inferred", "suggestion") for n in LABELS[k])
    unconfirmed = re.compile(rf"\((?:{marks})\)", re.IGNORECASE)

    root = o.root.resolve()
    guides = sorted({f.resolve() for g in o.guides for f in (g.rglob("*.md") if g.is_dir() else [g])})
    if not guides or not all(g.is_file() for g in guides):
        sys.exit("FAIL    no .md guide in " + ", ".join(map(str, o.guides)))

    files, folders = project_files(root)
    contents = {}

    def read(name):
        if name not in contents:
            contents[name] = (root / name).read_text(encoding="utf-8", errors="replace")
        return contents[name]

    failures, warnings, pending = [], [], []
    paths = symbols = links = choices = questions = unknown = 0

    for guide in guides:
        rel = guide.relative_to(root).as_posix() if guide.is_relative_to(root) else str(guide)
        text = without_code(guide.read_text(encoding="utf-8"))

        def fail(line, msg, rel=rel):
            failures.append(f"{rel}:{line}: {msg}")

        for n, line in enumerate(text.split("\n"), 1):
            if unconfirmed.search(BACKTICKS.sub("", line)):
                pending.append(f"{rel}:{n}: {line.strip()[:160]}")
            cited, others = [], []
            for chunk in BACKTICKS.findall(line):
                clean = re.sub(r":\d+(?:-\d+)?$", "", chunk.strip()).removeprefix("./")
                if clean in files:
                    cited.append(clean)
                elif not clean or not looks_like_path(clean):
                    others.append(chunk.strip())
                    continue
                elif not (clean.endswith("/") and any(("/" + x).endswith("/" + clean.rstrip("/")) for x in folders)):
                    near = [x for x in sorted(files) if x.endswith("/" + clean)]
                    fail(n, f"`{clean}` is not in the project" + (f"; did you mean `{near[0]}`?" if near else " (or is in .gitignore)"))
                paths += 1
            if cited and cites.match(line):
                for s in others:
                    symbols += 1
                    # `Class.method()` passes if its last part appears; a phrase must appear whole
                    target = s if " " in s else re.split(r"\.|::|#", re.sub(r"\(.*\)$", "", s))[-1] or s
                    if not any(appears(s, read(c)) or appears(target, read(c)) for c in cited):
                        fail(n, f"`{s}` does not appear in {', '.join(cited)}")
            for target in LINK.findall(BACKTICKS.sub("", line)):
                if re.match(r"[a-z][a-z0-9+.-]*:", target, re.IGNORECASE):
                    continue
                links += 1
                file, _, anchor = unquote(target).partition("#")
                dest = (guide.parent / file).resolve() if file else guide
                if file and dest.is_relative_to(root):
                    r = dest.relative_to(root).as_posix()
                    exists = r in files or r in folders
                else:
                    exists = dest.exists()
                if not exists:
                    fail(n, f"link to {target}: file does not exist")
                elif anchor and dest.suffix == ".md" and anchor not in anchors(dest.read_text(encoding="utf-8")):
                    fail(n, f"link to {target}: no heading with that anchor")

        # a guide that already existed in another format, with no "Where" at all: one warning, not one failure per choice
        no_where = not choice["where"].search(text)
        before = choices
        for n, title, body in sections(text):
            if "<details" in body or answer.search(body):
                questions += 1
                if not answer.search(body):
                    fail(n, f"question without a short answer label ({title})")
                if body.count("<details") != body.count("</details>"):
                    fail(n, f"<details> not closed ({title})")
                if re.search(r"</summary>[ \t]*\n[ \t]*\S", body):
                    fail(n, f"missing blank line after </summary> ({title})")
            elif sum(bool(r.search(body)) for r in choice.values()) >= 2:
                choices += 1
                missing = [k for k, r in choice.items() if not r.search(body) and not (no_where and k == "where")]
                if missing:
                    fail(n, f"choice without {', '.join(missing)} ({title})")
            elif len(BOLD_LABEL.findall(body)) >= 4 and not cites.search(body):
                unknown += 1

        if no_where and choices > before:
            warnings.append(f"{rel}: no choice says where it lives in the code (fine only if this was already the project's format)")
    if unknown:
        warnings.append(f"{unknown} sections have labels this script does not know, so they were not checked: pass --labels")

    print(f"{len(guides)} guides, {choices} choices, {questions} questions; "
          f"checked {paths} paths, {symbols} symbols and {links} links")
    for f in failures:
        print("FAIL   ", f)
    for w in warnings:
        print("WARN   ", w)
    if not failures:
        print("ok      everything the guides cite exists")
    if pending:
        print(f"\n{len(pending)} inferred or suggested passages for the user to confirm:")
        for i in pending:
            print("       ", i)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
