"""Compare the tables and examples of the pages with the source. Reads the source as text."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
TEXT = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in PAGES}
ALL = "\n".join(TEXT.values())
ENGINE_SRC = (ROOT / "ovos_a2a_solver/engine.py").read_text(encoding="utf-8")
CLIENT_SRC = (ROOT / "ovos_a2a_solver/client.py").read_text(encoding="utf-8")
ENGINE = ast.parse(ENGINE_SRC)
CLIENT = ast.parse(CLIENT_SRC)
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
errors = []
checked = 0


def check(what, got, want):
    global checked
    checked += 1
    if got != want:
        errors.append(f"{what}: pages {got!r}, source {want!r}")


def table(page, header):
    """Rows of the table of ``page`` whose first header cell is ``header``."""
    rows, inside = [], False
    for line in TEXT[page].splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0] == header:
            inside = True
        elif inside and line.startswith("|"):
            if not set(cells[0]) <= {"-"}:
                rows.append(cells)
        elif inside:
            break
    if not rows:
        errors.append(f"{page}: no table with the header {header!r}")
    return rows


def ticked(text):
    return re.findall(r"`([^`]+)`", text)


def classdef(tree, name):
    return next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == name)


def assigned(tree, name):
    node = next(n for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == name)
    return ast.unparse(node.value)


def signature(cls, name, skip=()):
    fn = next(n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name == name)
    args = fn.args.args[1:]
    defaults = [None] * (len(args) - len(fn.args.defaults)) + list(fn.args.defaults)
    parts = [a.arg if d is None else f"{a.arg}={ast.unparse(d)}"
             for a, d in zip(args, defaults) if a.arg not in skip]
    return f"{name}({', '.join(parts)})".replace("'", '"')


def public_methods(cls):
    return {n.name for n in cls.body if isinstance(n, ast.FunctionDef) and not n.name.startswith("_")}


# Settings: every self.config.get of the engine, with its default.
settings = {}
for node in ast.walk(ENGINE):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        key = node.args[0].value
        settings[key] = node.args[1].value if len(node.args) > 1 else None
rows = {ticked(r[0])[0]: r[1] for r in table("README.md", "Key")}
check("settings keys", sorted(rows), sorted(settings))
for key, default in settings.items():
    cell = rows.get(key, "")
    if default in (None, ""):
        check(f"default of {key}", cell.startswith("none"), True)
    else:
        check(f"default of {key}", ticked(cell), [json.dumps(default)])

# Names: package, plugin id and entry point group.
(group, points), = PROJECT["entry-points"].items()
(plugin_id, _), = points.items()
for name in (PROJECT["name"], plugin_id, group):
    check(f"README names {name}", f"`{name}`" in TEXT["README.md"], True)

# Persona JSON blocks: valid JSON, the plugin id as handler, only known settings.
for page, text in TEXT.items():
    for block in re.findall(r"```json\n(.*?)```", text, re.S):
        data = json.loads(block)
        if "handlers" in data:
            check(f"{page} persona handler", plugin_id in data["handlers"], True)
            check(f"{page} persona keys", sorted(set(data.get(plugin_id, {})) - set(settings)), [])
    for block in re.findall(r"```python\n(.*?)```", text, re.S):
        ast.parse(block)

# Session limit and task states.
check("session limit", f"`{assigned(CLIENT, 'MAX_SESSIONS')}`" in TEXT["docs/conversations.md"], True)
open_states = re.findall(r"TASK_STATE_\w+", assigned(CLIENT, "_OPEN_STATES"))
failed_states = re.findall(r"TASK_STATE_\w+", assigned(CLIENT, "_FAILED_STATES"))
states = {ticked(r[0])[0]: r[1] for r in table("docs/conversations.md", "Task state")}
check("open states", sorted(s for s, c in states.items() if c.startswith("Keeps")), sorted(open_states))
check("failed states", sorted(s for s, c in states.items() if "RuntimeError" in c), sorted(failed_states))
check("states", sorted(states), sorted(open_states + failed_states + ["TASK_STATE_COMPLETED"]))

# Agent errors.
task_gone = re.findall(r"\w+Error", assigned(CLIENT, "_TASK_GONE"))
context_gone = re.findall(r"\w+Error", assigned(CLIENT, "_CONTEXT_GONE"))
rows = table("docs/conversations.md", "Agent answer")
named = [ticked(r[0]) for r in rows]
check("task errors, message with a task", named[0], task_gone)
check("task errors, message without a task", named[1], task_gone)
check("context errors", named[2], context_gone)

# Public API.
client = classdef(CLIENT, "A2AClient")
engine = classdef(ENGINE, "A2AChatEngine")
api = TEXT["docs/python-api.md"]
ctor = signature(client, "__init__").replace("__init__", "A2AClient")
check("A2AClient constructor", f"`{ctor}`" in api, True)
first, second = api.split("## A2AChatEngine")
for label, cls, part, skip in (("A2AClient methods", client, first, ()),
                               ("A2AChatEngine methods", engine, second, ("lang", "units", "tools"))):
    check(label, sorted(re.findall(r"^\| `(\w+\([^`]*\))` \|", part, re.M)),
          sorted(signature(cls, m, skip) for m in public_methods(cls)))
for cls_name in ("AgentCard", "AgentSkill"):
    fields = [n.target.id for n in classdef(CLIENT, cls_name).body if isinstance(n, ast.AnnAssign)]
    check(f"{cls_name} fields", [ticked(r[0])[0] for r in table("docs/python-api.md", f"`{cls_name}` field")], fields)
init = ast.parse((ROOT / "ovos_a2a_solver/__init__.py").read_text(encoding="utf-8"))
for name in ast.literal_eval(assigned(init, "__all__")):
    check(f"export {name} on the API page", f"`{name}`" in api, True)

# Log lines that the pages quote from this source.
source = re.sub(r'"\s*\n\s*f?"', "", ENGINE_SRC + CLIENT_SRC)
for quoted in ("could not fetch agent card", "A2AChatEngine: task failed:",
               "A2AChatEngine: streaming task failed:", "streaming requested but agent card reports",
               "the agent answered without any text part", "'agent_url' is required in engine_config",
               "A2A task ended in "):
    check(f"log line {quoted!r}", (quoted in ALL, quoted in source), (True, True))

for error in errors:
    print(error)
print(f"compared {checked} items on {len(PAGES)} pages, differences: {len(errors)}")
sys.exit(1 if errors else 0)
