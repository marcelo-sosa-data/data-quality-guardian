"""Salida en consola, CSV y HTML."""
import csv
from datetime import datetime
from pathlib import Path
from .models import Report


def print_report(report: Report):
    for r in report.results:
        icon = "✓" if r.passed else "✗"
        status = "PASSED" if r.passed else "FAILED"
        print(f"  {icon} {r.label():<30} → {r.check_type:<18} {status:<8} ({r.detail})")


def save_csv(report: Report, output_dir="reports") -> str:
    Path(output_dir).mkdir(exist_ok=True)
    path = f"{output_dir}/{datetime.now().strftime('%Y-%m-%d_%H-%M')}.csv"
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["table","column","check_type","passed","detail","timestamp"])
        w.writeheader()
        for r in report.results:
            w.writerow({"table": r.table, "column": r.column, "check_type": r.check_type,
                        "passed": r.passed, "detail": r.detail, "timestamp": r.timestamp})
    return path


def save_html(report: Report, output_dir="reports") -> str:
    Path(output_dir).mkdir(exist_ok=True)
    path = f"{output_dir}/{datetime.now().strftime('%Y-%m-%d_%H-%M')}.html"
    rows = "".join(
        f'<tr style="background:{"#d4edda" if r.passed else "#f8d7da"}">'
        f'<td>{r.table}</td><td>{r.column or "—"}</td>'
        f'<td><code>{r.check_type}</code></td>'
        f'<td>{"✓ PASSED" if r.passed else "✗ FAILED"}</td>'
        f'<td>{r.detail}</td><td>{r.description}</td></tr>'
        for r in report.results
    )
    html = f"""<!DOCTYPE html><html><head><meta charset="UTF-8">
<title>data-quality-guardian</title>
<style>body{{font-family:system-ui;padding:2rem;background:#f5f5f5}}
table{{width:100%;border-collapse:collapse;background:#fff;border-radius:8px;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.1)}}
th{{background:#343a40;color:#fff;padding:12px;text-align:left}}td{{padding:10px 12px;border-bottom:1px solid #eee}}</style>
</head><body>
<h2>data-quality-guardian — {datetime.now().strftime('%Y-%m-%d %H:%M')}</h2>
<table><thead><tr><th>Tabla</th><th>Columna</th><th>Check</th><th>Resultado</th><th>Detalle</th><th>Descripción</th></tr></thead>
<tbody>{rows}</tbody></table>
<p><strong>{report.summary()}</strong></p></body></html>"""
    with open(path, "w") as f:
        f.write(html)
    return path
