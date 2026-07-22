from __future__ import annotations

import argparse
import json
import os
from datetime import date, datetime
from decimal import Decimal
from html import escape
from pathlib import Path
from typing import Any

from sqlalchemy import MetaData, Table, create_engine, func, inspect, select
from sqlalchemy.engine import make_url


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = REPO_ROOT / "DATABASE_RECORDS_VIEWER.html"
SENSITIVE_MARKERS = ("password", "token", "secret", "hash", "key", "code")


def load_env_file() -> None:
    env_path = REPO_ROOT / ".env"
    if not env_path.exists():
        return
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().lstrip("\ufeff")
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(key, value)


def json_default(value: Any) -> str:
    if isinstance(value, (datetime, date)):
        return value.isoformat(sep=" ", timespec="seconds") if isinstance(value, datetime) else value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, bytes):
        return value.hex()
    return str(value)


def is_sensitive(column_name: str) -> bool:
    lowered = column_name.lower()
    return any(marker in lowered for marker in SENSITIVE_MARKERS)


def display_value(column_name: str, value: Any, show_sensitive: bool) -> str:
    if value is None:
        return '<span class="null-value">NULL</span>'

    if is_sensitive(column_name) and not show_sensitive:
        return '<span class="masked-value">masked for safety</span>'

    if isinstance(value, (dict, list)):
        pretty = json.dumps(value, ensure_ascii=False, indent=2, default=json_default)
        summary = "JSON object" if isinstance(value, dict) else f"JSON list ({len(value)})"
        return (
            f"<details class=\"json-cell\"><summary>{escape(summary)}</summary>"
            f"<pre>{escape(pretty)}</pre></details>"
        )

    if isinstance(value, (datetime, date)):
        return escape(json_default(value))

    text = str(value)
    if len(text) > 180:
        return (
            f"<details class=\"long-cell\"><summary>{escape(text[:120])}...</summary>"
            f"<pre>{escape(text)}</pre></details>"
        )
    return escape(text)


def table_sort_columns(table: Table) -> list[Any]:
    preferred = []
    if "created_at" in table.c:
        preferred.append(table.c.created_at.desc())
    if "id" in table.c:
        preferred.append(table.c.id.desc())
    return preferred


def load_tables(engine) -> list[dict[str, Any]]:
    inspector = inspect(engine)
    metadata = MetaData()
    tables = []
    for table_name in sorted(inspector.get_table_names(schema="public")):
        table = Table(table_name, metadata, autoload_with=engine, schema="public")
        with engine.connect() as conn:
            count = conn.execute(select(func.count()).select_from(table)).scalar_one()
            stmt = select(table)
            order_by = table_sort_columns(table)
            if order_by:
                stmt = stmt.order_by(*order_by)
            rows = [dict(row._mapping) for row in conn.execute(stmt)]
        tables.append(
            {
                "name": table_name,
                "columns": [column.name for column in table.columns],
                "count": count,
                "rows": rows,
            }
        )
    return tables


def render_table(table: dict[str, Any], show_sensitive: bool) -> str:
    columns = table["columns"]
    rows_html = []
    for row in table["rows"]:
        cells = "".join(
            f"<td>{display_value(column, row.get(column), show_sensitive)}</td>"
            for column in columns
        )
        rows_html.append(f"<tr>{cells}</tr>")

    header_cells = "".join(f"<th>{escape(column)}</th>" for column in columns)
    empty = '<div class="empty-state">No records in this table yet.</div>' if not rows_html else ""
    body = "".join(rows_html)
    return f"""
    <section class="table-card" id="table-{escape(table['name'])}">
        <div class="table-card-head">
            <div>
                <h2>{escape(table['name'])}</h2>
                <p>{table['count']} record{"s" if table['count'] != 1 else ""}</p>
            </div>
            <input class="table-search" type="search" placeholder="Search this table" oninput="filterTable(this)" />
        </div>
        {empty}
        <div class="table-wrap">
            <table>
                <thead><tr>{header_cells}</tr></thead>
                <tbody>{body}</tbody>
            </table>
        </div>
    </section>
    """


