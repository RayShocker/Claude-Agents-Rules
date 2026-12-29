"""PreToolUse hook: allow writes only to README.md, CHANGELOG.md and docs/**/*.md."""
import json
import os
import sys

try:
    data = json.load(sys.stdin)
    root = os.path.realpath(os.environ["CLAUDE_PROJECT_DIR"])
    target = os.path.realpath(os.path.join(root, data["tool_input"]["file_path"]))
    rel = os.path.relpath(target, root).replace(os.sep, "/")
    allowed = rel in ("README.md", "CHANGELOG.md") or (
        rel.startswith("docs/") and rel.endswith(".md")
    )
except Exception as error:
    print(f"Write blocked, the path could not be checked: {error}", file=sys.stderr)
    sys.exit(2)

if not allowed:
    print(f"Write blocked: {rel} is not a documentation file. Propose a diff instead.", file=sys.stderr)
    sys.exit(2)
