#!/usr/bin/env python3
"""Render a show_your_work.md audit to one-page HTML, plus PDF and PNG via headless Chrome.

Usage: python3 render_audit.py show_your_work.md [--no-chrome]
Writes show_your_work.html / .pdf / .png beside the source. No third-party modules.
"""
import html, os, re, shutil, subprocess, sys

SECTION_ORDER = ["Gaps flagged up front", "Deliverables & evidence", "What happened",
                 "Assumptions & trade-offs", "Status ledger", "Approval gate", "Cost & provenance"]
BADGE_CLASS = {"READY FOR REVIEW": "amber", "DONE": "green", "BLOCKED": "red", "PARTIAL": "red"}

def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s

def parse(text):
    doc = {"title": "", "status": "", "meta": "", "sections": {}}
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
            cur = line[3:].strip(); doc["sections"][cur] = []; continue
        if cur is not None:
            doc["sections"][cur].append(line)
    return doc

def block_html(lines):
    out, para, table, bullets = [], [], [], []
    def flush():
        nonlocal para, table, bullets
        if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para = []
        if bullets: out.append("<ul>" + "".join(f"<li>{inline(b)}</li>" for b in bullets) + "</ul>"); bullets = []
        if table:
            rows = [r for r in table if not re.match(r"^\|?\s*:?-{2,}", r)]
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            if cells:
                head = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
                body = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
                out.append(f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>")
            table = []
    for l in lines:
        s = l.strip()
        if not s: flush(); continue
        if s.startswith("|"): 
            if para or bullets: flush()
            table.append(s); continue
        if re.match(r"^[-*] ", s):
            if para or table: flush()
            bullets.append(s[2:]); continue
        if table or bullets: flush()
        para.append(s)
    flush()
    return "\n".join(out)

CSS = """
@page { size: Letter; margin: 0.35in; }
* { box-sizing: border-box; }
body { font-family: -apple-system, "Helvetica Neue", Arial, sans-serif; color: #1b1f24; margin: 0; padding: 18px 22px; font-size: 10.5px; line-height: 1.32; width: 8.5in; }
a { color: #1a4fb4; text-decoration: none; } code { font-family: Menlo, monospace; font-size: 9.5px; }
.hdr { background: #1b2a41; color: #fff; padding: 10px 14px; border-radius: 6px; display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; }
.hdr h1 { font-size: 17px; margin: 0 0 3px; line-height: 1.15; } .hdr .meta { font-size: 10px; opacity: .9; }
.badge { white-space: nowrap; font-weight: 700; font-size: 9.5px; padding: 4px 9px; border-radius: 12px; letter-spacing: .02em; }
.badge.amber { background: #ffe8a3; color: #5a3d00; } .badge.green { background: #cdeccd; color: #1d4d1d; } .badge.red { background: #ffd0cf; color: #6b1210; }
.gaps { border-left: 4px solid #c0392b; background: #fdf0ef; padding: 6px 10px; margin: 9px 0; border-radius: 3px; }
.gaps p, .gaps ul { margin: 0; } .gaps li { margin: 0; }
h2 { font-size: 10.5px; text-transform: uppercase; letter-spacing: .06em; color: #1b2a41; border-bottom: 1.5px solid #d9dee5; margin: 10px 0 5px; padding-bottom: 2px; }
table { width: 100%; border-collapse: collapse; margin: 3px 0; } th { text-align: left; background: #eef1f5; font-size: 9.5px; padding: 3px 5px; border-bottom: 1px solid #c9d0da; }
td { padding: 3px 5px; border-bottom: 1px solid #e6e9ee; vertical-align: top; } td:first-child { font-weight: 600; width: 27%; }
ul { margin: 2px 0 2px 14px; padding: 0; } li { margin: 1px 0; } p { margin: 2px 0; }
.two { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.gate { border: 1.5px solid #e0952b; background: #fff8ea; border-radius: 5px; padding: 6px 10px; margin-top: 9px; }
.gate h2 { border: 0; margin: 0 0 3px; color: #7a4a00; }
.foot { margin-top: 9px; padding-top: 5px; border-top: 1.5px solid #d9dee5; font-size: 9.5px; color: #3b4148; }
.foot p { margin: 0; }
.status-Verified { color:#1d6b1d; font-weight:700 } .status-Executed { color:#8a5a00; font-weight:700 } .status-Blocked, .status-Not { color:#a61b18; font-weight:700 }
"""

def render(doc):
    badge_cls = next((v for k, v in BADGE_CLASS.items() if doc["status"].upper().startswith(k)), "amber")
    S = doc["sections"]
    def sec(name, wrap=True, tag="h2"):
        body = block_html(S.get(name, []))
        if not body: body = "<p>none</p>" if name == "Gaps flagged up front" else "<p><i>not provided</i></p>"
        return (f"<{tag}>{html.escape(name)}</{tag}>" if wrap else "") + body
    ledger = sec("Status ledger")
    for w in ("Verified", "Executed", "Blocked", "Not done"):
        ledger = ledger.replace(f"<td>{w}</td>", f'<td class="status-{w.split()[0]}">{w}</td>')
    extra = "".join(f"<h2>{html.escape(n)}</h2>{block_html(b)}" for n, b in S.items() if n not in SECTION_ORDER)
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>{html.escape(doc['title'])}</title><style>{CSS}</style></head><body>
<div class="hdr"><div><h1>{inline(doc['title'])}</h1><div class="meta">{inline(doc['meta'])}</div></div><div class="badge {badge_cls}">{inline(doc['status'] or 'READY FOR REVIEW')}</div></div>
<div class="gaps"><b>Gaps flagged up front:</b> {sec('Gaps flagged up front', wrap=False)}</div>
{sec('Deliverables & evidence')}
<div class="two"><div>{sec('What happened')}</div><div>{sec('Assumptions & trade-offs')}</div></div>
{ledger}
<div class="gate">{sec('Approval gate')}</div>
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
    src = sys.argv[1]; base = os.path.splitext(src)[0]
    doc = parse(open(src, encoding="utf-8").read())
    missing = [s for s in SECTION_ORDER if s not in doc["sections"]]
    if missing: print("WARNING missing sections:", "; ".join(missing))
    open(base + ".html", "w", encoding="utf-8").write(render(doc))
    print("wrote", base + ".html")
    if "--no-chrome" in sys.argv: return
    chrome = find_chrome()
    if not chrome: print("Chrome not found: PDF/PNG skipped. Open the HTML and print to PDF by hand."); return
    url = "file://" + os.path.abspath(base + ".html")
    common = [chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--run-all-compositor-stages-before-draw", "--virtual-time-budget=2000"]
    subprocess.run(common + ["--no-pdf-header-footer", f"--print-to-pdf={base}.pdf", url], capture_output=True, timeout=90)
    subprocess.run(common + ["--window-size=1000,1294", f"--screenshot={base}.png", url], capture_output=True, timeout=90)
    if os.path.exists(base + ".pdf"):
        pages = len(re.findall(rb"/Type\s*/Page[^s]", open(base + ".pdf", "rb").read()))
        print(f"wrote {base}.pdf ({pages} page{'s' if pages != 1 else ''})" + ("  <- OVER ONE PAGE: cut words" if pages > 1 else ""))
    if os.path.exists(base + ".png"): print("wrote", base + ".png", "(open it and read it before calling the audit done)")

if __name__ == "__main__": main()
