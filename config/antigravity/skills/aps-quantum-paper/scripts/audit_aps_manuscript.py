#!/usr/bin/env python3
"""Root-scoped APS / REVTeX 4.2 / PRX Quantum manuscript auditor.

Audits reachable .tex files and active .bib/.bbl bibliographies from a document
root (or explicit fragment), separating hard build/citation errors, unresolved
author TODO markers, and advisory APS editorial/style hints.

Usage:
    python3 audit_aps_manuscript.py <root.tex-or-project-dir> [--strict-submission] [--all-bib]
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    path: str
    line: int
    severity: str  # ERROR, TODO, ADVISORY, INFO
    rule: str
    message: str

    def format(self) -> str:
        return f"{self.path}:{self.line}: [{self.severity}] {self.rule} — {self.message}"


ABBREV_FALSE_ENDS = (
    "e.g.",
    "i.e.",
    "cf.",
    "vs.",
    "al.",
    "etc.",
    "dr.",
    "prof.",
    "no.",
    "nos.",
    "vol.",
    "eq.",
    "eqs.",
    "fig.",
    "figs.",
    "sec.",
    "secs.",
    "ref.",
    "refs.",
)

BARE_SUBSCRIPTS = (
    "eff",
    "max",
    "min",
    "th",
    "opt",
    "tot",
    "init",
    "anc",
    "data",
    "log",
    "phys",
    "code",
    "circ",
    "coh",
    "avg",
    "ideal",
    "succ",
    "fail",
)

PROSE_ADVISORIES = (
    (r"\bdelv(?:e|es|ed|ing)\b", "Replace filler verb 'delve' with the direct technical action."),
    (r"\btapestry\b", "Avoid metaphorical 'tapestry' in APS prose."),
    (r"\btestament to\b", "Avoid promotional phrase 'testament to'."),
    (r"\bparadigm[- ]shift(?:ing)?\b", "Avoid hype phrase 'paradigm shift'; state quantitative impact."),
    (r"\bgroundbreaking\b", "Avoid promotional adjective 'groundbreaking'."),
    (r"\brevolution(?:ary|ize|izes|izing)\b", "Avoid promotional 'revolutionary/revolutionize'."),
    (r"\bit is worth noting that\b", "Cut throat-clearing phrase 'it is worth noting that'."),
    (r"\bneedless to say\b", "Cut filler phrase 'needless to say'."),
)

CITE_COMMANDS_RE = re.compile(
    r"\\(?:cite|citep|citet|citealt|citealp|citeauthor|citeyear|citeyearpar|citenum|onlinecite|nocite)\*?"
    r"(?:\s*\[[^\]]*\])*"
    r"\s*\{([^}]*)\}",
    flags=re.DOTALL,
)

REVTEX_INTERNAL_CITES = {
    "REVTEX42Control",
    "apsrev42Control",
    "REVTeX41Control",
    "apsrev41Control",
}

BOUNDARY_CMD_RE = re.compile(
    r"^\\(?:(?:sub)*section|paragraph|chapter|caption|item|begin\{(?:abstract|theorem|lemma|proposition|corollary|definition|proof|itemize|enumerate)\})\b"
)

VERBATIM_ENV_RE = re.compile(
    r"(\\begin\{(verbatim|Verbatim|lstlisting|minted)\})(.*?)(\\end\{\2\})",
    flags=re.DOTALL,
)


def is_unescaped_percent(text: str, pos: int) -> bool:
    """Return True if text[pos] == '%' is a comment start (even preceding backslashes)."""
    backslashes = 0
    k = pos - 1
    while k >= 0 and text[k] == "\\":
        backslashes += 1
        k -= 1
    return (backslashes % 2) == 0


def mask_inline_verb_on_line(line: str) -> str:
    """Replace inline \\verb<delim>...<delim> contents with spaces to preserve positions."""
    out: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        if line.startswith(r"\verb", i) and (i + 5 < n) and not line[i + 5].isalpha():
            k = i + 5
            if line[k] == "*" and k + 1 < n:
                k += 1
            delim = line[k]
            end = line.find(delim, k + 1)
            if end != -1:
                out.append("\\verb" + delim + (" " * (end - k - 1)) + delim)
                i = end + 1
                continue
        out.append(line[i])
        i += 1
    return "".join(out)


def preprocess_tex(raw_text: str) -> tuple[list[str], list[str], str, list[tuple[int, str]]]:
    """Return (raw_lines, stripped_lines, full_stripped_text, todo_comments).

    Masks verbatim blocks (preserving newlines) and strips unescaped % comments
    correctly (handling '\\\\ % comment' after table row breaks).
    """
    def _mask_env(m: re.Match[str]) -> str:
        inner = re.sub(r"[^\n]", " ", m.group(3))
        return m.group(1) + inner + m.group(4)

    masked_text = VERBATIM_ENV_RE.sub(_mask_env, raw_text)
    raw_lines = raw_text.splitlines()
    masked_lines = masked_text.splitlines()

    clean_lines: list[str] = []
    todo_comments: list[tuple[int, str]] = []

    for idx, mline in enumerate(masked_lines, start=1):
        v_line = mask_inline_verb_on_line(mline)
        comment_pos = -1
        for pos, ch in enumerate(v_line):
            if ch == "%" and is_unescaped_percent(v_line, pos):
                comment_pos = pos
                break
        if comment_pos != -1:
            clean_part = v_line[:comment_pos]
            raw_comment = raw_lines[idx - 1][comment_pos:] if idx - 1 < len(raw_lines) else ""
            if re.search(r"\bTODO\b|\bFIXME\b", raw_comment, flags=re.IGNORECASE):
                todo_comments.append((idx, raw_comment.strip()))
        else:
            clean_part = v_line
        clean_lines.append(clean_part)

    return raw_lines, clean_lines, "\n".join(clean_lines), todo_comments


def line_of_offset(text: str, offset: int) -> int:
    return text.count("\n", 0, max(0, offset)) + 1


def ends_with_sentence_break(prev_text: str) -> bool:
    stripped = prev_text.rstrip()
    if not stripped:
        return True
    if BOUNDARY_CMD_RE.match(stripped):
        return True
    low = stripped.lower()
    if any(low.endswith(tok) for tok in ABBREV_FALSE_ENDS):
        return False
    return stripped[-1] in ".?!"


def detect_documentclass(full_clean: str) -> tuple[str | None, set[str], int]:
    m = re.search(r"\\documentclass\s*(?:\[([^\]]*)\])?\s*\{([^}]+)\}", full_clean, flags=re.DOTALL)
    if not m:
        return None, set(), 1
    cls = m.group(2).strip()
    opts_raw = m.group(1) or ""
    opts = {re.sub(r"\s+", "", tok) for tok in opts_raw.split(",") if tok.strip()}
    return cls, opts, line_of_offset(full_clean, m.start())


def resolve_tex_tree(root_tex: pathlib.Path) -> tuple[list[pathlib.Path], list[Finding]]:
    """Follow literal \\input, \\include, and \\subfile from root_tex without cycles."""
    ordered: list[pathlib.Path] = []
    visited: set[pathlib.Path] = set()
    findings: list[Finding] = []
    base_dir = root_tex.parent

    include_re = re.compile(r"\\(?:input|include|subfile)\s*\{([^}]+)\}")

    def _visit(path: pathlib.Path) -> None:
        resolved = path.resolve()
        if resolved in visited or not path.exists():
            return
        visited.add(resolved)
        ordered.append(path)
        raw_text = path.read_text(encoding="utf-8", errors="replace")
        _, _, full_clean, _ = preprocess_tex(raw_text)
        for m in include_re.finditer(full_clean):
            arg = m.group(1).strip()
            ln = line_of_offset(full_clean, m.start())
            if "\\" in arg or "#" in arg:
                findings.append(
                    Finding(
                        str(path),
                        ln,
                        "INFO",
                        "unchecked-dynamic-input",
                        f"Dynamic input '{arg}' cannot be resolved statically; verify included file manually.",
                    )
                )
                continue
            cand = base_dir / arg
            if cand.suffix == "":
                cand_tex = cand.with_suffix(".tex")
                target = cand_tex if cand_tex.exists() else cand
            else:
                target = cand
            if not target.exists():
                findings.append(
                    Finding(
                        str(path),
                        ln,
                        "ERROR",
                        "missing-included-tex",
                        f"Included TeX file '{arg}' not found relative to {base_dir}.",
                    )
                )
            else:
                _visit(target)

    _visit(root_tex)
    return ordered, findings


def extract_bib_declarations_and_bibitems(
    tex_files: list[pathlib.Path], root_tex: pathlib.Path | None
) -> tuple[list[tuple[pathlib.Path, str, int, pathlib.Path]], set[str]]:
    """Return ([(resolved_bib_path, raw_name, line, declaring_tex)], manual_or_bbl_keys)."""
    declared_bibs: list[tuple[pathlib.Path, str, int, pathlib.Path]] = []
    seen_bib_paths: set[pathlib.Path] = set()
    manual_keys: set[str] = set()
    base_dir = root_tex.parent if root_tex is not None else tex_files[0].parent

    bib_cmd_re = re.compile(r"\\bibliography\s*\{([^}]+)\}")
    addbib_re = re.compile(r"\\addbibresource\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}")
    bibitem_re = re.compile(r"\\bibitem\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}")

    for tf in tex_files:
        raw_text = tf.read_text(encoding="utf-8", errors="replace")
        _, _, full_clean, _ = preprocess_tex(raw_text)
        for m in bib_cmd_re.finditer(full_clean):
            ln = line_of_offset(full_clean, m.start())
            for item in m.group(1).split(","):
                name = item.strip()
                if not name or name.endswith("Notes"):
                    continue
                bpath = base_dir / (name if name.endswith(".bib") else f"{name}.bib")
                if bpath.resolve() not in seen_bib_paths:
                    seen_bib_paths.add(bpath.resolve())
                    declared_bibs.append((bpath, name, ln, tf))
        for m in addbib_re.finditer(full_clean):
            ln = line_of_offset(full_clean, m.start())
            name = m.group(1).strip()
            if name:
                bpath = base_dir / (name if name.endswith(".bib") else f"{name}.bib")
                if bpath.resolve() not in seen_bib_paths:
                    seen_bib_paths.add(bpath.resolve())
                    declared_bibs.append((bpath, name, ln, tf))
        for m in bibitem_re.finditer(full_clean):
            k = m.group(1).strip()
            if k and k not in REVTEX_INTERNAL_CITES:
                manual_keys.add(k)

    # Also read <root>.bbl ONLY when no .bib database is declared or all declared .bibs are absent
    if root_tex is not None:
        bbl_path = root_tex.with_suffix(".bbl")
        any_existing_bib = any(bp.exists() for bp, _, _, _ in declared_bibs)
        if bbl_path.exists() and not any_existing_bib:
            bbl_text = bbl_path.read_text(encoding="utf-8", errors="replace")
            for m in bibitem_re.finditer(bbl_text):
                k = m.group(1).strip()
                if k and k not in REVTEX_INTERNAL_CITES:
                    manual_keys.add(k)

    return declared_bibs, manual_keys


def scan_balanced(text: str, pos: int, open_ch: str, close_ch: str) -> tuple[str, int]:
    """Read balanced {...} starting at text[pos] == open_ch."""
    depth = 0
    i = pos
    n = len(text)
    start = pos + 1
    while i < n:
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return text[start:i], i + 1
        i += 1
    return text[start:], n


def parse_bib_value(text: str, pos: int, strings: dict[str, str]) -> tuple[str, int]:
    """Parse a BibTeX value expression (braces, quotes, numbers, or @string concat '#')."""
    parts: list[str] = []
    n = len(text)
    i = pos
    while i < n:
        while i < n and text[i].isspace():
            i += 1
        if i >= n:
            break
        ch = text[i]
        if ch == "{":
            val, i = scan_balanced(text, i, "{", "}")
            parts.append(val)
        elif ch == '"':
            i += 1
            buf: list[str] = []
            brace_depth = 0
            while i < n:
                c = text[i]
                if c == "\\" and i + 1 < n:
                    buf.append(text[i : i + 2])
                    i += 2
                    continue
                if c == "{":
                    brace_depth += 1
                elif c == "}" and brace_depth > 0:
                    brace_depth -= 1
                elif c == '"' and brace_depth == 0:
                    i += 1
                    break
                buf.append(c)
                i += 1
            parts.append("".join(buf))
        else:
            m_tok = re.match(r"[A-Za-z0-9_.:-]+", text[i:])
            if not m_tok:
                break
            tok = m_tok.group(0)
            i += len(tok)
            if tok.isdigit():
                parts.append(tok)
            else:
                parts.append(strings.get(tok.lower(), tok))

        while i < n and text[i].isspace():
            i += 1
        if i < n and text[i] == "#":
            i += 1
            continue
        break
    return "".join(parts).strip(), i


def parse_bib_files(bib_paths: list[pathlib.Path]) -> tuple[dict[str, dict[str, str]], list[Finding]]:
    """Parse .bib entries accurately (@type{...} and @type(...), @string, top-level fields)."""
    entries: dict[str, dict[str, str]] = {}
    findings: list[Finding] = []
    strings: dict[str, str] = {
        "jan": "January", "feb": "February", "mar": "March", "apr": "April",
        "may": "May", "jun": "June", "jul": "July", "aug": "August",
        "sep": "September", "oct": "October", "nov": "November", "dec": "December",
    }
    entry_head_re = re.compile(r"@([A-Za-z]+)\s*([{(])")

    for bib_path in bib_paths:
        if not bib_path.exists():
            continue
        text = bib_path.read_text(encoding="utf-8", errors="replace")
        rel = str(bib_path)
        pos = 0
        n = len(text)
        while pos < n:
            m = entry_head_re.search(text, pos)
            if not m:
                break
            etype = m.group(1).lower()
            open_delim = m.group(2)
            close_delim = "}" if open_delim == "{" else ")"
            line_no = line_of_offset(text, m.start())
            body, next_pos = scan_balanced(text, m.end() - 1, open_delim, close_delim)
            pos = next_pos

            if etype in {"comment", "preamble"}:
                continue
            if etype == "string":
                m_eq = re.match(r"\s*([A-Za-z0-9_.:-]+)\s*=\s*", body)
                if m_eq:
                    sname = m_eq.group(1).lower()
                    sval, _ = parse_bib_value(body, m_eq.end(), strings)
                    strings[sname] = sval
                continue

            comma_idx = body.find(",")
            if comma_idx == -1:
                continue
            key = body[:comma_idx].strip()
            if not key:
                continue

            fields: dict[str, str] = {"_type": etype, "_file": rel, "_line": str(line_no)}
            fpos = comma_idx + 1
            blen = len(body)
            while fpos < blen:
                while fpos < blen and (body[fpos].isspace() or body[fpos] == ","):
                    fpos += 1
                if fpos >= blen:
                    break
                m_fname = re.match(r"([A-Za-z_][A-Za-z0-9_.:-]*)\s*=\s*", body[fpos:])
                if not m_fname:
                    break
                fname = m_fname.group(1).lower()
                fval, fpos = parse_bib_value(body, fpos + m_fname.end(), strings)
                if fval:
                    fields[fname] = fval

            if key in entries:
                findings.append(
                    Finding(rel, line_no, "ADVISORY", "bib-duplicate-key", f"Duplicate BibTeX key '{key}'.")
                )
            entries[key] = fields

    return entries, findings


def strip_nested_math_envs(body: str) -> str:
    """Mask nested inner math blocks (split, aligned, cases, matrix) to check outer punctuation."""
    nested_re = re.compile(
        r"\\begin\{(?:split|aligned|alignedat|gathered|cases|dcases|[pbvBV]?matrix)\}(.*?)\\end\{(?:split|aligned|alignedat|gathered|cases|dcases|[pbvBV]?matrix)\}",
        flags=re.DOTALL,
    )
    # Keep inner content so trailing punctuation inside a final nested split/cases is still visible!
    return nested_re.sub(lambda m: m.group(1), body)


def ends_with_equation_punctuation(cleaned_body: str) -> bool:
    if not cleaned_body:
        return True
    last = cleaned_body[-1]
    if last in ",.;:?":
        return True
    if last == "!":
        # Avoid mistaking factorial 'n!' or ')!' for sentence punctuation
        if len(cleaned_body) >= 2 and (cleaned_body[-2].isalnum() or cleaned_body[-2] in ")]}"):
            return False
        return True
    if re.search(r"[,.;:?]\}+$", cleaned_body[-5:]):
        return True
    return False


def audit_single_tex(
    tex_path: pathlib.Path,
    is_revtex: bool,
) -> tuple[list[Finding], list[tuple[str, int, str]], bool]:
    """Return (findings, cited_keys[(key, line, path)], has_nonempty_data_availability)."""
    findings: list[Finding] = []
    cited_keys: list[tuple[str, int, str]] = []
    rel = str(tex_path)

    raw_text = tex_path.read_text(encoding="utf-8", errors="replace")
    raw_lines, clean_lines, full_clean, todo_comments = preprocess_tex(raw_text)

    for ln, comment_txt in todo_comments:
        findings.append(
            Finding(rel, ln, "TODO", "author-todo-comment", f"Unresolved comment marker: {comment_txt[:90]}")
        )

    # 1. Multiline preamble checks (class & packages)
    doc_cls, doc_opts, doc_line = detect_documentclass(full_clean)
    if doc_cls in {"revtex4-2", "revtex4-1"}:
        bad_opts = doc_opts & {"prxquantum", "prxq"}
        if bad_opts:
            findings.append(
                Finding(
                    rel,
                    doc_line,
                    "ERROR",
                    "revtex-class-option",
                    f"Invalid {doc_cls} option {sorted(bad_opts)}; use 'prx' for PRX Quantum.",
                )
            )

    for m_pkg in re.finditer(r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", full_clean, flags=re.DOTALL):
        pkg_line = line_of_offset(full_clean, m_pkg.start())
        pkgs = {p.strip() for p in m_pkg.group(1).split(",") if p.strip()}
        if is_revtex and (pkgs & {"caption", "subcaption"}):
            findings.append(
                Finding(
                    rel,
                    pkg_line,
                    "ERROR",
                    "revtex-incompatible-pkg",
                    "Never load 'caption' or 'subcaption' with REVTeX; use '\\usepackage[caption=false]{subfig}'.",
                )
            )
        if "physics" in pkgs:
            findings.append(
                Finding(
                    rel,
                    pkg_line,
                    "ADVISORY",
                    "legacy-physics-pkg",
                    "Legacy 'physics' package conflicts with quantikz2; prefer mathtools '\\DeclarePairedDelimiter'.",
                )
            )

    # 2. Multiline citation extraction (supports natbib optional notes & REVTeX '*key' merges)
    for m_cite in CITE_COMMANDS_RE.finditer(full_clean):
        cite_line = line_of_offset(full_clean, m_cite.start())
        raw_arg = m_cite.group(1)
        if raw_arg.strip() == "*":
            continue
        for raw_key in raw_arg.split(","):
            k = raw_key.strip()
            if k.startswith("*"):
                k = k[1:].strip()
            if not k or k in REVTEX_INTERNAL_CITES:
                continue
            if "TODO" in k.upper():
                findings.append(
                    Finding(rel, cite_line, "TODO", "unresolved-citation", f"Unresolved citation placeholder '{k}'.")
                )
            else:
                cited_keys.append((k, cite_line, rel))

    # 3. Line-by-line syntax & APS editorial checks (comment-only lines stay transparent!)
    novel_lines: list[int] = []
    prev_context = ""

    for idx, clean in enumerate(clean_lines, start=1):
        raw_stripped = raw_lines[idx - 1].strip() if idx - 1 < len(raw_lines) else ""
        stripped = clean.strip()

        if not stripped:
            # Blank line in raw source resets paragraph context; comment-only line does NOT!
            if not raw_stripped:
                prev_context = ""
            continue

        if r"\begin{eqnarray" in clean:
            findings.append(
                Finding(rel, idx, "ERROR", "no-eqnarray", "Replace 'eqnarray' with AMS 'align' or 'equation'.")
            )
        if "$$" in clean:
            findings.append(
                Finding(
                    rel,
                    idx,
                    "ERROR",
                    "no-double-dollar",
                    "Replace '$$' display math with '\\begin{equation}' or '\\[...\\]'.",
                )
            )

        if is_revtex and re.search(r"\(\s*Color\s+online\s*\)", clean, flags=re.IGNORECASE):
            findings.append(
                Finding(rel, idx, "ADVISORY", "obsolete-color-online", "Remove obsolete '(Color online)' caption prefix.")
            )

        for m_eq_ref in re.finditer(r"(?<!\()\\ref\{(eq:[^}]+)\}", clean):
            findings.append(
                Finding(
                    rel,
                    idx,
                    "ADVISORY",
                    "use-eqref",
                    f"Prefer '\\eqref{{{m_eq_ref.group(1)}}}' over bare '\\ref{{{m_eq_ref.group(1)}}}' for APS parenthesized equation numbers.",
                )
            )

        if re.search(
            r"\b(?:Eq|Eqs|Fig|Figs|Sec|Secs|Ref|Refs)\.\s+\\(?:eqref|ref|cite|onlinecite)\b", clean
        ) or re.search(
            r"\b(?:Equation|Figure|Section|Table|Appendix|Reference|Theorem|Lemma|Proposition|Corollary)\s+\\(?:eqref|ref|cite)\b",
            clean,
        ):
            findings.append(
                Finding(
                    rel,
                    idx,
                    "ADVISORY",
                    "missing-nonbreaking-space",
                    "Use '~' before \\eqref, \\ref, or \\cite (e.g., 'Eq.~\\eqref{...}', 'Fig.~\\ref{...}').",
                )
            )

        # Sentence-start vs mid-sentence APS abbreviation heuristics
        if not BOUNDARY_CMD_RE.match(stripped):
            if ends_with_sentence_break(prev_context):
                m_start_abbr = re.match(r"^(Eqs?\.|Figs?\.|Secs?\.|Refs?\.)(?=[~\s])", stripped)
                if m_start_abbr:
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "ADVISORY",
                            "aps-sentence-start-abbrev",
                            f"Spell out '{m_start_abbr.group(1)}' at sentence start (Physical Review style).",
                        )
                    )

            for m_intra in re.finditer(r"([.?!])\s+(Eqs?\.|Figs?\.|Secs?\.|Refs?\.)(?=[~\s])", clean):
                prefix = clean[: m_intra.start(1) + 1]
                if not any(prefix.lower().endswith(tok) for tok in ABBREV_FALSE_ENDS):
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "ADVISORY",
                            "aps-sentence-start-abbrev",
                            f"Spell out '{m_intra.group(2)}' at sentence start (Physical Review style).",
                        )
                    )

            for m_mid in re.finditer(r"(?<![.?!]\s)\b(Equations?|Figures?|Sections?)~\\(?:eqref|ref)\b", clean):
                start_pos = m_mid.start(1)
                before_on_line = clean[:start_pos].strip()
                at_sentence_start = (not before_on_line) and ends_with_sentence_break(prev_context)
                if not at_sentence_start:
                    findings.append(
                        Finding(
                            rel,
                            idx,
                            "ADVISORY",
                            "aps-midsentence-abbrev",
                            f"Abbreviate mid-sentence '{m_mid.group(1)}' to Eq./Eqs., Fig./Figs., or Sec./Secs. per APS style.",
                        )
                    )

        # Advisory descriptive-subscript check (never blind-edit if two italic indices intended!)
        sub_pat = r"_\{(" + "|".join(BARE_SUBSCRIPTS) + r")\}"
        for m_sub in re.finditer(sub_pat, clean):
            sub_word = m_sub.group(1)
            findings.append(
                Finding(
                    rel,
                    idx,
                    "ADVISORY",
                    "roman-subscript",
                    f"If '_{{{sub_word}}}' is a word/label (not multiple italic indices), set upright: '_{{\\mathrm{{{sub_word}}}}}'.",
                )
            )

        for pat, msg in PROSE_ADVISORIES:
            if re.search(pat, clean, flags=re.IGNORECASE):
                findings.append(Finding(rel, idx, "ADVISORY", "editorial-prose", msg))

        novel_matches = re.findall(r"\bnovel\b", clean, flags=re.IGNORECASE)
        if novel_matches:
            novel_lines.extend([idx] * len(novel_matches))

        prev_context = stripped

    if len(novel_lines) >= 2:
        findings.append(
            Finding(
                rel,
                novel_lines[0],
                "ADVISORY",
                "overused-novel",
                f"'novel' appears {len(novel_lines)} times (lines {novel_lines}); specify the exact new mechanism instead.",
            )
        )

    # 4. Outer display-math punctuation check (including \[...\])
    eq_patterns = [
        re.compile(r"\\begin\{(equation\*?|align\*?|gather\*?|multline\*?)\}(.*?)\\end\{\1\}", flags=re.DOTALL),
        re.compile(r"(\\\[)(.*?)(\\\])", flags=re.DOTALL),
    ]
    for pat in eq_patterns:
        for m_eq in pat.finditer(full_clean):
            env_name = m_eq.group(1)
            env_body = strip_nested_math_envs(m_eq.group(2))
            end_line = line_of_offset(full_clean, m_eq.end())
            cleaned_body = re.sub(r"\\(?:label|tag)\{[^}]*\}", "", env_body)
            cleaned_body = re.sub(r"\\(?:nonumber|notag)\b", "", cleaned_body)
            cleaned_body = re.sub(r"(?:\\[,;:!]|\\quad|\\qquad|\s)+$", "", cleaned_body)
            if cleaned_body and not ends_with_equation_punctuation(cleaned_body):
                findings.append(
                    Finding(
                        rel,
                        end_line,
                        "ADVISORY",
                        "equation-punctuation",
                        f"Displayed math '{env_name}' ends without ',' or '.' (verify sentence grammar in surrounding prose).",
                    )
                )

    # 5. Check for genuine Data Availability heading with non-empty body
    has_da = False
    m_da = re.search(
        r"\\(?:sub)*section\*?\s*\{\s*Data\s+Availability(?:\s+Statement)?\s*\}(.*?)(?=\\(?:sub)*section|\\appendix|\\bibliography|\\begin\{thebibliography\}|\\end\{document\}|\Z)",
        full_clean,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if m_da and m_da.group(1).strip():
        has_da = True

    return findings, cited_keys, has_da


def discover_roots_in_dir(directory: pathlib.Path) -> tuple[list[pathlib.Path], list[pathlib.Path]]:
    """Return (root_tex_files, orphan_fragments_if_no_roots)."""
    candidates = sorted(
        p
        for p in directory.rglob("*.tex")
        if "tikzlibraryquantikz" not in p.name and not any(part.startswith(".") for part in p.relative_to(directory).parts)
    )
    roots: list[pathlib.Path] = []
    for p in candidates:
        raw = p.read_text(encoding="utf-8", errors="replace")
        _, _, full_clean, _ = preprocess_tex(raw)
        cls, _, _ = detect_documentclass(full_clean)
        if cls is not None:
            roots.append(p)
    if roots:
        return roots, []
    return [], candidates


def audit_root(
    root_tex: pathlib.Path,
    strict_submission: bool,
    all_bib: bool,
) -> tuple[str, list[Finding]]:
    raw_root = root_tex.read_text(encoding="utf-8", errors="replace")
    _, _, root_clean, _ = preprocess_tex(raw_root)
    doc_cls, doc_opts, _ = detect_documentclass(root_clean)
    is_revtex = doc_cls in {"revtex4-2", "revtex4-1"}
    requires_titles = is_revtex and bool(doc_opts & {"prx", "rmp"} or "longbibliography" in doc_opts or doc_cls == "revtex4-2")

    tex_tree, tree_findings = resolve_tex_tree(root_tex)
    findings: list[Finding] = list(tree_findings)
    all_cites: list[tuple[str, int, str]] = []
    any_data_availability = False

    for tf in tex_tree:
        f_list, cites, has_da = audit_single_tex(tf, is_revtex=is_revtex)
        findings.extend(f_list)
        all_cites.extend(cites)
        if has_da:
            any_data_availability = True

    if is_revtex and r"\end{document}" in root_clean and not any_data_availability:
        sev = "ERROR" if strict_submission else "TODO"
        findings.append(
            Finding(
                str(root_tex),
                1,
                sev,
                "missing-data-availability",
                "No non-empty '\\section*{Data Availability}' section found in reachable manuscript files.",
            )
        )

    declared_bibs, manual_keys = extract_bib_declarations_and_bibitems(tex_tree, root_tex)
    existing_bibs: list[pathlib.Path] = []
    for bpath, raw_name, ln, decl_tex in declared_bibs:
        if bpath.exists():
            existing_bibs.append(bpath)
        elif not manual_keys:
            findings.append(
                Finding(
                    str(decl_tex),
                    ln,
                    "ERROR",
                    "missing-bib-database",
                    f"Declared bibliography '{raw_name}' ({bpath.name}) does not exist and no fallback .bbl/\\bibitem found.",
                )
            )

    bib_entries, bib_findings = parse_bib_files(existing_bibs)
    findings.extend(bib_findings)
    known_keys = set(bib_entries.keys()) | manual_keys

    if all_cites and not declared_bibs and not manual_keys:
        findings.append(
            Finding(
                str(root_tex),
                1,
                "ERROR",
                "no-bibliography-source",
                f"Manuscript cites {len({k for k, _, _ in all_cites})} key(s) but declares no \\bibliography, \\addbibresource, or \\bibitem.",
            )
        )
    else:
        for key, ln, tex_rel in all_cites:
            if key not in known_keys:
                findings.append(
                    Finding(
                        tex_rel,
                        ln,
                        "ERROR",
                        "undefined-citation",
                        f"Citation key '{key}' is not defined in reachable bibliography sources.",
                    )
                )

    # Check metadata on cited entries (or all entries if --all-bib)
    keys_to_inspect = set(bib_entries.keys()) if all_bib else ({k for k, _, _ in all_cites} & set(bib_entries.keys()))
    for key in sorted(keys_to_inspect):
        meta = bib_entries[key]
        if meta.get("_type") == "article":
            if "title" not in meta:
                sev = "ERROR" if (requires_titles and strict_submission) else ("ERROR" if "prx" in doc_opts else "ADVISORY")
                findings.append(
                    Finding(
                        meta["_file"],
                        int(meta["_line"]),
                        sev,
                        "bib-missing-title",
                        f"Cited @article '{key}' has missing or empty 'title' field.",
                    )
                )
            if not ({"doi", "eprint", "url"} & set(meta.keys())):
                findings.append(
                    Finding(
                        meta["_file"],
                        int(meta["_line"]),
                        "INFO",
                        "bib-missing-doi",
                        f"Cited @article '{key}' has no 'doi', 'eprint', or 'url' field.",
                    )
                )

    scope_desc = (
        f"root={root_tex} (class={doc_cls or 'none'}, {len(tex_tree)} reachable .tex, "
        f"{len(existing_bibs)}/{len(declared_bibs)} .bib, {len(manual_keys)} manual/bbl keys)"
    )
    return scope_desc, findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Root-scoped APS / REVTeX 4.2 / PRX Quantum manuscript auditor.")
    parser.add_argument("target", type=pathlib.Path, help="Path to root .tex file, .tex fragment, or project directory.")
    parser.add_argument(
        "--strict-submission",
        action="store_true",
        help="Fail on unresolved TODO markers and missing Data Availability / article titles.",
    )
    parser.add_argument(
        "--all-bib",
        action="store_true",
        help="Check metadata on uncited entries in declared .bib files as well as cited entries.",
    )
    args = parser.parse_args()

    if not args.target.exists():
        print(f"Error: path does not exist: {args.target}", file=sys.stderr)
        return 2

    all_findings: list[Finding] = []
    scopes: list[str] = []

    if args.target.is_file():
        if args.target.suffix == ".tex":
            raw = args.target.read_text(encoding="utf-8", errors="replace")
            _, _, clean_txt, _ = preprocess_tex(raw)
            cls, _, _ = detect_documentclass(clean_txt)
            if cls is not None:
                desc, f_list = audit_root(args.target, args.strict_submission, args.all_bib)
                scopes.append(desc)
                all_findings.extend(f_list)
            else:
                f_list, cites, _ = audit_single_tex(args.target, is_revtex=True)
                scopes.append(f"fragment={args.target} (style/syntax only; {len(cites)} citation refs not bib-checked without root)")
                all_findings.extend(f_list)
        elif args.target.suffix == ".bib":
            entries, f_list = parse_bib_files([args.target])
            for key, meta in sorted(entries.items()):
                if meta.get("_type") == "article" and "title" not in meta:
                    f_list.append(
                        Finding(meta["_file"], int(meta["_line"]), "ERROR", "bib-missing-title", f"@article '{key}' missing non-empty 'title'.")
                    )
            scopes.append(f"bib-only={args.target} ({len(entries)} entries)")
            all_findings.extend(f_list)
        else:
            print(f"Unsupported target file (expected .tex or .bib): {args.target}", file=sys.stderr)
            return 2
    else:
        roots, fragments = discover_roots_in_dir(args.target)
        if roots:
            # Audit REVTeX roots primarily; audit non-REVTeX roots only if no REVTeX root exists
            revtex_roots = [
                r
                for r in roots
                if detect_documentclass(preprocess_tex(r.read_text(encoding="utf-8", errors="replace"))[2])[0]
                in {"revtex4-2", "revtex4-1"}
            ]
            selected_roots = revtex_roots if revtex_roots else roots
            for r in selected_roots:
                desc, f_list = audit_root(r, args.strict_submission, args.all_bib)
                scopes.append(desc)
                all_findings.extend(f_list)
        elif fragments:
            for frag in fragments:
                f_list, _, _ = audit_single_tex(frag, is_revtex=True)
                all_findings.extend(f_list)
            scopes.append(f"incomplete-fragments={args.target} ({len(fragments)} .tex fragments, no \\documentclass root found)")
            if args.strict_submission:
                all_findings.append(
                    Finding(str(args.target), 1, "ERROR", "no-document-root", "No \\documentclass root found in directory.")
                )
        else:
            print(f"INCOMPLETE: No .tex or .bib files found under {args.target}", file=sys.stderr)
            return 2

    sev_rank = {"ERROR": 0, "TODO": 1, "ADVISORY": 2, "INFO": 3}
    all_findings.sort(key=lambda f: (f.path, f.line, sev_rank.get(f.severity, 4)))

    counts = {"ERROR": 0, "TODO": 0, "ADVISORY": 0, "INFO": 0}
    for s in scopes:
        print(f"Checked scope: {s}")
    for f in all_findings:
        counts[f.severity] = counts.get(f.severity, 0) + 1
        print(f.format())

    print(
        f"\nAPS Audit Summary: {counts['ERROR']} ERROR (build/bib), "
        f"{counts['TODO']} TODO (unresolved author items), "
        f"{counts['ADVISORY']} ADVISORY (editorial/style), "
        f"{counts['INFO']} INFO"
    )
    if counts["ERROR"] > 0:
        return 1
    if args.strict_submission and counts["TODO"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
