# -*- coding: utf-8 -*-
"""Compile paper/paper.md + paper/paper.bib + paper/figures/ into a crisp publication PDF.

Renders clean academic print HTML (with resolved BibTeX citations, embedded 300 DPI PNG
figures as file URIs, crisp serif/sans typography, styled tables, and page margins) and
prints to PDF via Microsoft Edge headless (or Chrome), then verifies page count via PyMuPDF.

Usage:
    python tools/build_preprint_pdf.py
"""

from __future__ import annotations

import html
import re
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Tuple

ROOT = Path(__file__).resolve().parent.parent
PAPER_DIR = ROOT / "paper"
MD_PATH = PAPER_DIR / "paper.md"
BIB_PATH = PAPER_DIR / "paper.bib"


def read_version() -> str:
    txt = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    m = re.search(r'^version\s*=\s*"([^"]+)"', txt, re.M)
    return m.group(1) if m else "7.6.0"


def parse_bibtex(bib_text: str) -> Dict[str, Dict[str, str]]:
    entries: Dict[str, Dict[str, str]] = {}
    for m in re.finditer(r"@(\w+)\s*\{\s*([^,\s]+)\s*,(.*?)\n\}", bib_text, re.S):
        etype, key, body = m.group(1).lower(), m.group(2).strip(), m.group(3)
        fields: Dict[str, str] = {"_type": etype}
        for fm in re.finditer(r"(\w+)\s*=\s*\{([^}]*)\}", body):
            fields[fm.group(1).lower()] = re.sub(r"\s+", " ", fm.group(2).strip())
        entries[key] = fields
    return entries


def format_citation_short(key: str, bib: Dict[str, Dict[str, str]]) -> str:
    e = bib.get(key)
    if not e:
        return key
    authors = [a.strip() for a in e.get("author", key).split(" and ")]
    surnames = [a.split(",")[0].strip() if "," in a else a.split()[-1] for a in authors]
    if len(surnames) == 1:
        who = surnames[0]
    elif len(surnames) == 2:
        who = f"{surnames[0]} & {surnames[1]}"
    else:
        who = f"{surnames[0]} et al."
    return f"{who}, {e.get('year', '')}".strip(", ")


def format_reference_html(key: str, bib: Dict[str, Dict[str, str]]) -> str:
    e = bib.get(key, {})
    author = html.escape(e.get("author", key))
    year = html.escape(e.get("year", ""))
    title = html.escape(e.get("title", ""))
    venue = html.escape(e.get("journal") or e.get("booktitle") or "")
    vol = html.escape(e.get("volume", ""))
    num = html.escape(e.get("number", ""))
    pages = html.escape(e.get("pages", "").replace("--", "–"))
    doi = html.escape(e.get("doi", ""))
    parts = [f"{author} ({year}). {title}."]
    if venue:
        v = f"<em>{venue}</em>"
        if vol:
            v += f", {vol}" + (f"({num})" if num else "")
        if pages:
            v += f", {pages}"
        parts.append(v + ".")
    if doi:
        parts.append(f"DOI: <code>{doi}</code>.")
    return " ".join(parts)


