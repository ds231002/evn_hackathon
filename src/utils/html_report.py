from __future__ import annotations
import html
import json
import re
from pathlib import Path


CATEGORY_INFO = {
    "fully_answered": ("🟢 Vollständig beantwortet", "#d1fae5"),
    "partially_answered": ("🟡 Teilweise beantwortet", "#fef3c7"),
    "not_answered": ("🔴 Nicht beantwortet", "#fee2e2"),
}


def _score_bar(score: float) -> str:
    pct = max(0.0, min(score, 1.0)) * 100
    return f"""
    <div class="score-wrap">
        <div class="score-bar">
            <div class="score-fill" style="width:{pct:.0f}%"></div>
        </div>
        <span>{pct:.0f}%</span>
    </div>
    """


def _markdown_to_html(text: str) -> str:
    lines = text.splitlines()
    out = []
    in_list = False

    for line in lines:
        line = html.escape(line)

        if not line.strip():
            if in_list:
                out.append("</ul>")
                in_list = False
            continue

        if line.startswith("### "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f"<h3>{line[4:]}</h3>")
            continue

        if line.startswith("## "):
            if in_list:
                out.append("</ul>")
                in_list = False
            out.append(f"<h2>{line[3:]}</h2>")
            continue

        m = re.match(r"^\d+\.\s+(.*)", line)
        if m:
            if not in_list:
                out.append("<ul>")
                in_list = True
            out.append(f"<li>{m.group(1)}</li>")
            continue

        out.append(f"<p>{line}</p>")

    if in_list:
        out.append("</ul>")

    return "\n".join(out)


def create_html_report(evaluation, output_path="evaluation.html", title="FAQ Wissensabdeckung"):
    if isinstance(evaluation, (str, Path)):
        with open(evaluation, encoding="utf-8") as f:
            evaluation = json.load(f)

    counts = {
        "fully_answered": 0,
        "partially_answered": 0,
        "not_answered": 0,
    }

    for r in evaluation:
        counts[r["category"]] += 1

    html_doc = f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<title>{title}</title>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;background:#f4f6f8;margin:0}}
header{{position:sticky;top:0;background:white;padding:18px 28px;border-bottom:1px solid #ddd;z-index:10}}
h1{{margin:0}}
.stats{{display:flex;gap:20px;margin-top:10px;font-weight:bold}}
.container{{max-width:1200px;margin:auto;padding:20px}}
.card{{background:white;border-radius:12px;box-shadow:0 2px 8px rgba(0,0,0,.08);margin-bottom:28px;overflow:hidden}}
.card-header{{display:flex;justify-content:space-between;align-items:center;padding:16px 20px}}
.badge{{padding:8px 12px;border-radius:20px;font-weight:bold}}
.section{{padding:0 20px 18px}}
.chunk{{border-top:1px solid #eee;padding:16px 20px}}
.chunk-head{{display:flex;justify-content:space-between;align-items:center}}
.score-wrap{{display:flex;align-items:center;gap:8px;width:180px}}
.score-bar{{flex:1;height:8px;background:#ddd;border-radius:5px;overflow:hidden}}
.score-fill{{height:100%;background:#2563eb}}
h2{{margin-top:10px}}
h3{{margin-bottom:6px}}
p{{line-height:1.5}}
ul{{margin-top:0}}
</style>
</head>
<body>
<header>
<h1>{title}</h1>
<div class="stats">
<span>🟢 {counts["fully_answered"]} vollständig</span>
<span>🟡 {counts["partially_answered"]} teilweise</span>
<span>🔴 {counts["not_answered"]} nicht beantwortet</span>
</div>
</header>
<div class="container">
"""

    for idx, r in enumerate(evaluation, 1):
        label, color = CATEGORY_INFO[r["category"]]

        html_doc += f"""
<div class="card">
<div class="card-header">
<div><strong>Eintrag {idx}</strong></div>
<div class="badge" style="background:{color}">{label}</div>
</div>

<div class="section">
<h2>Neue Information</h2>
{_markdown_to_html(r["new_information"])}

<h2>Begründung</h2>
<p>{html.escape(r["reason"])}</p>
</div>
"""

        for c in r["chunks"]:
            html_doc += f"""
<div class="chunk">
<div class="chunk-head">
<strong>Gefundener Wissensabschnitt</strong>
{_score_bar(float(c["score"]))}
</div>
{_markdown_to_html(c["text"])}
</div>
"""

        html_doc += "</div>"

    html_doc += "</div></body></html>"

    Path(output_path).write_text(html_doc, encoding="utf-8")
    return output_path
