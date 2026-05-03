"""Orquestador principal."""
import argparse
from datetime import datetime
import yaml
from sqlalchemy import create_engine
from .checks import (check_not_null, check_unique, check_min_rows,
                     check_value_range, check_accepted_values,
                     check_freshness, check_custom_sql)
from .models import Report
from .reporter import print_report, save_csv, save_html


class Guardian:
    def __init__(self, config_path="checks.yaml"):
        with open(config_path) as f:
            self.config = yaml.safe_load(f)
        self.engine = create_engine(self.config["database"]["connection_string"])

    def run(self) -> Report:
        started = datetime.now().isoformat()
        results = []
        with self.engine.connect() as conn:
            for c in self.config.get("checks", []):
                result = _dispatch(conn, c)
                if result:
                    results.append(result)
        return Report(results, started, datetime.now().isoformat())


def _dispatch(conn, c: dict):
    t = c.get("check")
    table, col, desc = c.get("table",""), c.get("column"), c.get("description","")
    try:
        if t == "not_null":       return check_not_null(conn, table, col, desc)
        if t == "unique":         return check_unique(conn, table, col, desc)
        if t == "min_rows":       return check_min_rows(conn, table, c.get("min", 1), desc)
        if t == "value_range":    return check_value_range(conn, table, col, c.get("min"), c.get("max"), desc)
        if t == "accepted_values":return check_accepted_values(conn, table, col, c.get("values",[]), desc)
        if t == "freshness":      return check_freshness(conn, table, col, c.get("max_hours", 24), desc)
        if t == "custom_sql":     return check_custom_sql(conn, table, c.get("query"), c.get("max_failures", 0), desc)
        print(f"  Check desconocido: '{t}' — saltando")
    except Exception as e:
        print(f"  Error en '{t}' sobre {table}: {e}")


def main():
    p = argparse.ArgumentParser(description="data-quality-guardian")
    p.add_argument("--config", default="checks.yaml")
    p.add_argument("--report", choices=["console","csv","html"], default="console")
    p.add_argument("--fail-fast", action="store_true")
    args = p.parse_args()

    guardian = Guardian(args.config)
    report = guardian.run()
    print()
    print_report(report)
    if args.report == "csv":   print(f"\n  Reporte: {save_csv(report)}")
    if args.report == "html":  print(f"\n  Reporte: {save_html(report)}")
    print(f"\n  {report.summary()}\n")
    if args.fail_fast and not report.passed:
        exit(1)


if __name__ == "__main__":
    main()
