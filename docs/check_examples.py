"""Compare the README and docs/ with the source. Standard library only; imports no package code."""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PKG = ROOT / "ovos_media_provider_spotify"
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK", "kab", "hi-IN", "bn-IN", "mwr"]

errors = []


def check(label, got, expected):
    print(f"{label}: {got}")
    if got != expected:
        errors.append(f"{label}: page has {got}, source has {expected}")


def rows(page, header):
    """Cells of the table whose header line starts with ``header``."""
    lines = (ROOT / page).read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith(header))
    out = []
    for line in lines[start + 2:]:
        if not line.startswith("|"):
            break
        out.append([cell.strip() for cell in line.strip("|").split("|")])
    return out


init = ast.parse((PKG / "__init__.py").read_text())
client = (PKG / "spotify_client.py").read_text()
project = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]
pages = ["README.md"] + [str(p.relative_to(ROOT)) for p in sorted((ROOT / "docs").glob("*.md"))]
text = {page: (ROOT / page).read_text() for page in pages}

# entry point
(entry, target), = project["entry-points"]["opm.media.provider"].items()
check("setup.md entry point", re.findall(r"entry point `(\w+)` in the group `([\w.]+)`", text["docs/setup.md"]),
      [(entry, "opm.media.provider")])

# config keys and defaults: the class reads them, the loader reads `enabled`
read = {node.args[0].value: json.dumps(node.args[1].value) for node in ast.walk(init)
        if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get"}
table = {key.strip("`"): default.strip("`") for key, default, _ in rows("README.md", "| Key |")}
check("README.md config table", table, {**read, "enabled": "true"})

# every json block parses and configures the entry point with known keys
for page in pages:
    for block in re.findall(r"```json\n(.*?)```", text[page], re.S):
        providers = json.loads(block)["intents"]["ovos-ocp-pipeline-plugin"]["media_providers"]
        check(f"{page} json provider", list(providers), [entry])
        check(f"{page} json keys known", sorted(set(providers[entry]) - set(table)), [])
        for key, value in providers[entry].items():
            if key != "enabled":
                check(f"{page} json {key}", json.dumps(value), table.get(key))

# every python block parses and imports the entry point class
for page in pages:
    for block in re.findall(r"```python\n(.*?)```", text[page], re.S):
        names = [a.name for n in ast.walk(ast.parse(block)) if isinstance(n, ast.ImportFrom)
                 and n.module == PKG.name for a in n.names]
        check(f"{page} python import", names, [target.split(":")[1]])

# language table
vocs = {}
for path in (PKG / "locale").glob("*/spotify.voc"):
    words = re.fullmatch(r"\((.*)\) spotify", path.read_text().strip()).group(1)
    vocs[path.parent.name] = [w for w in words.split("|") if w]
language_rows = rows("docs/search.md", "| Language |")
check("search.md language order", [r[0] for r in language_rows], LEADERS + sorted(set(vocs) - set(LEADERS)))
check("search.md languages with a file", {lang: re.findall(r"`([^`]+)`", words)
                                          for lang, kind, words in language_rows if kind == "own"}, vocs)
for lang, kind, _ in language_rows:
    if kind != "own":
        check(f"search.md {lang} uses a file that exists", kind.removeprefix("uses ") in vocs and lang not in vocs, True)

# result fields
release, = [n for n in ast.walk(init) if isinstance(n, ast.Call) and ast.unparse(n.func) == "Release"]
check("search.md result fields", [r[0].strip("`") for r in rows("docs/search.md", "| Field |")],
      [k.arg for k in release.keywords])

# served media type
served, = [n.value for n in ast.walk(init)
           if isinstance(n, ast.AnnAssign) and ast.unparse(n.target) == "SERVED_MEDIA"]
check("search.md serves music", "declares that it serves music" in text["docs/search.md"],
      ast.unparse(served) == "{MediaType.MUSIC}")

# names that the pages take from the client source
for name in ("ocp_spotify", "SPOTIFY_SKILL_CREDS_DIR"):
    check(f"setup.md names {name}", f"`{name}`" in text["docs/setup.md"], f'"{name}"' in client)
message = "Spotify search step failed:"
check(f"setup.md log line {message!r}", f"`{message}`" in text["docs/setup.md"],
      message in (PKG / "__init__.py").read_text())

for error in errors:
    print("FAIL", error, file=sys.stderr)
print(f"pages read: {len(pages)}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
