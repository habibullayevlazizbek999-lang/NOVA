"""Extract NOVA translation msgids without requiring GNU gettext tools.

Run from the project root:

    python scripts/extract_translations.py

The output (locale/msgids.json) is a development aid used to maintain the
hand-authored .po catalogs. It is not needed at runtime.
"""
import ast
import json
import os
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django  # noqa: E402

django.setup()

from django.template.base import NodeList  # noqa: E402
from django.template.loader import get_template  # noqa: E402
from django.templatetags.i18n import BlockTranslateNode, TranslateNode  # noqa: E402

GETTEXT_CALLS = {"gettext", "gettext_lazy", "ngettext", "ngettext_lazy", "_"}
messages = {}


def add(msgid, plural=None):
    if not isinstance(msgid, str) or not msgid:
        return
    messages.setdefault(msgid, {"singular": msgid, "plural": plural or ""})
    if plural and not messages[msgid]["plural"]:
        messages[msgid]["plural"] = plural


def literal(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


class TranslationVisitor(ast.NodeVisitor):
    def visit_Call(self, node):
        name = ""
        if isinstance(node.func, ast.Name):
            name = node.func.id
        elif isinstance(node.func, ast.Attribute):
            name = node.func.attr
        if name in GETTEXT_CALLS and node.args:
            first = literal(node.args[0])
            second = literal(node.args[1]) if len(node.args) > 1 else None
            if first is not None:
                add(first, second)
        self.generic_visit(node)


def extract_python():
    for path in sorted(BASE_DIR.rglob("*.py")):
        if "locale" in path.parts or "migrations" in path.parts or "scripts" in path.parts:
            continue
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        except (SyntaxError, UnicodeDecodeError):
            continue
        TranslationVisitor().visit(tree)


def find_nodelists(value, seen):
    """Yield every NodeList reachable from a node, including {% if %} branches."""
    if id(value) in seen:
        return
    seen.add(id(value))
    if isinstance(value, NodeList):
        yield value
    elif isinstance(value, dict):
        for item in value.values():
            yield from find_nodelists(item, seen)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from find_nodelists(item, seen)
    elif hasattr(value, "__dict__"):
        for item in vars(value).values():
            yield from find_nodelists(item, seen)


def walk_nodelist(nodelist, seen):
    for node in nodelist:
        if id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, TranslateNode):
            msgid = getattr(node.filter_expression.var, "literal", None)
            if isinstance(msgid, str):
                add(msgid)
        elif isinstance(node, BlockTranslateNode):
            singular, _ = node.render_token_list(node.singular)
            plural = ""
            if node.plural:
                plural, _ = node.render_token_list(node.plural)
            add(singular, plural)

        for child in find_nodelists(node, set()):
            if id(child) not in seen:
                seen.add(id(child))
                walk_nodelist(child, seen)


def extract_templates():
    for path in sorted((BASE_DIR / "templates").rglob("*.html")):
        name = str(path.relative_to(BASE_DIR / "templates")).replace("\\", "/")
        template = get_template(name)
        walk_nodelist(template.template.nodelist, set())


def main():
    extract_python()
    extract_templates()
    out = BASE_DIR / "locale" / "msgids.json"
    out.parent.mkdir(exist_ok=True)
    payload = [messages[key] for key in sorted(messages)]
    out.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Extracted {len(payload)} messages to {out.relative_to(BASE_DIR)}")


if __name__ == "__main__":
    main()
