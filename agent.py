"""ARA 3152. Run with --help or import run(document)."""

import argparse
import json
import sys
from contextlib import nullcontext
from pathlib import Path


AGENT = "ARA-3152"
FIELDS = {'ref': 's', 'billed_cents': 'n', 'paid_cents': 'n'}
FIELD_GUIDE = {'ref': ['texto não vazio', 'nonblank text', 'texto no vacío'],
 'billed_cents': ['inteiro ≥ 0', 'integer ≥ 0', 'entero ≥ 0'],
 'paid_cents': ['inteiro ≥ 0', 'integer ≥ 0', 'entero ≥ 0']}
LANGUAGES = ("pt", "en", "es")
TEXT = {'pt': {'invalid': 'Entrada inválida',
        'args': 'Opções inválidas',
        'read': 'Falha de leitura',
        'done': 'Fluxo concluído',
        'help': 'Lê um documento JSON de um arquivo ou da entrada padrão.',
        'lines': 'processa um lote JSON independente por linha',
        'schema': 'exibe o contrato de entrada',
        'sample': 'executa o exemplo incluído',
        'lang': 'seleciona o idioma',
        'help_flag': 'exibe esta ajuda',
        'title': 'Conciliação de faturas',
        'intent': 'Conciliar cobranças e pagamentos em centavos por referência e destacar diferenças.'},
 'en': {'invalid': 'Invalid input',
        'args': 'Invalid options',
        'read': 'Read failed',
        'done': 'Workflow complete',
        'help': 'Read one JSON document from a file or standard input.',
        'lines': 'process one independent JSON batch per line',
        'schema': 'show the input contract',
        'sample': 'run the bundled example',
        'lang': 'select language',
        'help_flag': 'show this help',
        'title': 'Invoice reconciliation',
        'intent': 'Reconcile billed and paid cents by reference and flag differences.'},
 'es': {'invalid': 'Entrada no válida',
        'args': 'Opciones no válidas',
        'read': 'Error de lectura',
        'done': 'Flujo completado',
        'help': 'Lee un documento JSON de un archivo o de la entrada estándar.',
        'lines': 'procesa un lote JSON independiente por línea',
        'schema': 'muestra el contrato de entrada',
        'sample': 'ejecuta el ejemplo incluido',
        'lang': 'selecciona el idioma',
        'help_flag': 'muestra esta ayuda',
        'title': 'Conciliación de facturas',
        'intent': 'Conciliar cargos y pagos en centavos por referencia y señalar diferencias.'}}


def require(condition, field):
    if not condition:
        raise ValueError(field)


def valid_value(kind, value):
    if kind == 'n':
        return type(value) is int and value >= 0
    if kind == 's':
        return isinstance(value, str) and bool(value.strip())
    return False


def validate(document):
    require(isinstance(document, dict) and set(document) == {"records"}, "records")
    rows = document["records"]
    require(isinstance(rows, list), "records")
    for index, row in enumerate(rows):
        prefix = f"records[{index}]"
        require(isinstance(row, dict), prefix)
        for key, kind in FIELDS.items():
            require(key in row and valid_value(kind, row[key]), f"{prefix}.{key}")
        require(set(row) == set(FIELDS), prefix)
    return rows


def groups(rows, field):
    by_key = {}
    for row in rows:
        by_key.setdefault(row[field], []).append(row)
    return by_key


def run(document):
    """Return deterministic decisions in input order unless the workflow ranks them."""
    rows = validate(document)
    result = []
    for ref, items in groups(rows, "ref").items():
        balance = sum(r["billed_cents"] - r["paid_cents"] for r in items)
        if balance:
            result.append({"ref": ref, "outstanding_cents": balance})
    return result


def write(payload, stream):
    print(json.dumps(payload, ensure_ascii=False, allow_nan=False), file=stream)


class CLI(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("argv")


def process(raw, lang, line=None):
    try:
        decisions = run(json.loads(raw))
    except (ValueError, OverflowError, RecursionError) as exc:
        if isinstance(exc, json.JSONDecodeError):
            detail = f"JSON ({exc.lineno}, {exc.colno})"
        elif type(exc) is ValueError:
            detail = str(exc)
        else:
            detail = "range"
        error = {"agent": AGENT, "error": TEXT[lang]["invalid"], "detail": detail}
        if line is not None:
            error["line"] = line
        write(error, sys.stderr)
        return False
    output = {"agent": AGENT, "lang": lang, "name": TEXT[lang]["title"],
              "status": TEXT[lang]["done"], "count": len(decisions), "items": decisions}
    if line is not None:
        output["line"] = line
    write(output, sys.stdout)
    return True


def main(argv=None):
    parser = CLI(add_help=False, allow_abbrev=False)
    parser.add_argument("file", nargs="?")
    parser.add_argument("--lang", choices=LANGUAGES, default="pt")
    mode = parser.add_mutually_exclusive_group()
    for flag in ("schema", "example", "jsonl", "help"):
        mode.add_argument("--" + flag, action="store_true")
    lang = "pt"
    try:
        options = parser.parse_args(argv)
        lang = options.lang
        if options.file and (options.example or options.schema or options.help):
            raise ValueError("file")
    except ValueError:
        write({"agent": AGENT, "error": TEXT[lang]["args"], "help": "--help"}, sys.stderr)
        return 2

    text = TEXT[lang]
    if options.help:
        print(f"{AGENT} · {text['title']}\n{text['intent']}\n{text['help']}\n")
        print("python agent.py [--lang pt|en|es] [--example | --schema | --jsonl] [FILE|-]")
        for flag, key in [("lang", "lang"), ("example", "sample"), ("schema", "schema"),
                          ("jsonl", "lines"), ("help", "help_flag")]:
            print(f"  --{flag:8} {text[key]}")
        return 0
    if options.schema:
        fields = {key: labels[LANGUAGES.index(lang)] for key, labels in FIELD_GUIDE.items()}
        write({"agent": AGENT, "description": text["intent"], "records": fields}, sys.stdout)
        return 0
    filename = options.file
    if options.example:
        filename = Path(__file__).resolve().parent / "examples" / "input.json"
    try:
        source = nullcontext(sys.stdin) if filename in (None, "-") else open(filename, encoding="utf-8-sig")
        with source as stream:
            if options.jsonl:
                success = True
                for line, raw in enumerate(stream, 1):
                    if raw.strip() and not process(raw, lang, line):
                        success = False
            else:
                success = process(stream.read(), lang)
    except (OSError, UnicodeError):
        write({"agent": AGENT, "error": text["read"]}, sys.stderr)
        return 2
    return 0 if success else 2


if __name__ == "__main__":
    raise SystemExit(main())
