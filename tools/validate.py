#!/usr/bin/env python3
"""Validate this repository before a commit or release. Standard library only.

Usage: python tools/validate.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
NAME = "first-principles-studio"
PLUGIN = ROOT / "plugins" / NAME
SKILL = PLUGIN / "skills" / NAME
SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
LINK = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
PRIVATE = re.compile(r"[A-Za-z]:\\Users\\|/(?:Users|home)/[a-z]|[\w.+-]+@[\w-]+\.(?:com|net|org|io)\b"
                     r"|gh[pousr]_\w{20,}|sk-[\w-]{20,}|AKIA[0-9A-Z]{16}")


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        return {}
    pairs = (line.split(":", 1) for line in match[1].splitlines() if re.match(r"[a-z-]+:", line))
    return {key: value.strip() for key, value in pairs}


def main():
    problems = []

    def need(ok, message):
        if not ok:
            problems.append(message)

    skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    fields = frontmatter(skill_text)
    name, description = fields.get("name", ""), fields.get("description", "")
    need(name == SKILL.name, "skill name must match its folder")
    need(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) and len(name) <= 64, "invalid skill name")
    need(1 <= len(description) <= 1024, "description must be 1-1024 characters")
    need(": " not in description and not set("<>") & set(description),
         "description has characters that break YAML or uploads")
    need(set(fields) <= SPEC_FIELDS, f"unknown frontmatter: {set(fields) - SPEC_FIELDS}")
    need(len(skill_text.splitlines()) < 500, "SKILL.md should stay under 500 lines")
    need(len(list(SKILL.rglob("SKILL.md"))) == 1, "a skill holds exactly one SKILL.md")

    plugin = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    entry = market["plugins"][0]
    need(plugin["name"] == entry["name"] == NAME, "plugin names differ between manifests")
    need((ROOT / entry["source"]).resolve() == PLUGIN, "marketplace source does not point at the plugin")
    version = plugin["version"]
    need(f'version: "{version}"' in skill_text, "SKILL.md version differs from plugin.json")
    need(f"## {version}" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"),
         "CHANGELOG.md has no entry for this version")

    linked = set()
    for doc in ROOT.rglob("*.md"):
        text = doc.read_text(encoding="utf-8")
        for target in LINK.findall(text):
            if re.match(r"[a-z]+:|#", target):
                continue
            path = (doc.parent / target.split("#")[0]).resolve()
            need(path.exists(), f"{doc.relative_to(ROOT)}: broken link {target}")
            if doc == SKILL / "SKILL.md":
                linked.add(path)
    for ref in (SKILL / "references").glob("*.md"):
        need(ref.resolve() in linked, f"SKILL.md never links to {ref.name}")

    for path in ROOT.rglob("*"):
        if path.is_file() and ".git" not in path.parts and path.suffix in {".md", ".json", ".yaml", ".yml", ".py", ".sh"}:
            if path == pathlib.Path(__file__).resolve():
                continue
            hit = PRIVATE.search(path.read_text(encoding="utf-8"))
            need(not hit, f"{path.relative_to(ROOT)}: possible private data or secret")

    for problem in problems:
        print("FAIL:", problem)
    print("validation failed" if problems else f"{NAME} {version}: valid")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())