def render_html(database_name: str, tables: list[dict[str, Any]], show_sensitive: bool) -> str:
    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_records = sum(table["count"] for table in tables)
    summary_cards = "".join(
        f"""
        <a class="summary-card" href="#table-{escape(table['name'])}">
            <span>{escape(table['name'])}</span>
            <strong>{table['count']}</strong>
        </a>
        """
        for table in tables
    )
    tables_html = "".join(render_table(table, show_sensitive) for table in tables)
    sensitive_note = (
        "Sensitive authentication values are visible in this export."
        if show_sensitive
        else "Sensitive authentication values like password hashes, tokens, keys, and verification codes are masked."
    )

    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Digital Twin Database Records</title>
  <style>
    :root {{
      --bg: #07111f;
      --panel: #101b2f;
      --panel-soft: #14233d;
      --text: #e7efff;
      --muted: #94a9ca;
      --primary: #66a3ff;
      --line: #2b436b;
      --green: #34d399;
      --amber: #fbbf24;
      --red: #fb7185;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      font-family: "Segoe UI", Arial, sans-serif;
      background: radial-gradient(circle at 12% 8%, rgba(102, 163, 255, 0.20), transparent 28%), var(--bg);
      color: var(--text);
    }}
    header {{
      max-width: 1360px;
      margin: 0 auto;
      padding: 28px 18px 14px;
    }}
    .hero {{
      border: 1px solid var(--line);
      background: linear-gradient(135deg, rgba(16, 27, 47, 0.96), rgba(20, 35, 61, 0.88));
      border-radius: 14px;
      padding: 22px;
      box-shadow: 0 18px 46px rgba(0, 0, 0, 0.22);
    }}
    .eyebrow {{
      color: var(--primary);
      text-transform: uppercase;
      font-weight: 800;
      font-size: 12px;
      letter-spacing: 0.04em;
      margin: 0 0 8px;
    }}
    h1 {{
      margin: 0;
      font-size: clamp(28px, 4vw, 44px);
      letter-spacing: 0;
    }}
    .hero p {{
      color: var(--muted);
      margin: 10px 0 0;
      line-height: 1.6;
    }}
    .toolbar {{
      display: flex;
      gap: 10px;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      max-width: 1360px;
      margin: 0 auto;
      padding: 0 18px 14px;
    }}
    .toolbar input {{
      flex: 1 1 340px;
      min-height: 42px;
      border-radius: 10px;
      border: 1px solid var(--line);
      background: var(--panel);
      color: var(--text);
      padding: 0 13px;
      outline: none;
    }}
    .toolbar input:focus {{
      border-color: var(--primary);
      box-shadow: 0 0 0 3px rgba(102, 163, 255, 0.14);
    }}
    .button-row {{
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }}
    button {{
      border: 1px solid var(--line);
      background: var(--panel-soft);
      color: var(--text);
      border-radius: 10px;
      min-height: 42px;
      padding: 0 12px;
      font-weight: 750;
      cursor: pointer;
    }}
    button:hover {{
      border-color: var(--primary);
      background: rgba(102, 163, 255, 0.12);
    }}
    main {{
      max-width: 1360px;
      margin: 0 auto;
      padding: 0 18px 28px;
    }}
    .summary-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 10px;
      margin-bottom: 16px;
    }}
    .summary-card {{
      display: block;
      text-decoration: none;
      color: var(--text);
      border: 1px solid var(--line);
      background: var(--panel);
      border-radius: 12px;
      padding: 14px;
    }}
    .summary-card span {{
      color: var(--muted);
      font-size: 13px;
      display: block;
      margin-bottom: 6px;
    }}
    .summary-card strong {{
      font-size: 26px;
    }}
    .table-card {{
      border: 1px solid var(--line);
      background: rgba(16, 27, 47, 0.92);
      border-radius: 14px;
      margin: 16px 0;
      overflow: hidden;
      box-shadow: 0 12px 30px rgba(0, 0, 0, 0.16);
    }}
    .table-card-head {{
      display: flex;
      gap: 12px;
      align-items: center;
      justify-content: space-between;
      padding: 16px;
      border-bottom: 1px solid var(--line);
      background: rgba(20, 35, 61, 0.78);
    }}
    h2 {{
      margin: 0;
      font-size: 20px;
    }}
    .table-card-head p {{
      margin: 4px 0 0;
      color: var(--muted);
      font-size: 13px;
    }}
    .table-search {{
      width: min(320px, 100%);
      min-height: 38px;
      border-radius: 9px;
      border: 1px solid var(--line);
      background: var(--panel);
      color: var(--text);
      padding: 0 11px;
    }}
    .table-wrap {{
      overflow: auto;
      max-height: 680px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      min-width: 760px;
    }}
    th, td {{
      border-bottom: 1px solid rgba(43, 67, 107, 0.62);
      padding: 10px 12px;
      text-align: left;
      vertical-align: top;
      font-size: 13px;
    }}
    th {{
      position: sticky;
      top: 0;
      z-index: 1;
      background: #172945;
      color: #cfe0ff;
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.03em;
    }}
    tr:hover td {{
      background: rgba(102, 163, 255, 0.07);
    }}
    details summary {{
      color: var(--primary);
      cursor: pointer;
      font-weight: 750;
    }}
    pre {{
      white-space: pre-wrap;
      word-break: break-word;
      background: #07111f;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 10px;
      color: #d8e6ff;
      max-width: 760px;
    }}
    .null-value {{
      color: var(--muted);
      font-style: italic;
    }}
    .masked-value {{
      color: var(--amber);
      font-weight: 750;
    }}
    .empty-state {{
      color: var(--muted);
      padding: 16px;
    }}
    .meta {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
      gap: 10px;
      margin-top: 16px;
    }}
    .meta div {{
      background: rgba(7, 17, 31, 0.44);
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 10px;
    }}
    .meta span {{
      color: var(--muted);
      font-size: 12px;
      display: block;
      margin-bottom: 3px;
    }}
    .meta strong {{
      font-size: 14px;
    }}
    @media (max-width: 720px) {{
      .table-card-head {{ align-items: stretch; flex-direction: column; }}
      .table-search {{ width: 100%; }}
    }}
  </style>
