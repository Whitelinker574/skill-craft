#!/usr/bin/env python3
"""Generate HTML report for skill description optimization runs.

Produces a self-contained HTML page showing iteration history,
train/test scores, and per-query trigger results.
"""


def generate_html(data: dict, auto_refresh: bool = False, skill_name: str = "") -> str:
    """Generate a self-contained HTML report.

    Args:
        data: Output dict from run_loop, containing history, descriptions, scores.
        auto_refresh: If True, include meta refresh for live updates during loop.
        skill_name: Skill name for display in the report title.

    Returns:
        Complete HTML string ready to write to a file.
    """
    title = f"Description Optimization: {skill_name}" if skill_name else "Description Optimization"
    refresh_tag = '<meta http-equiv="refresh" content="5">' if auto_refresh else ""

    original_desc = _esc(data.get("original_description", ""))
    best_desc = _esc(data.get("best_description", ""))
    best_score = _esc(str(data.get("best_score", "—")))
    iterations_run = data.get("iterations_run", 0)
    holdout = data.get("holdout", 0)
    train_size = data.get("train_size", 0)
    test_size = data.get("test_size", 0)
    history = data.get("history", [])

    # Build iteration rows
    iteration_rows = []
    for h in history:
        it = h.get("iteration", "?")
        desc = _esc(h.get("description", "")[:80])
        train_p = h.get("train_passed", h.get("passed", 0))
        train_t = h.get("train_total", h.get("total", 0))
        test_p = h.get("test_passed")
        test_t = h.get("test_total")
        train_str = f"{train_p}/{train_t}"
        test_str = f"{test_p}/{test_t}" if test_p is not None else "—"
        iteration_rows.append(
            f"<tr><td>{it}</td><td>{train_str}</td><td>{test_str}</td>"
            f'<td title="{_esc(h.get("description", ""))}">{desc}…</td></tr>'
        )

    # Build detail sections per iteration
    detail_sections = []
    for h in history:
        it = h.get("iteration", "?")
        results = h.get("train_results", h.get("results", []))
        test_results = h.get("test_results") or []

        rows = []
        for r in results:
            status = "✓" if r.get("pass") else "✗"
            css = "pass" if r.get("pass") else "fail"
            expected = "should trigger" if r.get("should_trigger") else "should NOT trigger"
            rate = f'{r.get("triggers", 0)}/{r.get("runs", 0)}'
            query = _esc(r.get("query", "")[:100])
            rows.append(
                f'<tr class="{css}"><td>{status}</td><td>{rate}</td>'
                f"<td>{expected}</td><td>{query}</td></tr>"
            )

        test_rows = []
        for r in test_results:
            status = "✓" if r.get("pass") else "✗"
            css = "pass" if r.get("pass") else "fail"
            expected = "should trigger" if r.get("should_trigger") else "should NOT trigger"
            rate = f'{r.get("triggers", 0)}/{r.get("runs", 0)}'
            query = _esc(r.get("query", "")[:100])
            test_rows.append(
                f'<tr class="{css}"><td>{status}</td><td>{rate}</td>'
                f"<td>{expected}</td><td>{query}</td></tr>"
            )

        test_html = ""
        if test_rows:
            test_html = f"""
            <h4>Test Set</h4>
            <table class="results">
            <tr><th></th><th>Rate</th><th>Expected</th><th>Query</th></tr>
            {"".join(test_rows)}
            </table>"""

        detail_sections.append(f"""
        <details>
        <summary>Iteration {it} — {_esc(h.get("description", "")[:60])}…</summary>
        <div class="desc-box">{_esc(h.get("description", ""))}</div>
        <h4>Train Set</h4>
        <table class="results">
        <tr><th></th><th>Rate</th><th>Expected</th><th>Query</th></tr>
        {"".join(rows)}
        </table>
        {test_html}
        </details>""")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{title}</title>
{refresh_tag}
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; color: #333; }}
  h1 {{ font-size: 1.4rem; }}
  h2 {{ font-size: 1.1rem; margin-top: 2rem; }}
  h4 {{ font-size: 0.9rem; margin: 1rem 0 0.3rem; }}
  table {{ border-collapse: collapse; width: 100%; margin: 0.5rem 0; font-size: 0.85rem; }}
  th, td {{ padding: 4px 8px; border: 1px solid #ddd; text-align: left; }}
  th {{ background: #f5f5f5; }}
  .pass {{ background: #f0fff0; }}
  .fail {{ background: #fff0f0; }}
  .desc-box {{ background: #f8f8f8; padding: 0.5rem; margin: 0.5rem 0; font-size: 0.8rem; white-space: pre-wrap; word-break: break-word; border-radius: 4px; }}
  .meta {{ font-size: 0.85rem; color: #666; }}
  details {{ margin: 0.5rem 0; }}
  summary {{ cursor: pointer; font-weight: 600; font-size: 0.9rem; }}
</style>
</head>
<body>
<h1>{title}</h1>
<p class="meta">Iterations: {iterations_run} · Train: {train_size} · Test: {test_size} · Holdout: {holdout} · Best score: {best_score}</p>

<h2>Original Description</h2>
<div class="desc-box">{original_desc}</div>

<h2>Best Description</h2>
<div class="desc-box">{best_desc}</div>

<h2>Iterations</h2>
<table>
<tr><th>#</th><th>Train</th><th>Test</th><th>Description</th></tr>
{"".join(iteration_rows)}
</table>

<h2>Details</h2>
{"".join(detail_sections)}
</body>
</html>"""


def _esc(s: str) -> str:
    """Escape HTML special characters."""
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")
