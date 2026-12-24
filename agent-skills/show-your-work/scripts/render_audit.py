#!/usr/bin/env python3
"""Render a show_your_work.md audit to one-page HTML, plus PDF and PNG via headless Chrome.

Usage: python3 render_audit.py show_your_work.md [--no-chrome]
Writes show_your_work.html / .pdf / .png beside the source. No third-party modules.
Exit 0 only when every section is present, no <placeholder> is left, and (with Chrome) the PDF is one page.
"""
import html, os, pathlib, re, shutil, subprocess, sys

SECTION_ORDER = ["Gaps flagged up front", "Deliverables & evidence", "What happened",
                 "Assumptions & trade-offs", "Status ledger", "Approval gate", "Cost & provenance"]
KEY = {s.lower(): s for s in SECTION_ORDER}
BADGE_CLASS = {"READY FOR REVIEW": "amber", "DONE": "green", "BLOCKED": "red", "PARTIAL": "red"}
STATUS_WORDS = ["Verified", "Executed", "Blocked", "Not done"]

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"!\[([^\]]*)\]\(((?:[^()\s]|\([^()\s]*\))+)\)", r'<img alt="\1" src="\2">', s)
    s = re.sub(r"\[([^\]]+)\]\(((?:[^()\s]|\([^()\s]*\))+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s

def split_row(row):
    """Split a table row on pipes that are not escaped and not inside code spans."""
    code = []
    def stash(m): code.append(m.group(0)); return f"\x00{len(code)-1}\x00"
    row = re.sub(r"`[^`]*`", stash, row.strip().strip("|"))
    cells = re.split(r"(?<!\\)\|", row)
    out = []
    for c in cells:
        c = c.replace("\\|", "|")
        c = re.sub(r"\x00(\d+)\x00", lambda m: code[int(m.group(1))], c)
        out.append(c.strip())
    return out

def parse(text):
    doc = {"title": "", "status": "", "meta": "", "sections": {}, "unknown": []}
    cur = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("# ") and not doc["title"]:
            doc["title"] = line[2:].strip(); continue
        if cur is None and line.lower().startswith("status:"):
            doc["status"] = line.split(":", 1)[1].strip(); continue
        if cur is None and line.lower().startswith("meta:"):
            doc["meta"] = line.split(":", 1)[1].strip(); continue
        if line.startswith("## "):
            name = line[3:].strip()
            cur = KEY.get(name.lower(), name)
            if cur not in SECTION_ORDER: doc["unknown"].append(cur)
            doc["sections"][cur] = []; continue
        if cur is not None:
            doc["sections"][cur].append(line)
    return doc

def block_html(lines, warnings):
    out, para, table, bullets, numbered = [], [], [], [], []
    def flush():
        nonlocal para, table, bullets, numbered
        if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
        if bullets: out.append("<ul>" + "".join(f"<li>{inline(b)}</li>" for b in bullets) + "</ul>"); bullets = []
        if numbered: out.append("<ol>" + "".join(f"<li>{inline(b)}</li>" for b in numbered) + "</ol>"); numbered = []
        if table:
            rows = [r for r in table if not re.match(r"^\|?\s*:?-{2,}", r)]
            cells = [split_row(r) for r in rows]
            if cells:
                width = len(cells[0])
                if any(len(r) != width for r in cells[1:]):
                    warnings.append(f"table column mismatch near: {rows[0][:60]}")
                head = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
                body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
                out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
            table = []
    for l in lines:
        s = l.strip()
        if not s: flush(); continue
        if s.startswith("|"):
            if para or bullets or numbered: flush()
            table.append(s); continue
        if re.match(r"^[-*] ", s):
            if para or table or numbered: flush()
            bullets.append(s[2:]); continue
        m = re.match(r"^\d+[.)] (.*)", s)
        if m:
            if para or table or bullets: flush()
            numbered.append(m.group(1)); continue
        if table or bullets or numbered: flush()
        para.append(s)
    flush()
    return "\n".join(out)

CSS = """
@page { size: Letter; margin: 0.35in; }
* { box-sizing: border-box; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1b1f24; margin: 0; padding: 18px 22px; font-size: 10.5px; line-height: 1.32; width: 8.5in; }
a { color: #1a4fb4; text-decoration: none; } code { font-family: Menlo, monospace; font-size: 9.5px; } img { max-width: 100%; }
.hdr { background: #1b2a41; color: #fff; padding: 10px 14px; border-radius: 6px; display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.hdr h1 { font-size: 17px; margin: 0 0 3px; line-height: 1.15; } .hdr .meta { font-size: 10px; opacity: .9; }
.badge { white-space: nowrap; font-weight: 700; font-size: 9.5px; padding: 4px 9px; border-radius: 12px; letter-spacing: .02em; }
.badge.amber { background: #ffe8a3; color: #5a3d00; } .badge.green { background: #cdeccd; color: #1d4d1d; } .badge.red { background: #ffd0cf; color: #6b1210; }
.gaps { border-left: 4px solid #c0392b; background: #fdf0ef; padding: 6px 10px; margin: 9px 0; border-radius: 3px; }
.gaps p, .gaps ul { margin: 0; } .gaps li { margin: 0; }
h2 { font-size: 10.5px; text-transform: uppercase; letter-spacing: .06em; color: #1b2a41; border-bottom: 1.5px solid #d9dee5; margin: 10px 0 5px; padding-bottom: 2px; }
table { width: 100%; border-collapse: collapse; margin: 3px 0; } th { text-align: left; background: #eef1f5; font-size: 9.5px; padding: 3px 5px; border-bottom: 1px solid #c9d0da; }
td { padding: 3px 5px; border-bottom: 1px solid #e6e9ee; vertical-align: top; } td:first-child { font-weight: 600; width: 27%; }
ul, ol { margin: 2px 0 2px 14px; padding: 0; } li { margin: 1px 0; } p { margin: 2px 0; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.gate { border: 1.5px solid #e0952b; background: #fff8ea; border-radius: 5px; padding: 6px 10px; margin: 9px 0; }
.gate h2 { border: 0; margin: 0 0 3px; color: #7a4a00; }
.foot { margin-top: 9px; padding-top: 5px; border-top: 1.5px solid #d9dee5; font-size: 9.5px; color: #3b4148; }
.foot p { margin: 0; } .missing { color: #a61b18; font-weight: 700; }
.status-Verified { color:#1d6b1d; font-weight:700 } .status-Executed { color:#8a5a00; font-weight:700 } .status-Blocked, .status-Not { color:#a61b18; font-weight:700 }
"""

def style_status(table_html):
    def repl(m):
        txt = re.sub(r"</?b>", "", m.group(1)).strip()
        for w in STATUS_WORDS:
            if txt.lower().startswith(w.lower()):
                return f'<td class="status-{w.split()[0]}">{m.group(1)}</td>'
        return m.group(0)
    return re.sub(r"<td>(.*?)</td>", repl, table_html)

def render(doc, warnings):
    S = doc["sections"]
    status = doc["status"] or "STATUS NOT PROVIDED"
    badge_cls = next((v for k, v in BADGE_CLASS.items() if status.upper().startswith(k)), "red")
    def sec(name, wrap=True):
        body = block_html(S.get(name, []), warnings) if name in S else ""
        if not body.strip(): body = '<p class="missing">NOT PROVIDED</p>'
        return (f"<h2>{html.escape(name)}</h2>" if wrap else "") + body
    extra = "".join(f"<h2>{html.escape(n)}</h2>{block_html(S[n], warnings)}" for n in doc["unknown"])
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(doc['title'] or 'NOT PROVIDED')}</title><style>{CSS}</style></head><body>
<div class="hdr"><div><h1>{inline(doc['title'] or 'TITLE NOT PROVIDED')}</h1><div class="meta">{inline(doc['meta'] or 'META NOT PROVIDED')}</div></div><div class="badge {badge_cls}">{inline(status)}</div></div>
<div class="gaps"><b>Gaps flagged up front:</b> {sec('Gaps flagged up front', wrap=False)}</div>
<div class="gate">{sec('Approval gate')}</div>
{sec('Deliverables & evidence')}
<div class="two"><div>{sec('What happened')}</div><div>{sec('Assumptions & trade-offs')}</div></div>
{style_status(sec('Status ledger'))}
{extra}
<div class="foot">{sec('Cost & provenance', wrap=False)}</div>
</body></html>"""

def find_chrome():
    for p in ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Chromium.app/Contents/MacOS/Chromium",
              shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser")]:
        if p and os.path.exists(p): return p
    return None

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    src = pathlib.Path(sys.argv[1]).resolve(); base = src.with_suffix("")
    text = src.read_text(encoding="utf-8")
    doc = parse(text); problems, warnings = [], []
    missing = [s for s in SECTION_ORDER if s not in doc["sections"] or not "".join(doc["sections"][s]).strip()]
    if missing: problems.append("missing or empty sections: " + "; ".join(missing))
    if not doc["title"]: problems.append("no '# Title' line")
    if not doc["status"]: problems.append("no 'status:' line")
    if not doc["meta"]: problems.append("no 'meta:' line")
    left = sorted(set(re.findall(r"<[A-Za-z][^<>\n]{0,60}>", text)))
    if left: problems.append("unfilled placeholders: " + ", ".join(left[:8]))
    html_path = pathlib.Path(str(base) + ".html")
    html_path.write_text(render(doc, warnings), encoding="utf-8")
    print("wrote", html_path)
    for w in warnings: print("WARNING", w)
    for p in problems: print("PROBLEM", p)
    if "--no-chrome" in sys.argv: sys.exit(1 if problems else 0)
    chrome = find_chrome()
    if not chrome:
        print("PROBLEM Chrome not found: no PDF/PNG. Open the HTML and print to PDF by hand."); sys.exit(1)
    pdf, png = pathlib.Path(str(base) + ".pdf"), pathlib.Path(str(base) + ".png")
    for f in (pdf, png):
        if f.exists(): f.unlink()
    url = html_path.as_uri()
    common = [chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
              "--run-all-compositor-stages-before-draw", "--virtual-time-budget=2000"]
    r1 = subprocess.run(common + ["--no-pdf-header-footer", f"--print-to-pdf={pdf}", url], capture_output=True, text=True, timeout=120)
    r2 = subprocess.run(common + ["--window-size=1000,1294", f"--screenshot={png}", url], capture_output=True, text=True, timeout=120)
    if not pdf.exists(): problems.append(f"PDF not produced (chrome exit {r1.returncode}): {r1.stderr.strip()[-200:]}")
    else:
        pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf.read_bytes()))
        print(f"wrote {pdf} ({pages} page{'s' if pages != 1 else ''})")
        if pages != 1: problems.append(f"PDF is {pages} pages; the budget is one. Cut words, not sections.")
    if not png.exists(): problems.append(f"PNG not produced (chrome exit {r2.returncode}): {r2.stderr.strip()[-200:]}")
    else: print(f"wrote {png} (page 1 only; open it and read it before calling the audit done)")
    for p in problems: print("PROBLEM", p)
    sys.exit(1 if problems else 0)

if __name__ == "__main__": main()