</head>
<body>
  <header>
    <section class="hero">
      <p class="eyebrow">Digital Twin Student Portal</p>
      <h1>Database Records Viewer</h1>
      <p>Read-only snapshot of the PostgreSQL records currently stored by the app. {escape(sensitive_note)}</p>
      <div class="meta">
        <div><span>Database</span><strong>{escape(database_name)}</strong></div>
        <div><span>Generated at</span><strong>{escape(generated_at)}</strong></div>
        <div><span>Tables</span><strong>{len(tables)}</strong></div>
        <div><span>Total records</span><strong>{total_records}</strong></div>
      </div>
    </section>
  </header>

  <div class="toolbar">
    <input id="globalSearch" type="search" placeholder="Search all visible records" oninput="filterAllTables()" />
    <div class="button-row">
      <button onclick="setAllDetails(true)">Expand JSON</button>
      <button onclick="setAllDetails(false)">Collapse JSON</button>
      <button onclick="window.print()">Print / Save PDF</button>
    </div>
  </div>

  <main>
    <section class="summary-grid">
      {summary_cards}
    </section>
    {tables_html}
  </main>

  <script>
    function normalize(value) {{
      return (value || "").toString().toLowerCase();
    }}

    function filterTable(input) {{
      const query = normalize(input.value);
      const tableCard = input.closest(".table-card");
      for (const row of tableCard.querySelectorAll("tbody tr")) {{
        row.style.display = normalize(row.innerText).includes(query) ? "" : "none";
      }}
    }}

    function filterAllTables() {{
      const query = normalize(document.getElementById("globalSearch").value);
      for (const tableCard of document.querySelectorAll(".table-card")) {{
        let visibleCount = 0;
        for (const row of tableCard.querySelectorAll("tbody tr")) {{
          const visible = normalize(row.innerText).includes(query);
          row.style.display = visible ? "" : "none";
          if (visible) visibleCount += 1;
        }}
        tableCard.style.display = visibleCount || !query ? "" : "none";
      }}
    }}

    function setAllDetails(open) {{
      for (const item of document.querySelectorAll("details")) {{
        item.open = open;
      }}
    }}
  </script>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Export a read-only HTML viewer for PostgreSQL records.")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output HTML file path.")
    parser.add_argument("--show-sensitive", action="store_true", help="Show raw password hashes/tokens/codes.")
    args = parser.parse_args()

    load_env_file()
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        raise SystemExit("DATABASE_URL is not configured in .env")

    engine = create_engine(database_url, pool_pre_ping=True)
    database_name = make_url(database_url).database or "database"
    tables = load_tables(engine)

    output_path = Path(args.output)
    if not output_path.is_absolute():
        output_path = REPO_ROOT / output_path
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_html(database_name, tables, args.show_sensitive), encoding="utf-8")
    print(f"Database records viewer written to: {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
