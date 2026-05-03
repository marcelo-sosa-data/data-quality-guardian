# data-quality-guardian

Validación de calidad de datos para pipelines SQL.

La idea es simple: antes de correr cualquier transformación importante, verificas que los datos sean lo que esperas. Define las reglas en YAML, ejecuta el guardian, y si algo está raro lo sabes antes de que llegue a producción.

Lo construí después de un incidente donde un reporte ejecutivo mostró clientes duplicados porque nadie validó el JOIN antes del proceso. Esa reunión no fue agradable.

---

## Checks disponibles

| Check | Qué valida |
|-------|-----------|
| `not_null` | Sin valores NULL donde no deberían estar |
| `unique` | Sin duplicados en la columna |
| `min_rows` | La tabla tiene al menos N filas |
| `value_range` | Los valores numéricos están dentro de un rango |
| `accepted_values` | Solo existen valores del listado definido |
| `freshness` | Los datos tienen menos de N horas de antigüedad |
| `custom_sql` | Una query propia que devuelve el conteo de filas problemáticas |

---

## Instalación

```bash
git clone https://github.com/marcelo-sosa-data/data-quality-guardian.git
cd data-quality-guardian
pip install -r requirements.txt
```

---

## Configuración

```yaml
# checks.yaml
database:
  connection_string: "postgresql://user:pass@localhost/mi_db"

checks:
  - table: orders
    column: order_id
    check: unique
    description: "No puede haber dos órdenes con el mismo ID"

  - table: orders
    column: customer_id
    check: not_null
    description: "Toda orden debe tener un cliente"

  - table: orders
    column: amount
    check: value_range
    min: 0
    max: 500000
    description: "Montos fuera de rango son sospechosos"

  - table: orders
    column: status
    check: accepted_values
    values: ["pending", "confirmed", "shipped", "delivered", "cancelled"]
    description: "Solo estados válidos del sistema"

  - table: orders
    column: created_at
    check: freshness
    max_hours: 24
    description: "Si tiene más de 24h sin datos, algo falló en el pipeline"

  - table: orders
    check: custom_sql
    query: >
      SELECT COUNT(*) FROM orders o
      LEFT JOIN customers c ON o.customer_id = c.id
      WHERE c.id IS NULL
    max_failures: 0
    description: "No puede haber órdenes con clientes que no existen"
```

---

## Uso

```bash
# Corre todos los checks
python -m dqg.runner

# Reporte en HTML (más fácil de compartir)
python -m dqg.runner --report html

# Si algún check falla, el proceso termina con código 1 (útil en CI/CD)
python -m dqg.runner --fail-fast
```

Output:

```
  ✓ orders.order_id       → unique           PASSED   (0 duplicados)
  ✓ orders.customer_id    → not_null         PASSED   (0 NULLs)
  ✓ orders.amount         → value_range      PASSED   ([0, 500000])
  ✗ orders.status         → accepted_values  FAILED   (5 valores no reconocidos: 'draft', 'expired')
  ✓ orders.created_at     → freshness        PASSED   (última actualización: hace 3h)
  ✗ orders               → custom_sql       FAILED   (23 órdenes sin cliente válido)

  Resultado: 4/6 checks OK | 2 fallidos
  Reporte guardado en: reports/2026-05-03_08-00.html
```

---

## Integración en tu pipeline

```python
from dqg import Guardian

guardian = Guardian("checks.yaml")
report = guardian.run()

if not report.passed:
    raise ValueError(f"Calidad de datos insuficiente: {report.summary()}")

# aquí continúas con las transformaciones
```

---

## Estructura

```
data-quality-guardian/
├── dqg/
│   ├── runner.py       # orquestador y CLI
│   ├── checks.py       # lógica de cada validación
│   ├── reporter.py     # salida en consola, CSV o HTML
│   └── models.py       # clases de resultado
├── tests/
├── checks.yaml
└── requirements.txt
```

---

## Stack

Python · SQLAlchemy · PyYAML · Jinja2

---

## Pendiente

- [ ] Compatibilidad con dbt tests
- [ ] Alertas a Slack cuando falla algún check
- [ ] Soporte para Pandas DataFrames (sin necesidad de SQL)
