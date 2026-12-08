"""Fail-closed static import-closure audit for FORGE modules.

Static-only: no claim of a runtime sandbox, transitive third-party isolation,
or immunity to reflection, source rewriting, native code or runtime codegen.
"""
from __future__ import annotations

import ast
import importlib.util
import sys
from pathlib import Path

FORGE_ROOTS = ("smc", "witness")
DYNAMIC_NAMES = {"__import__", "exec", "eval", "compile"}
DYNAMIC_ATTRS = {
    "importlib.import_module", "importlib.__import__", "importlib.reload",
    "importlib.util.spec_from_file_location", "runpy.run_module", "runpy.run_path",
    "builtins.__import__", "builtins.exec", "builtins.eval", "builtins.compile",
}


def _module_name(root, path):
    bits = list(path.relative_to(root).with_suffix("").parts)
    if bits[-1] == "__init__":
        bits.pop()
    return ".".join(bits)


def _forbidden(name):
    parts = name.replace("\\", "/").replace("/", ".").split(".")
    return any(p == "research" or p == "loom" or p.startswith("loom_") for p in parts)


def _symbol(expr, aliases):
    if isinstance(expr, ast.Name):
        return aliases.get(expr.id, expr.id)
    if isinstance(expr, ast.Attribute):
        base = _symbol(expr.value, aliases)
        return base + "." + expr.attr if base else ""
    return ""


def scan(root: Path, protected=FORGE_ROOTS):
    """Scan protected roots and all statically reachable first-party modules.

    External libraries are rejected unless part of the Python standard library.
    This freezes the audit's dependency boundary rather than guessing package safety.
    """
    root = Path(root)
    files = {_module_name(root, path): path for path in root.rglob("*.py")
             if not any(p.startswith(".") for p in path.relative_to(root).parts)}
    todo = [m for m in files if m.split(".")[0] in protected]
    seen, errors = set(), []
    while todo:
        module = todo.pop()
        if module in seen:
            continue
        seen.add(module)
        path = files[module]
        rel = path.relative_to(root).as_posix()
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        except (SyntaxError, UnicodeError) as exc:
            errors.append(f"{rel}: parse failed: {exc}")
            continue
        aliases = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for item in node.names:
                    aliases[item.asname or item.name.split(".")[0]] = (
                        item.name if item.asname else item.name.split(".")[0])
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                for item in node.names:
                    aliases[item.asname or item.name] = (node.module or "") + "." + item.name
        imports = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports += [(a.name, node.lineno) for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                base = node.module or ""
                if node.level:
                    package = module if path.name == "__init__.py" else module.rpartition(".")[0]
                    try:
                        base = importlib.util.resolve_name("." * node.level + base, package)
                    except (ImportError, ValueError):
                        errors.append(f"{rel}:{node.lineno}: relative import escapes its package")
                        continue
                imports.append((base, node.lineno))
                imports += [(base + "." + a.name, node.lineno)
                            for a in node.names if a.name != "*"]
            elif isinstance(node, ast.Call):
                target = _symbol(node.func, aliases)
                if target in DYNAMIC_NAMES or target in DYNAMIC_ATTRS:
                    errors.append(f"{rel}:{node.lineno}: dynamic import/execution is disallowed: {target}")
            elif isinstance(node, ast.Constant) and type(node.value) is str:
                literal = node.value
                if not any(c.isspace() for c in literal) and ("/" in literal or "." in literal or "\\" in literal):
                    if _forbidden(literal):
                        errors.append(f"{rel}:{node.lineno}: forbidden literal path/module {literal!r}")
        for imp, line in imports:
            if _forbidden(imp):
                errors.append(f"{rel}:{line}: forbidden import {imp}")
            if imp in files:
                todo.append(imp)
            prefix = imp.split(".")[0]
            if prefix and prefix not in sys.stdlib_module_names and prefix not in {m.split(".")[0] for m in files}:
                errors.append(f"{rel}:{line}: unreviewed external import {imp}")
    return sorted(set(errors))


def main():
    root = Path(__file__).resolve().parents[1]
    errors = scan(root)
    for error in errors:
        print(error)
    if errors:
        raise SystemExit(1)
    print("FORGE static import closure: PASS (not a runtime sandbox)")


if __name__ == "__main__":
    main()
