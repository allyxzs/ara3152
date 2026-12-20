# ARA 3152 · Conciliación de facturas

![ARA 3152](docs/banner.svg)

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Conciliar cargos y pagos en centavos por referencia y señalar diferencias.

El `agent.py` original, `examples/`, `test_agent.py` y `.github/workflows/agent.yml` de la primera versión de este repositorio se **mantuvo sin cambios**; este complemento añade la interfaz web, READMEs trilingües separados, changelog, licencia, banner y pruebas de la interfaz.

## Interfaz web

Abre `index.html` en el navegador (o el sitio de GitHub Pages cuando se publique). Edita las filas, pulsa **Calcular** y lee las decisiones. Las filas y la preferencia de idioma quedan solo en tu navegador (`localStorage`); sin cuenta y nada se envía.

## Campos de entrada

| JSON | Campos de entrada | |
|---|---|---|
| `ref` | Referencia | texto no vacío |
| `billed_cents` | Cobrado (centavos) | entero ≥ 0 |
| `paid_cents` | Pagado (centavos) | entero ≥ 0 |

## Cómo ejecutar

```sh
python agent.py --lang es examples/input.json
python agent.py --schema
python agent.py --lang es --jsonl < batches.jsonl
python -m unittest -v
node tests/run.mjs
```

## Decisiones del ejemplo incluido

[examples/input.json](examples/input.json) → [examples/expected.json](examples/expected.json)

```json
[
  {
    "ref": "Q",
    "outstanding_cents": 50
  }
]
```

## GitHub Actions

En **Actions → Run agent → Run workflow**, elige el idioma y pega un lote JSON. Deja el campo vacío para ejecutar el ejemplo. Descarga el artefacto `decisions` para obtener la salida.

## Límites honestos

Es una calculadora determinista pequeña, no un sistema de inventario: no se conecta a ningún ERP, transportista o marketplace, no valida contra stock real, y las decisiones valen lo que valgan las filas escritas. Los valores monetarios son centavos enteros donde el campo lo indica.
