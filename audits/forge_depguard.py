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
    "importlib.metadata.entry_points", "pkg_resources.iter_entry_points",
    "pkgutil.iter_modules", "pkgutil.walk_packages",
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


REFLECTION_MODULES = {"importlib", "importlib.util", "importlib.metadata",
                      "builtins", "runpy", "sys", "pkgutil", "pkg_resources"}
DANGEROUS_ATTRS = {"sys.modules", "sys.path", "sys.meta_path",
                   "sys.path_hooks", "builtins.__import__", "builtins.exec",
                   "builtins.eval", "importlib.import_module",
                   "importlib.metadata.entry_points", "pkg_resources.iter_entry_points",
                   "pkgutil.iter_modules", "pkgutil.walk_packages"}

def _aliases(tree):
    out = {}
    nodes = list(ast.walk(tree))
    for node in nodes:
        if isinstance(node, ast.Import):
            for item in node.names:
                out[item.asname or item.name.split(".")[0]] = (
                    item.name if item.asname else item.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.level == 0:
            for item in node.names:
                out[item.asname or item.name] = (node.module or "") + "." + item.name
    # Conservative may-alias analysis. Retain potential capabilities across
    # reassignments; this is a static detector, not runtime noninterference.
    for _ in range(len(nodes) + 1):
        changed = False
        for node in nodes:
            if isinstance(node, ast.Assign):
                targets, value = node.targets, node.value
            elif isinstance(node, ast.AnnAssign):
                targets, value = [node.target], node.value
            elif isinstance(node, ast.NamedExpr):
                targets, value = [node.target], node.value
            else:
                continue
            source = _symbol(value, out) if value is not None else ""
            if not source:
                continue
            for target in targets:
                if isinstance(target, ast.Name) and target.id not in out:
                    out[target.id] = source
                    changed = True
        if not changed:
            break
    return out

def _witness_import_poisoning_only(node, parents, rel):
    """Allow only the witness's existing negative smc import sentinel."""
    if rel != "witness/__main__.py":
        return False
    subscript = parents.get(node)
    assignment = parents.get(subscript)
    return (isinstance(subscript, ast.Subscript) and
            subscript.value is node and
            isinstance(subscript.slice, ast.Constant) and
            subscript.slice.value == "smc" and
            isinstance(assignment, ast.Assign) and
            len(assignment.targets) == 1 and
            assignment.targets[0] is subscript and
            isinstance(assignment.value, ast.Constant) and
            assignment.value.value is None)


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
    for file in root.rglob("*"):
        if file.is_file() and (file.suffix == ".pth" or file.name in {"sitecustomize.py", "usercustomize.py"}):
            errors.append(f"{file.relative_to(root)}: interpreter startup hook is disallowed")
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
        aliases = _aliases(tree)
        parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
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
                if target in {"getattr", "setattr", "delattr", "vars"} and node.args:
                    receiver = _symbol(node.args[0], aliases)
                    if receiver in REFLECTION_MODULES or receiver.startswith(tuple(x + "." for x in REFLECTION_MODULES)):
                        errors.append(f"{rel}:{node.lineno}: reflected module capability disallowed: {target}({receiver})")
            elif isinstance(node, ast.Attribute):
                target = _symbol(node, aliases)
                if target in DANGEROUS_ATTRS and not (target == "sys.modules" and _witness_import_poisoning_only(node, parents, rel)):
                    errors.append(f"{rel}:{node.lineno}: dynamic module capability disallowed: {target}")
            elif isinstance(node, ast.Constant) and type(node.value) is str:
                literal = node.value
                if not any(c.isspace() for c in literal) and ("/" in literal or "." in literal or "\\" in literal):
                    if _forbidden(literal):
                        errors.append(f"{rel}:{node.lineno}: forbidden literal path/module {literal!r}")
        for imp, line in imports:
            if _forbidden(imp):
                errors.append(f"{rel}:{line}: forbidden import {imp}")
            if imp in DANGEROUS_ATTRS or imp in DYNAMIC_ATTRS:
                errors.append(f"{rel}:{line}: unreviewed import capability {imp}")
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
