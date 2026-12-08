"""Static import/data dependency gate for receipt-producing SMC v0.1 sources.

This is an audit lint, NOT an executable sandbox or formal dependency proof.
"""
from __future__ import annotations

import ast
import importlib.util
import sys
from pathlib import Path

TRUSTED_PACKAGE = "smc"
DECLARED_INPUTS = frozenset({
    "data/demo_corpus_0.txt",
    "data/gematria_test_vectors.json",
    "data/prereg_gec_stats_demo.json",
})
DISALLOWED_MODULE_ROOTS = frozenset({"importlib", "runpy", "pkgutil", "pkg_resources", "site"})
DISALLOWED_CALLS = frozenset({"__import__", "exec", "eval", "compile"})
DISALLOWED_SYS_ATTRS = frozenset({"modules", "meta_path", "path_hooks"})


def _dotted(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        base = _dotted(node.value)
        return base + "." + node.attr if base else ""
    return ""


def _module_for(root, path):
    parts = path.relative_to(root).with_suffix("").parts
    return ".".join(parts[:-1] if parts[-1] == "__init__" else parts)


def scan(root: Path) -> list[str]:
    """Fail closed on unmanaged Python dependencies; report path/line failures."""
    root = Path(root)
    package_dir = root / TRUSTED_PACKAGE
    issues = []
    if not package_dir.is_dir() or not (package_dir / "kernel.py").is_file():
        return ["smc/kernel.py: missing trusted receipt-producing package"]
    modules = {_module_for(root, p) for p in package_dir.rglob("*.py")}
    for path in sorted(package_dir.rglob("*.py")):
        rel = path.relative_to(root).as_posix()
        module = _module_for(root, path)
        pkg = module if path.name == "__init__.py" else module.rpartition(".")[0]
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=rel)
        except (SyntaxError, UnicodeError) as exc:
            issues.append(f"{rel}: unparsable trusted source: {exc}")
            continue
        aliases = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    name = alias.name
                    aliases[alias.asname or name.split(".")[0]] = name if alias.asname else name.split(".")[0]
                    prefix = name.split(".")[0]
                    if prefix in DISALLOWED_MODULE_ROOTS:
                        issues.append(f"{rel}:{node.lineno}: dynamic-loader module disallowed: {name}")
                    elif prefix == TRUSTED_PACKAGE and name not in modules:
                        issues.append(f"{rel}:{node.lineno}: missing protected module: {name}")
                    elif prefix != TRUSTED_PACKAGE and prefix not in sys.stdlib_module_names:
                        issues.append(f"{rel}:{node.lineno}: unfingerprinted Python dependency: {name}")
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    try:
                        resolved = importlib.util.resolve_name("." * node.level + (node.module or ""), pkg)
                    except (ImportError, ValueError) as exc:
                        issues.append(f"{rel}:{node.lineno}: invalid relative import: {exc}")
                        continue
                    if resolved.split(".")[0] != TRUSTED_PACKAGE:
                        issues.append(f"{rel}:{node.lineno}: relative import escapes protected package: {resolved}")
                    elif resolved not in modules:
                        issues.append(f"{rel}:{node.lineno}: missing protected module: {resolved}")
                else:
                    name = node.module or ""
                    prefix = name.split(".")[0]
                    if prefix in DISALLOWED_MODULE_ROOTS:
                        issues.append(f"{rel}:{node.lineno}: dynamic-loader module disallowed: {name}")
                    elif prefix == TRUSTED_PACKAGE and name not in modules:
                        issues.append(f"{rel}:{node.lineno}: missing protected module: {name}")
                    elif prefix != TRUSTED_PACKAGE and prefix not in sys.stdlib_module_names:
                        issues.append(f"{rel}:{node.lineno}: unfingerprinted Python dependency: {name}")
                for alias in node.names:
                    aliases[alias.asname or alias.name] = (node.module or "") + "." + alias.name
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and _dotted(node.func) in DISALLOWED_CALLS:
                issues.append(f"{rel}:{node.lineno}: dynamic code operation disallowed: {_dotted(node.func)}")
            elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                if aliases.get(node.value.id, node.value.id) == "sys" and node.attr in DISALLOWED_SYS_ATTRS:
                    issues.append(f"{rel}:{node.lineno}: dynamic module registry access disallowed: sys.{node.attr}")
    data_file = package_dir / "data.py"
    if not data_file.is_file():
        issues.append("smc/data.py: missing declared input loader")
    else:
        try:
            tree = ast.parse(data_file.read_text(encoding="utf-8"))
            observed = {"data/" + node.value for node in ast.walk(tree)
                        if isinstance(node, ast.Constant) and type(node.value) is str
                        and (node.value.endswith(".json") or node.value.endswith(".txt"))}
            if observed != DECLARED_INPUTS:
                issues.append(f"smc/data.py: declared literal input set differs: {sorted(observed)}")
        except (SyntaxError, UnicodeError) as exc:
            issues.append(f"smc/data.py: cannot parse input loader: {exc}")
    for path in sorted(DECLARED_INPUTS):
        if not (root / path).is_file():
            issues.append(f"{path}: missing declared input")
    for path in root.rglob("*"):
        if path.is_file() and (path.suffix == ".pth" or path.name in ("sitecustomize.py", "usercustomize.py")):
            issues.append(f"{path.relative_to(root)}: interpreter startup hook disallowed")
    return sorted(set(issues))


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    issues = scan(root)
    for issue in issues:
        print(issue)
    if issues:
        return 1
    print("SMC static receipt producer boundary: PASS (no runtime containment claim)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
