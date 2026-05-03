"""
Lógica de cada tipo de validación.
Cada función recibe una conexión activa y la config del check, devuelve un CheckResult.
"""
from sqlalchemy import text
from .models import CheckResult


def check_not_null(conn, table, column, description):
    count = conn.execute(text(f"SELECT COUNT(*) FROM {table} WHERE {column} IS NULL")).scalar()
    return CheckResult(table, column, "not_null", description, count == 0, value=count,
                       detail=f"{count} valores NULL" if count else "sin NULLs")


def check_unique(conn, table, column, description):
    dupes = conn.execute(text(
        f"SELECT COUNT(*) - COUNT(DISTINCT {column}) FROM {table} WHERE {column} IS NOT NULL"
    )).scalar()
    return CheckResult(table, column, "unique", description, dupes == 0, value=dupes,
                       detail=f"{dupes} duplicados" if dupes else "todos únicos")


def check_min_rows(conn, table, min_rows, description):
    count = conn.execute(text(f"SELECT COUNT(*) FROM {table}")).scalar()
    return CheckResult(table, None, "min_rows", description, count >= min_rows, value=count,
                       detail=f"{count} filas (mínimo: {min_rows})")


def check_value_range(conn, table, column, min_val, max_val, description):
    out = conn.execute(text(
        f"SELECT COUNT(*) FROM {table} WHERE {column} IS NOT NULL AND ({column} < {min_val} OR {column} > {max_val})"
    )).scalar()
    return CheckResult(table, column, "value_range", description, out == 0, value=out,
                       detail=f"{out} valores fuera de [{min_val}, {max_val}]" if out else f"rango OK: [{min_val}, {max_val}]")


def check_accepted_values(conn, table, column, values, description):
    quoted = ", ".join(f"'{v}'" for v in values)
    invalid = conn.execute(text(
        f"SELECT COUNT(*) FROM {table} WHERE {column} NOT IN ({quoted}) AND {column} IS NOT NULL"
    )).scalar()
    sample = [r[0] for r in conn.execute(text(
        f"SELECT DISTINCT {column} FROM {table} WHERE {column} NOT IN ({quoted}) LIMIT 5"
    ))]
    return CheckResult(table, column, "accepted_values", description, invalid == 0, value=invalid,
                       detail=f"{invalid} valores no reconocidos: {sample}" if invalid else "todos los valores son válidos")


def check_freshness(conn, table, column, max_hours, description):
    hours = conn.execute(text(
        f"SELECT EXTRACT(EPOCH FROM (NOW() - MAX({column}))) / 3600 FROM {table}"
    )).scalar()
    if hours is None:
        return CheckResult(table, column, "freshness", description, False, "sin datos en la tabla")
    passed = hours <= max_hours
    return CheckResult(table, column, "freshness", description, passed, value=round(hours, 1),
                       detail=f"última actualización: hace {round(hours, 1)}h (máximo: {max_hours}h)")


def check_custom_sql(conn, table, query, max_failures, description):
    count = conn.execute(text(query)).scalar()
    return CheckResult(table, None, "custom_sql", description, count <= max_failures, value=count,
                       detail=f"la query devolvió {count} filas problemáticas (máximo permitido: {max_failures})")
