# ARA 3152 · Invoice reconciliation

![ARA 3152](docs/banner.svg)

[English](README.md) · [Português](README.pt-BR.md) · [Español](README.es.md)

Reconcile billed and paid cents by reference and flag differences.

The original `agent.py`, `examples/`, `test_agent.py` and `.github/workflows/agent.yml` from the first version of this repository was **kept unchanged**; this complement adds the web interface, separated trilingual READMEs, changelog, license, banner and interface tests.

## Web interface

Open `index.html` in a browser (or the GitHub Pages site when published). Edit the rows, press **Calculate**, and read the decisions. Rows and language preference stay only in your browser (`localStorage`); no account and nothing is sent anywhere.

## Input fields

| JSON | Input fields | |
|---|---|---|
| `ref` | Reference | nonblank text |
| `billed_cents` | Billed (cents) | integer ≥ 0 |
| `paid_cents` | Paid (cents) | integer ≥ 0 |

## Run

```sh
python agent.py --lang en examples/input.json
python agent.py --schema
python agent.py --lang en --jsonl < batches.jsonl
python -m unittest -v
node tests/run.mjs
```

## Bundled example decisions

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

In **Actions → Run agent → Run workflow**, choose the language and paste a JSON batch. Leave the field empty to run the example. Download the `decisions` artifact for the output.

## Honest limits

This is a small deterministic calculator, not a warehouse/inventory system: it does not connect to any ERP, carrier or marketplace, does not validate against real stock, and its decisions are only as good as the rows you type. Money values are integer cents where the field says so.
