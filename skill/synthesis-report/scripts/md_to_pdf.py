#!/usr/bin/env python3
"""report.md 를 학술 논문 스타일의 A4 PDF(report.pdf)로 변환한다.

표준 라이브러리와 로컬 Chrome/Edge 헤드리스(--print-to-pdf)만 사용한다.
사용: python3 md_to_pdf.py report/report.md report/report.pdf
"""
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def inline_md(text: str) -> str:
    """**bold**, *italic*, `code`, bare URLs 를 HTML 로 변환한다."""
    tokens = re.split(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*\n]+\*)", text)
    out = []
    for part in tokens:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            out.append(f"<strong>{html.escape(part[2:-2])}</strong>")
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            out.append(f"<code>{html.escape(part[1:-1])}</code>")
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            out.append(f"<em>{html.escape(part[1:-1])}</em>")
        else:
            esc = html.escape(part)
            esc = re.sub(
                r"(https?://[^\s<)]+)",
                r'<a href="\1">\1</a>',
                esc,
            )
            out.append(esc)
    return "".join(out)


def split_row(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def md_to_html(md_path: Path) -> str:
    base = md_path.resolve().parent
    lines = md_path.read_text(encoding="utf-8").splitlines()
    body = []
    i = 0
    buf: list[str] = []

    def flush():
        if not buf:
            return
        joined = " ".join(s.strip() for s in buf)
        if re.match(r"^(표|그림)\s*\d*[.:]", joined):
            cls = "table-caption" if joined.startswith("표") else "fig-caption-top"
            body.append(f'<p class="{cls}">{inline_md(joined)}</p>')
        else:
            body.append(f"<p>{inline_md(joined)}</p>")
        buf.clear()

    while i < len(lines):
        raw = lines[i]
        s = raw.strip()
        if not s:
            flush()
            i += 1
            continue
        if re.fullmatch(r"[-*_]{3,}", s):
            flush()
            i += 1
            continue
        if s == "<!-- pagebreak -->":
            flush()
            body.append('<div class="pagebreak"></div>')
            i += 1
            continue

        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            flush()
            lvl = len(m.group(1))
            body.append(f"<h{lvl}>{inline_md(m.group(2))}</h{lvl}>")
            i += 1
            continue

        m = re.match(r"^!\[(.*?)\]\((.*?)\)(\{width=([\d.]+)(%|cm)?\})?$", s)
        if m:
            flush()
            cap = m.group(1)
            img_path = (base / m.group(2)).resolve()
            if m.group(4):
                val = float(m.group(4))
                w_css = f"{val}%" if m.group(5) == "%" else f"{min(val, 16.0)}cm"
            else:
                w_css = "14cm"
            body.append(
                f'<figure><img src="{img_path.as_uri()}" style="width:{w_css}; max-width:100%;" />'
                f"<figcaption>{inline_md(cap)}</figcaption></figure>"
            )
            i += 1
            continue

        if s.startswith("|"):
            flush()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                st = lines[i].strip()
                if not re.match(r"^\|[\s:|-]+\|$", st):
                    rows.append(split_row(st))
                i += 1
            if rows:
                ncols = len(rows[0])
                tbl_cls = "wide-table" if ncols >= 8 else ("mid-table" if ncols >= 5 else "std-table")
                parts = [f'<table class="{tbl_cls}"><thead><tr>']
                for h in rows[0]:
                    parts.append(f"<th>{inline_md(h)}</th>")
                parts.append("</tr></thead><tbody>")
                for r in rows[1:]:
                    parts.append("<tr>")
                    for j in range(ncols):
                        val = r[j] if j < len(r) else ""
                        parts.append(f"<td>{inline_md(val)}</td>")
                    parts.append("</tr>")
                parts.append("</tbody></table>")
                body.append("".join(parts))
            continue

        m = re.match(r"^-\s+(.*)$", s)
        if m:
            flush()
            items = []
            while i < len(lines):
                mm = re.match(r"^-\s+(.*)$", lines[i].strip())
                if not mm:
                    break
                items.append(f"<li>{inline_md(mm.group(1))}</li>")
                i += 1
            body.append("<ul>" + "".join(items) + "</ul>")
            continue

        m = re.match(r"^\d+\.\s+(.*)$", s)
        if m:
            flush()
            items = []
            while i < len(lines):
                mm = re.match(r"^\d+\.\s+(.*)$", lines[i].strip())
                if not mm:
                    break
                items.append(f"<li>{inline_md(mm.group(1))}</li>")
                i += 1
            body.append('<ol class="ref-list">' + "".join(items) + "</ol>")
            continue

        buf.append(raw)
        i += 1

    flush()

    css = """
    @page {
      size: A4 portrait;
      margin: 14mm 15mm 16mm 15mm;
      @top-left { content: ""; }
      @top-center { content: ""; }
      @top-right { content: ""; }
      @bottom-left { content: ""; }
      @bottom-right { content: ""; }
      @bottom-center {
        content: counter(page) " / " counter(pages);
        font-family: "Noto Sans CJK KR", "Malgun Gothic", sans-serif;
        font-size: 8.5pt;
        color: #64748B;
      }
    }
    * { box-sizing: border-box; }
    body {
      font-family: "Noto Sans CJK KR", "Noto Sans KR", "Malgun Gothic", sans-serif;
      font-size: 9.2pt;
      line-height: 1.48;
      color: #1E293B;
      margin: 0;
      padding: 0;
    }
    h1 {
      font-size: 16.5pt;
      font-weight: 700;
      color: #0F2942;
      border-bottom: 2.2pt solid #006D70;
      padding-bottom: 6pt;
      margin: 0 0 10pt 0;
      line-height: 1.3;
    }
    h2 {
      font-size: 12pt;
      font-weight: 700;
      color: #006D70;
      border-bottom: 0.8pt solid #CBD5E1;
      padding-bottom: 3pt;
      margin: 14pt 0 6pt 0;
      break-after: avoid;
      page-break-after: avoid;
    }
    h3 {
      font-size: 10.2pt;
      font-weight: 700;
      color: #162B48;
      margin: 10pt 0 4pt 0;
      break-after: avoid;
      page-break-after: avoid;
    }
    p {
      margin: 0 0 5.5pt 0;
      text-align: justify;
      word-break: keep-all;
      overflow-wrap: break-word;
    }
    p.table-caption {
      font-size: 8.8pt;
      font-weight: 700;
      color: #0F2942;
      margin: 8pt 0 3pt 0;
      text-align: left;
      break-after: avoid;
      page-break-after: avoid;
    }
    code {
      font-family: "DejaVu Sans Mono", "Consolas", monospace;
      font-size: 7.6pt;
      background: #F1F5F9;
      padding: 0.5pt 2.5pt;
      border-radius: 2pt;
      color: #0F172A;
      word-break: break-all;
    }
    a {
      color: #0369A1;
      text-decoration: none;
      word-break: break-all;
    }
    figure {
      margin: 7pt auto 9pt auto;
      text-align: center;
      break-inside: avoid;
      page-break-inside: avoid;
    }
    figure img {
      display: block;
      margin: 0 auto;
      height: auto;
      max-height: 11.2cm;
      object-fit: contain;
      border: 0.5pt solid #E2E8F0;
      border-radius: 3pt;
    }
    figcaption {
      font-size: 8.4pt;
      color: #475569;
      margin-top: 3.5pt;
      text-align: center;
      line-height: 1.35;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin: 2pt 0 8pt 0;
      font-size: 7.9pt;
      line-height: 1.32;
      table-layout: auto;
    }
    table.wide-table {
      font-size: 6.8pt;
      line-height: 1.25;
    }
    table.mid-table {
      font-size: 7.5pt;
    }
    thead { display: table-header-group; }
    tr {
      break-inside: avoid;
      page-break-inside: avoid;
    }
    th, td {
      border: 0.6pt solid #CBD5E1;
      padding: 3.2pt 4pt;
      vertical-align: top;
      text-align: left;
      word-break: keep-all;
      overflow-wrap: break-word;
    }
    th {
      background: #E2F1F1;
      color: #0F2942;
      font-weight: 700;
    }
    tbody tr:nth-child(even) {
      background: #F8FAFC;
    }
    ul, ol {
      margin: 3pt 0 6pt 0;
      padding-left: 16pt;
    }
    li {
      margin-bottom: 2.5pt;
      overflow-wrap: anywhere;
    }
    ol.ref-list {
      font-size: 8.1pt;
      line-height: 1.38;
    }
    ol.ref-list li {
      margin-bottom: 3pt;
    }
    .pagebreak { page-break-before: always; break-before: page; }
    """

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<title>아리피프라졸 합성 경로·조건·수율 AI 예측 보고서</title>
<style>{css}</style>
</head>
<body>
{"".join(body)}
</body>
</html>
"""


def find_browser() -> str:
    for name in ("google-chrome", "chromium", "chromium-browser", "msedge", "chrome"):
        found = shutil.which(name)
        if found:
            return found
    for path in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    ):
        if Path(path).exists():
            return path
    raise SystemExit("Chrome 또는 Edge 브라우저를 찾을 수 없습니다.")


def convert(md_path: Path, pdf_path: Path):
    html_str = md_to_html(md_path)
    browser = find_browser()
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as tf:
        tf.write(html_str)
        tmp_html = Path(tf.name)
    try:
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-sandbox",
            "--print-to-pdf-no-header",
            f"--print-to-pdf={pdf_path.resolve()}",
            tmp_html.resolve().as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    finally:
        tmp_html.unlink(missing_ok=True)
    print("저장:", pdf_path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("사용: python3 md_to_pdf.py report/report.md report/report.pdf")
    convert(Path(sys.argv[1]), Path(sys.argv[2]))
