"""PreToolUse hook for Read, Grep and Glob.

- Paths outside the project root are blocked. Skill folders are the exception:
  single files there are passed on to the normal permission prompt, except
  Tier A files. The deny rules in settings.json only cover the project.
- Grep on a folder is blocked when it could search Tier B files. Tier B needs
  permission per file, so those files must be searched by their exact path.
"""
import fnmatch
import json
import os
import re
import sys
import time

TIER_B_DIRS = {"node_modules", "build", "dist"}
TIER_B_EXTS = {"properties", "xml", "crt", "lock"}
TIER_B_NAMES = {"config.json", "package-lock.json", "pnpm-lock.yaml"}
SKILL_DIRS = ("~/.claude/skills", "~/.claude/plugins")
TIER_A_NAMES = (
    ".env", ".env.*", "*.env", "*.env.*", "*.keystore", "*.jks", "*.p12",
    "*.pem", "*.key", "*.pfx", "*.pk8", "id_rsa*", "credentials*",
    "google-services.json", "local.properties", "*.zip", "*.tar", "*.gz",
    "*.7z", "*.rar", "*.apk", "*.ipa", "*.img", "*.jar", "*.so",
)
SCAN_SECONDS = 20


def block(message):
    print(f"Read blocked: {message}", file=sys.stderr)
    sys.exit(2)


def inside(path, folder):
    path, folder = os.path.normcase(path), os.path.normcase(folder)
    try:
        return os.path.commonpath([path, folder]) == folder
    except ValueError:  # different drives on Windows
        return False


def extension(name):
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


def is_tier_b(rel):
    parts = rel.replace(os.sep, "/").lower().split("/")
    return (
        any(part in TIER_B_DIRS for part in parts[:-1])
        or parts[-1] in TIER_B_NAMES
        or extension(parts[-1]) in TIER_B_EXTS
    )


def is_tier_a(path):
    parts = path.replace(os.sep, "/").lower().split("/")
    return bool({"secrets", ".ai-policy"} & set(parts[:-1])) or any(
        fnmatch.fnmatchcase(parts[-1], name) for name in TIER_A_NAMES
    )


def glob_extensions(glob):
    """Extensions of a plain '*.c' or '*.{c,h}' glob, or None for anything else."""
    match = re.fullmatch(r"(?:\*\*/)?\*\.(?:\{([\w+,]+)\}|([\w+]+))", glob or "")
    return set((match[1] or match[2]).lower().split(",")) if match else None


def first_tier_b(folder, root, extensions):
    deadline = time.monotonic() + SCAN_SECONDS

    def fail(error):
        raise error

    for current, dirs, files in os.walk(folder, onerror=fail):
        if time.monotonic() > deadline:
            block("the folder is too large to check. Search a smaller folder or one file.")
        if ".git" in dirs:
            dirs.remove(".git")
        for name in files:
            rel = os.path.relpath(os.path.join(current, name), root)
            if is_tier_b(rel) and (extensions is None or extension(name) in extensions):
                return rel
    return None


def main():
    data = json.load(sys.stdin)
    tool, args = data["tool_name"], data["tool_input"]
    root = os.path.realpath(os.environ["CLAUDE_PROJECT_DIR"])
    base = data.get("cwd") or root
    raw = args["file_path"] if tool == "Read" else args.get("path") or base
    target = os.path.realpath(os.path.join(base, os.path.expanduser(raw)))

    if not inside(target, root):
        skills = [os.path.realpath(os.path.expanduser(d)) for d in SKILL_DIRS]
        if not any(inside(target, folder) for folder in skills):
            block("the path is outside the project root.")
        if is_tier_a(target):
            block("this is a Tier A file.")
        if tool == "Grep" and os.path.isdir(target):
            block("in a skill folder, search one file by its exact path.")

    if tool == "Glob":
        pattern = args["pattern"].replace("\\", "/")
        if pattern.startswith(("/", "~")) or ":" in pattern or ".." in pattern.split("/"):
            block("use a relative Glob pattern without '..'.")

    if tool == "Grep" and os.path.isdir(target) and inside(target, root):
        hit = first_tier_b(target, root, glob_extensions(args.get("glob")))
        if hit:
            block(
                f"this search would include Tier B files (for example {hit}). "
                "Use a smaller folder, a glob such as *.c, or the exact file path."
            )


try:
    main()
except Exception as error:
    block(f"the request could not be checked: {error}")
