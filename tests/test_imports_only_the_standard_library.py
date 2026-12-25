"""lisaba-envelope imports nothing but the standard library.

Both a terminal and the servers require it, so whatever it imports, every one
of them carries. Read from the installed package, so the suite checks what was
shipped; an import that only runs on some path counts as much as one at the
top of a module.
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

import lisaba_envelope

PACKAGE = Path(lisaba_envelope.__file__).resolve().parent
OWN = "lisaba_envelope"


def foreign_imports(source: str) -> list[str]:
    """Top-level modules imported that are neither the standard library nor
    this package."""
    found = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names = [node.module]
        else:
            continue
        for name in names:
            top = name.split(".")[0]
            if top != OWN and top not in sys.stdlib_module_names:
                found.append(f"{node.lineno}: {name}")
    return found


def test_only_the_standard_library_is_imported():
    files = sorted(PACKAGE.rglob("*.py"))
    assert files, f"no source found under {PACKAGE}"
    found = [f"{p.name}:{hit}" for p in files for hit in foreign_imports(p.read_text(encoding="utf-8"))]
    assert found == []


def test_the_check_sees_what_it_is_for():
    planted = (
        "from __future__ import annotations\n"
        "import json\n"
        "import httpx\n"
        "from lisaba.saas import x\n"
        "from lisaba_envelope import engine_reason\n"
        "from . import sibling\n"
        "def f():\n    import click\n"
    )
    assert foreign_imports(planted) == ["3: httpx", "4: lisaba.saas", "8: click"]
