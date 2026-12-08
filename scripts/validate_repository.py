"""Validate publication hygiene and syntax; does not execute scientific analyses."""
from __future__ import annotations

import argparse
import ast
import builtins
import json
from pathlib import Path
import re
import sys
import symtable


MACHINE_PATH = re.compile(r"(?:/Users/|/home/|/mnt/[A-Za-z]|/Volumes/|\b[A-Za-z]:[\\/])")


def validate(root: Path) -> dict:
    errors = []
    if (root / "data").exists() or (root / "Data").exists():
        errors.append("This code-only release must not include a data directory.")
    counts = {"notebooks": 0, "python_files": 0, "code_cells": 0}
    try:
        import nbformat
        from IPython.core.inputtransformer2 import TransformerManager
    except ImportError:
        raise SystemExit("Install nbformat and IPython to validate notebooks.")
    transformer = TransformerManager()
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if path.is_dir() and path.name in {"variants", "exploratory", "examples"}:
            errors.append(f"{rel}: alternative branches must remain outside this main-workflow release")
        if any(part.startswith(".") or part in {"data", "results", "third_party", "__pycache__"} for part in rel.parts):
            continue
        if path.suffix not in {".py", ".ipynb"}:
            continue
        if path == Path(__file__).resolve():
            continue
        if path.suffix == ".py":
            counts["python_files"] += 1
            sources = [("script", path.read_text(encoding="utf-8"))]
        else:
            counts["notebooks"] += 1
            try:
                nb = nbformat.read(path, as_version=4)
                nbformat.validate(nb)
            except Exception as exc:
                errors.append(f"{rel}: invalid notebook: {exc}")
                continue
            sources = []
            for i, cell in enumerate(nb.cells, 1):
                if cell.cell_type != "code":
                    continue
                counts["code_cells"] += 1
                if cell.get("outputs") or cell.get("execution_count") is not None:
                    errors.append(f"{rel}: cell {i}: saved execution state")
                if not cell.source.strip():
                    errors.append(f"{rel}: cell {i}: empty code cell")
                if not re.search(r"(?im)^\s*#.*\bstep\b", cell.source):
                    errors.append(f"{rel}: cell {i}: missing English step comment")
                sources.append((f"cell {i}", cell.source))
        known_names = set(dir(builtins)) | {"display", "get_ipython", "__name__", "__file__", "__builtins__"}
        for label, source in sources:
            if re.search(r"prism", source, re.IGNORECASE):
                errors.append(f"{rel}: {label}: legacy project name; use VISMORE")
            # Match actual literals/lines rather than markdown documentation.
            if MACHINE_PATH.search(source):
                errors.append(f"{rel}: {label}: machine-specific absolute path")
            try:
                transformed = transformer.transform_cell(source) if path.suffix == ".ipynb" else source
                ast.parse(transformed, filename=f"{rel}:{label}")
                if path.suffix == ".ipynb":
                    table = symtable.symtable(transformed, str(rel), "exec")
                    defined = {symbol.get_name() for symbol in table.get_symbols()
                               if symbol.is_assigned() or symbol.is_imported() or symbol.is_namespace()}
                    used = {symbol.get_name() for symbol in table.get_symbols() if symbol.is_referenced()}
                    missing = used - known_names - defined
                    if missing:
                        errors.append(f"{rel}: {label}: top-level names without earlier definitions: {sorted(missing)}")
                    known_names.update(defined)
            except SyntaxError as exc:
                errors.append(f"{rel}: {label}: syntax line {exc.lineno}: {exc.msg}")
    return {
        "status": "passed" if not errors else "failed",
        "python": sys.version.split()[0],
        "scope": "Notebook schema, Python syntax, top-level cell-name dependencies, cleared outputs, English step labels, portable paths, VISMORE naming and code-only packaging; no scientific execution. The name check does not prove branch or file dependencies.",
        "counts": counts,
        "errors": errors,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    result = validate(args.root.resolve())
    text = json.dumps(result, indent=2, ensure_ascii=False)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text + "\n", encoding="utf-8")
    print(text)
    sys.exit(bool(result["errors"]))