def render_inline(text: str, bib: Dict[str, Dict[str, str]], cited: List[str]) -> str:
    # Escape HTML first, then convert inline markdown + citations + simple math symbols
    s = html.escape(text)

    # Citations [@a; @b]
    def _cite(m: re.Match) -> str:
        keys = [k.strip().lstrip("@") for k in m.group(1).split(";")]
        out = []
        for k in keys:
            if k not in cited:
                cited.append(k)
            out.append(html.escape(format_citation_short(k, bib)))
        return "(" + "; ".join(out) + ")"

    s = re.sub(r"\[(@[^\]]+)\]", _cite, s)
    # Inline math $...$ -> styled italic span with unicode cleanup
    def _math(m: re.Match) -> str:
        inner = m.group(1)
        reps = [
            (r"\mathcal{N}", "N"),
            (r"\hat{\phi}_{\text{MP}}", "φ̂<sub>MP</sub>"),
            (r"\hat{\phi}_{\text{corr}}", "φ̂<sub>corr</sub>"),
            (r"\hat{\phi}_{\text{within}}", "φ̂<sub>within</sub>"),
            (r"\hat{\phi}_{\text{global}}", "φ̂<sub>global</sub>"),
            (r"\hat{\phi}", "φ̂"),
            (r"\phi_{\text{within}}", "φ<sub>within</sub>"),
            (r"\phi_{\text{sb}}", "φ<sub>sb</sub>"),
            (r"\phi_{\Delta y}", "φ<sub>Δy</sub>"), (r"\phi", "φ"),
            (r"\rho_{\text{active}}", "ρ<sub>active</sub>"), (r"\rho", "ρ"),
            (r"\sigma_y", "σ<sub>y</sub>"), (r"\sigma", "σ"),
            (r"\Delta\text{BIC}_{\text{hinge vs quad}}", "ΔBIC<sub>hinge vs quad</sub>"),
            (r"\Delta\text{BIC}", "ΔBIC"),
            (r"H_{0,\text{quad}}", "H<sub>0,quad</sub>"),
            (r"p_{\text{raw}}", "p<sub>raw</sub>"),
            (r"p_{\text{block-perm}}", "p<sub>block-perm</sub>"),
            (r"p_{\text{quad}}", "p<sub>quad</sub>"),
            (r"\hat{\Sigma}_e = L L^\top", "Σ̂<sub>e</sub> = L L<sup>T</sup>"),
            (r"\times", "×"),
            (r"\Delta", "Δ"), (r"\tilde{v}_i", "ṽ<sub>i</sub>"),
            (r"\ge", "≥"), (r"\le", "≤"), (r"\pm", "±"), (r"\in", "∈"),
            (r"\approx", "≈"), (r"\text{F1}", "F1"), (r"\text{ or }", " or "),
            (r"\min", "min"), (r"\max", "max"), (r"\,", " "),
            (r"T_{\log}", "T<sub>log</sub>"), (r"T_0", "T<sub>0</sub>"),
            (r"p_{\text{screen}}", "p<sub>screen</sub>"), (r"p_{\text{adj}}", "p<sub>adj</sub>"),
            (r"y_{i-1}", "y<sub>i-1</sub>"), (r"y_i", "y<sub>i</sub>"),
            (r"x_i", "x<sub>i</sub>"), (r"_{i=1}^n", "<sub>i=1..n</sub>"),
            (r"\{", "{"), (r"\}", "}"),
        ]
        for a, b in reps:
            inner = inner.replace(a, b)
        return f'<span class="math">{inner}</span>'

    s = re.sub(r"\$([^$]+)\$", _math, s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
    return s


def md_to_html(md_text: str, bib: Dict[str, Dict[str, str]]) -> Tuple[Dict[str, str], str, List[str]]:
    # Strip YAML frontmatter
    meta: Dict[str, str] = {"title": "UNIVERSAL_LOG", "date": "", "author": "Zackary Drasse-Ménard (FindPrint)"}
    body = md_text
    if md_text.startswith("---\n"):
        end = md_text.find("\n---\n", 4)
        if end != -1:
            fm = md_text[4:end]
            body = md_text[end + 5 :]
            mt = re.search(r"^title:\s*['\"]?(.+?)['\"]?\s*$", fm, re.M)
            md_d = re.search(r"^date:\s*(.+)$", fm, re.M)
            if mt:
                meta["title"] = mt.group(1).strip()
            if md_d:
                meta["date"] = md_d.group(1).strip()

    lines = body.splitlines()
    out: List[str] = []
    cited: List[str] = []
    i, n = 0, len(lines)

    while i < n:
        ln = lines[i].rstrip()
        if not ln.strip():
            i += 1
            continue
        # Headings
        hm = re.match(r"^(#{1,3})\s+(.*)$", ln)
        if hm:
            lvl = len(hm.group(1))
            txt = hm.group(2).strip()
            if txt.lower() == "references":
                i += 1
                continue
            out.append(f"<h{lvl + 1}>{render_inline(txt, bib, cited)}</h{lvl + 1}>")
            i += 1
            continue
        # Image ![caption](path)
        im = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", ln)
        if im:
            cap, rel = im.group(1), im.group(2)
            img_path = (PAPER_DIR / rel).resolve().as_uri()
            out.append(
                f'<figure><img src="{img_path}" alt="{html.escape(cap)}">'
                f"<figcaption>{render_inline(cap, bib, cited)}</figcaption></figure>"
            )
            i += 1
            continue
        # Markdown table
        if ln.startswith("|") and i + 1 < n and re.match(r"^\|[\s:|-]+\|$", lines[i + 1].strip()):
            hdr = [c.strip() for c in ln.strip("|").split("|")]
            i += 2
            rows_html = []
            while i < n and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows_html.append(
                    "<tr>" + "".join(f"<td>{render_inline(c, bib, cited)}</td>" for c in cells) + "</tr>"
                )
                i += 1
            thead = "<tr>" + "".join(f"<th>{render_inline(c, bib, cited)}</th>" for c in hdr) + "</tr>"
            out.append(f"<table><thead>{thead}</thead><tbody>{''.join(rows_html)}</tbody></table>")
            continue
        # Unordered or ordered list
        if re.match(r"^([-*]|\d+\.)\s+", ln):
            is_ol = bool(re.match(r"^\d+\.\s+", ln))
            tag = "ol" if is_ol else "ul"
            items = []
            while i < n and re.match(r"^([-*]|\d+\.)\s+", lines[i].strip()):
                item_txt = re.sub(r"^([-*]|\d+\.)\s+", "", lines[i].strip())
                items.append(f"<li>{render_inline(item_txt, bib, cited)}</li>")
                i += 1
            out.append(f"<{tag}>{''.join(items)}</{tag}>")
            continue
        # Paragraph
        para = [ln.strip()]
        i += 1
        while i < n and lines[i].strip() and not re.match(r"^(#{1,3}\s+|!\[|\||[-*]\s+|\d+\.\s+)", lines[i].strip()):
            para.append(lines[i].strip())
            i += 1
        out.append(f"<p>{render_inline(' '.join(para), bib, cited)}</p>")

    return meta, "\n".join(out), cited


def find_browser() -> Path:
    for cand in (
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    ):
        p = Path(cand)
        if p.exists():
            return p
    raise SystemExit("No headless Chromium/Edge binary found for PDF compilation.")


def main() -> None:
    ver = read_version()
    md_text = MD_PATH.read_text(encoding="utf-8")
    bib = parse_bibtex(BIB_PATH.read_text(encoding="utf-8"))
    meta, body_html, cited = md_to_html(md_text, bib)

    # Append all cited + remaining bib entries sorted cleanly
    ref_keys = list(dict.fromkeys(cited + list(bib.keys())))
    refs_html = "".join(f"<li>{format_reference_html(k, bib)}</li>" for k in ref_keys)

    full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(meta['title'])}</title>
