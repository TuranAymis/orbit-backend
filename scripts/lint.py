"""Static checks for the backend, standard library only (docs/DECISIONS.md).

Usage: python scripts/lint.py [path ...]   (default: app alembic scripts)

Reports syntax errors, undefined names, unused imports, bare excepts and leftover
breakpoints. Add `# noqa` to a line to accept it. Exit code: 0 clean, 1 findings.
"""

import ast
import builtins
import re
import symtable
import sys
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PATHS = ("app", "alembic", "scripts")
MODULE_NAMES = {"__file__", "__name__", "__doc__", "__package__", "__spec__", "__path__"}
KNOWN_NAMES = set(dir(builtins)) | MODULE_NAMES
IDENTIFIER = re.compile(r"[A-Za-z_]\w*")

Finding = tuple[int, str]


def _scopes(table: symtable.SymbolTable) -> Iterator[symtable.SymbolTable]:
    yield table
    for child in table.get_children():
        yield from _scopes(child)


def _quoted_names(tree: ast.AST) -> set[str]:
    """Names inside string annotations such as `Mapped["User"]` and in `__all__`."""
    roots: list[ast.AST] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef) and node.returns:
            roots.append(node.returns)
        elif isinstance(node, ast.arg | ast.AnnAssign) and node.annotation:
            roots.append(node.annotation)
        elif isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "__all__" for target in node.targets
        ):
            roots.append(node.value)
    return {
        name
        for root in roots
        for node in ast.walk(root)
        if isinstance(node, ast.Constant) and isinstance(node.value, str)
        for name in IDENTIFIER.findall(node.value)
    }


def _undefined_names(source: str, filename: str, tree: ast.AST) -> Iterator[Finding]:
    module = symtable.symtable(source, filename, "exec")
    defined = {
        symbol.get_name()
        for scope in _scopes(module)
        for symbol in scope.get_symbols()
        if (symbol.is_assigned() or symbol.is_imported() or symbol.is_namespace())
        and (scope is module or symbol.is_declared_global())
    }
    missing = {
        symbol.get_name()
        for scope in _scopes(module)
        for symbol in scope.get_symbols()
        if symbol.is_referenced()
        and (symbol.is_global() or scope is module)
        and symbol.get_name() not in defined | KNOWN_NAMES
    }
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in missing:
            yield node.lineno, f"undefined name '{node.id}'"


def _unused_imports(tree: ast.AST) -> Iterator[Finding]:
    used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)} | _quoted_names(tree)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Import | ast.ImportFrom):
            continue
        if isinstance(node, ast.ImportFrom) and node.module == "__future__":
            continue
        for alias in node.names:
            name = alias.asname or alias.name.split(".")[0]
            if name != "*" and name not in used:
                yield alias.lineno, f"unused import '{name}'"


def _risky_statements(tree: ast.AST) -> Iterator[Finding]:
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            yield node.lineno, "bare except"
        elif (
            isinstance(node, ast.Call)
            and isinstance(node.func, ast.Name)
            and node.func.id == "breakpoint"
        ):
            yield node.lineno, "leftover breakpoint()"


def check_source(source: str, filename: str) -> list[Finding]:
    try:
        # compile() also rejects errors ast.parse() accepts, such as a top-level return.
        compile(source, filename, "exec", dont_inherit=True)
        tree = ast.parse(source, filename)
        findings = [*_undefined_names(source, filename, tree), *_risky_statements(tree)]
    except SyntaxError as error:
        return [(error.lineno or 1, f"syntax error: {error.msg}")]

    # Package __init__ files import names to re-export them.
    if Path(filename).name != "__init__.py":
        findings += _unused_imports(tree)

    lines = source.splitlines()
    return sorted({item for item in findings if "# noqa" not in lines[item[0] - 1]})


def main(arguments: list[str]) -> int:
    targets = [Path(item) for item in arguments] or [ROOT / item for item in DEFAULT_PATHS]
    files: list[Path] = []
    for target in targets:
        if not target.exists():
            print(f"lint: path not found: {target}", file=sys.stderr)
            return 1
        files += sorted(target.rglob("*.py")) if target.is_dir() else [target]
    if not files:
        print("lint: no Python files found", file=sys.stderr)
        return 1

    count = 0
    for path in files:
        for line, message in check_source(path.read_text(encoding="utf-8-sig"), str(path)):
            print(f"{path}:{line}: {message}")
            count += 1
    print(f"lint: {len(files)} files, {count} findings")
    return 1 if count else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
