#!/usr/bin/env python3
"""Deterministic auditor for veschin/blog Org-mode posts.

Read-only by default. Outputs JSON to stdout.
Exit code: 0 if zero hard failures, 1 if any hard failure found, 2 on usage error.
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AI_UNICODE_RE = re.compile(
    r"[\u2014\u2013\u00ab\u00bb\u201c\u201d\u2018\u2019\u2026\u2192\u21d2\u2260\u2264\u2265\u00d7\u2022\u00a0\u200b\u200c\u200d\ufeff]"
)
SECOND_PERSON_RE = re.compile(
    r"(?<![А-Яа-яЁёA-Za-z0-9_])("
    r"ты|тебе|тебя|тобой|твой|твоя|твое|твои|"
    r"[а-яё]+ешь|[а-яё]+ишь|[а-яё]+ешься|[а-яё]+ишься"
    r")(?![А-Яа-яЁёA-Za-z0-9_])",
    re.IGNORECASE,
)
# Whitelisted Russian verbs/words that match -ешь/-ишь patterns but are not 2nd-person address
SECOND_PERSON_ALLOW = {
    "ешь",
    "лишь",
    "мышь",
    "тишь",
    "глушь",
    "сушь",
    "чушь",
    "плешь",
    "брешь",
    "флешь",
    "малыш",
    "камыш",
    "голыш",
}
LAN_LEAK_RE = re.compile(
    r"(192\.168\.\d+\.\d+|10\.\d+\.\d+\.\d+|([0-9a-f]{2}:){5}[0-9a-f]{2}|WAAAGH|windows-simulation|stealthsurf|Klva3eXD|Vn286xLG)",
    re.IGNORECASE,
)
METATEXT_RE = re.compile(
    r"(в этой главе|в этом разделе|в таблице выше|в таблице ниже|приведенные значения|точкой отсчета служит|не трогать|в итоге сделали \d+)",
    re.IGNORECASE,
)
ORG_DASH_RE = re.compile(r"(?:^|\s)(?:---|--)(?:\s|$)")


def strip_inline_code(line: str) -> str:
    line = re.sub(r"=[^=]+=", "", line)
    line = re.sub(r"~[^~]+~", "", line)
    line = re.sub(r"\[\[[^\]]+\]\[([^\]]+)\]\]", r"\1", line)
    line = re.sub(r"\[\[[^\]]+\]\]", "", line)
    return line


def audit_post(post_path: Path, repo_root: Path, run_build: bool) -> dict:
    errors = []
    warnings = []
    if not post_path.is_file():
        return {"ok": False, "file": str(post_path), "errors": [f"file not found: {post_path}"], "warnings": []}

    raw = post_path.read_text(encoding="utf-8")
    lines = raw.splitlines()

    # 1. Frontmatter checks
    fm = {}
    for i, line in enumerate(lines[:30], 1):
        m = re.match(r"^#\+([a-zA-Z_]+)(?:\[\])?:\s*(.*)$", line)
        if m:
            k = m.group(1).lower()
            fm.setdefault(k, []).append((i, m.group(2).strip()))

    for req in ("title", "author", "date", "draft", "summary"):
        if req not in fm:
            errors.append(f"frontmatter: missing #+{req}:")
    if "description" in fm:
        errors.append("frontmatter: #+description: is broken in go-org; use #+summary:")
    if "cover" in fm:
        errors.append("frontmatter: #+cover: is broken in go-org (flat string only)")

    # 2. Line-by-line body checks
    in_block = False
    block_kind = ""
    code_defined_scripts = set()
    code_referenced_scripts = set()
    prev_caption = False
    images_found = []

    for i, line in enumerate(lines, 1):
        low = line.strip().lower()
        if low.startswith("#+begin_"):
            in_block = True
            block_kind = low.split()[0]
            prev_caption = False
            continue
        if low.startswith("#+end_"):
            in_block = False
            block_kind = ""
            prev_caption = False
            continue

        # AI unicode anywhere in file
        ai_hits = sorted(set(AI_UNICODE_RE.findall(line)))
        if ai_hits:
            codes = ", ".join(f"U+{ord(c):04X}" for c in ai_hits)
            errors.append(f"L{i}: AI typography unicode symbol(s): {codes}")

        # Personal/LAN leaks anywhere in file
        leak = LAN_LEAK_RE.search(line)
        if leak:
            errors.append(f"L{i}: possible personal/LAN leak: {leak.group(0)}")

        # Broken ATTR_HTML inline style
        if low.startswith("#+attr_html:") and ":style" in low and '"' in line:
            errors.append(f"L{i}: #+ATTR_HTML :style with quotes breaks in go-org; use :class")

        # Track scripts referenced vs defined inside code/export blocks
        if in_block:
            for m in re.finditer(r"(/usr/local/s?bin/[A-Za-z0-9._-]+)", line):
                sp = m.group(1)
                if f"<strong>{sp}</strong>" in line or line.strip().startswith(f"# {sp}"):
                    code_defined_scripts.add(sp)
                else:
                    code_referenced_scripts.add((i, sp))
            continue

        # Unresolved TODOs
        if re.match(r"^\s*#\s*TODO\b", line, re.IGNORECASE):
            errors.append(f"L{i}: unresolved TODO comment: {line.strip()}")

        # Checkboxes (visually broken in PaperMod)
        if re.match(r"^\s*[-+]\s+\[[ xX]\]\s+", line):
            warnings.append(f"L{i}: org checkbox renders as plain bullet in PaperMod")

        # Track #+CAPTION for images
        if low.startswith("#+caption:"):
            prev_caption = True
            continue

        # Image links [[file:/...]]
        img_m = re.match(r"^\s*\[\[file:(/[^\]]+\.(?:png|jpe?g|webp|gif|svg))\]\]\s*$", line, re.IGNORECASE)
        if img_m:
            rel_img = img_m.group(1)
            images_found.append(rel_img)
            disk_img = repo_root / "static" / rel_img.lstrip("/")
            if not disk_img.is_file():
                errors.append(f"L{i}: missing static asset: {disk_img}")
            if not prev_caption:
                warnings.append(f"L{i}: image without #+CAPTION: {rel_img}")
            prev_caption = False
            continue
        elif line.strip():
            prev_caption = False

        # Skip footnotes and directives for prose checks
        if low.startswith("#+") or re.match(r"^\[fn:[^\]]+\]\s+", line):
            continue

        # Org table checks
        if line.lstrip().startswith("|"):
            if line.lstrip().startswith("|-"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            # Header slash check (if next line is separator |---)
            if i < len(lines) and lines[i].lstrip().startswith("|-"):
                for c in cells:
                    if "/" in c and not any(k in c.lower() for k in ("мб/с", "мбит/с", "ssd/hdd", "i/o")):
                        warnings.append(f"L{i}: table header contains slash (possible mixed metrics): '{c}'")
            continue

        # Prose-only checks (strip inline code & links)
        prose = strip_inline_code(line)

        # Org em-dash / en-dash (--- or -- renders to Unicode dash in go-org)
        if ORG_DASH_RE.search(prose):
            errors.append(f"L{i}: org '---'/'--' renders as em/en-dash in go-org; use single '-'")

        # Metatext check
        mt = METATEXT_RE.search(prose)
        if mt:
            errors.append(f"L{i}: metatext phrase: '{mt.group(0)}'")

        # Second-person "ты" check (skip direct quotes in "...")
        prose_no_quotes = re.sub(r'"[^"]*"', "", prose)
        for m in SECOND_PERSON_RE.finditer(prose_no_quotes):
            tok = m.group(1).lower()
            if tok not in SECOND_PERSON_ALLOW:
                errors.append(f"L{i}: 2nd-person address ('{m.group(1)}') - use 1st-person or impersonal")

        # Parenthesis-pocket check (>32 chars outside code, skipping acronym expansions)
        for m in re.finditer(r"\(([^()]{33,})\)", prose):
            inner = m.group(1)
            if not re.match(r"^[A-Z][A-Za-z0-9 ,\-]+$", inner):
                warnings.append(f"L{i}: long parenthesis-pocket ({len(inner)} chars): '({inner})'")

    # Check referenced custom scripts are defined in the post
    for ln, sp in code_referenced_scripts:
        if sp not in code_defined_scripts and f"={sp}=" not in raw:
            errors.append(f"L{ln}: config references script not shown in post: {sp}")

    # 3. Optional Hugo build check
    build_ok = None
    if run_build:
        hugo_bin = shutil.which("hugo") or "/home/linuxbrew/.linuxbrew/bin/hugo"
        if not Path(hugo_bin).exists():
            errors.append("hugo binary not found")
            build_ok = False
        else:
            with tempfile.TemporaryDirectory(prefix="blog-audit-") as tmpd:
                proc = subprocess.run(
                    [hugo_bin, "-D", "--gc", "-d", tmpd],
                    cwd=str(repo_root),
                    capture_output=True,
                    text=True,
                )
                if proc.returncode != 0:
                    errors.append(f"hugo build failed: {proc.stderr.strip()[:300]}")
                    build_ok = False
                else:
                    build_ok = True

    return {
        "ok": len(errors) == 0,
        "file": str(post_path),
        "lines": len(lines),
        "images": len(images_found),
        "build_ok": build_ok,
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Audit a veschin/blog .org post.")
    ap.add_argument("post", help="Absolute or repo-relative path to .org post")
    ap.add_argument("--build", action="store_true", help="Also verify full Hugo -D build")
    args = ap.parse_args()

    post_path = Path(args.post).resolve()
    repo_root = Path("/home/veschin/work/blog").resolve()
    res = audit_post(post_path, repo_root, args.build)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