<style>
  @page {{ size: A4; margin: 16mm 16mm 18mm 16mm; }}
  body {{ font-family: "Georgia", "Times New Roman", serif; font-size: 9.6pt; line-height: 1.46; color: #1a202c; margin: 0; }}
  .title-block {{ border-bottom: 2px solid #1b4f72; padding-bottom: 10px; margin-bottom: 14px; }}
  .kicker {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 8pt; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: #1b4f72; }}
  h1 {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 16.5pt; line-height: 1.2; margin: 4px 0 8px; color: #0f172a; }}
  .meta {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 8.6pt; color: #475569; }}
  h2 {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 11.8pt; color: #1b4f72; border-bottom: 1px solid #cbd5e1; padding-bottom: 3px; margin: 16px 0 7px; page-break-after: avoid; }}
  h3 {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 10.2pt; color: #0f172a; margin: 12px 0 5px; page-break-after: avoid; }}
  p {{ margin: 0 0 8px; text-align: justify; }}
  ul, ol {{ margin: 4px 0 9px 18px; padding: 0; }}
  li {{ margin-bottom: 3.5px; }}
  code {{ font-family: "Consolas", "Courier New", monospace; font-size: 8.3pt; background: #f1f5f9; padding: 0.5px 3.5px; border-radius: 3px; color: #0f172a; }}
  .math {{ font-style: italic; }}
  table {{ width: 100%; border-collapse: collapse; margin: 9px 0 12px; font-family: "Segoe UI", Arial, sans-serif; font-size: 7.7pt; page-break-inside: avoid; }}
  th, td {{ border: 1px solid #cbd5e1; padding: 4px 5px; text-align: left; }}
  th {{ background: #e2e8f0; font-weight: 700; color: #0f172a; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  figure {{ margin: 10px 0 13px; text-align: center; page-break-inside: avoid; }}
  figure img {{ max-width: 98%; max-height: 105mm; object-fit: contain; border: 1px solid #e2e8f0; border-radius: 4px; }}
  figcaption {{ font-family: "Segoe UI", Arial, sans-serif; font-size: 8pt; color: #475569; margin-top: 4px; text-align: left; }}
  .refs {{ font-size: 8.2pt; line-height: 1.38; margin-left: 28px; }}
  .refs li {{ margin-bottom: 4px; }}
</style>
</head>
<body>
  <div class="title-block">
    <div class="kicker">Technical Software Preprint · UNIVERSAL_LOG v{html.escape(ver)} · MIT Open-Source Release</div>
    <h1>{html.escape(meta['title'])}</h1>
    <div class="meta"><strong>Zackary Drasse-Ménard</strong> (ORCID: 0009-0001-0166-6264 · FindPrint / ZivotPrint) · {html.escape(meta['date'])} · <strong>Concept DOI:</strong> https://doi.org/10.5281/zenodo.24637051<br><strong>PyPI:</strong> <code>pip install universal-log-ts</code> · <strong>Repo:</strong> https://github.com/FindPrint/2026-11-28 · <strong>Showcase:</strong> https://findprint.github.io/2026-11-28/</div>
  </div>
  {body_html}
  <h2>References</h2>
  <ol class="refs">{refs_html}</ol>
</body>
</html>
"""
    html_out = PAPER_DIR / "_preprint_print.html"
    html_out.write_text(full_html, encoding="utf-8", newline="\n")

    pdf_out = PAPER_DIR / f"UNIVERSAL_LOG_v{ver}_preprint.pdf"
    browser = find_browser()
    cmd = [
        str(browser),
        "--headless",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_out}",
        html_out.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    html_out.unlink(missing_ok=True)

    # Verify PDF with PyMuPDF
    import fitz

    doc = fitz.open(pdf_out)
    n_pages = len(doc)
    doc.close()
    print(f"Compiled {pdf_out.relative_to(ROOT)} ({pdf_out.stat().st_size / 1024:.1f} KB, {n_pages} pages)")


if __name__ == "__main__":
    main()
