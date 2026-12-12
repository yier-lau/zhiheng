#!/usr/bin/env python3
"""Check the public candidate and optionally build its installable ZIP."""
import argparse
import os
from hashlib import sha256
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

try:
    import yaml
except ImportError:
    sys.exit("Install PyYAML with python3 -m pip install -r tools/requirements.txt")

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "zhiheng"
TAG = "v0.2.0-beta.1"
RUNTIME = {
    "SKILL.md", "START.md",
    "references/business-growth.md", "references/collaboration.md",
    "references/decision-and-action.md", "references/evidence-and-causality.md",
    "references/experimentation.md", "references/interaction.md",
    "references/knowledge-discovery.md", "references/privacy.md",
    "references/problem-and-model.md", "references/problem-discovery.md",
    "references/reflection.md",
    "templates/decision-record.md", "templates/experiment-record.md",
    "templates/revision-record.md",
}
DOCS = {
    ".gitignore", "README.md", "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md",
    "TESTING.md", "RELEASE.md", "docs/QUICKSTART.md", "docs/USAGE.md",
    "examples/README.md", "tools/README.md", "tools/requirements.txt", "tools/validate.py",
}
INLINE_LINK = re.compile(r"!?\[[^\]\n]+\]\(([^)\s]+)\)")
OLD_NAMES = re.compile(r"cangye-judgment|yier-judgment|一贰 · 思考与判断力")
SECRETS = re.compile(
    r"(?:gh[pousr]_[A-Za-z0-9]{25,}|github_pat_[A-Za-z0-9_]{25,}|"
    r"sk-(?:proj-)?[A-Za-z0-9_-]{24,}|AKIA[A-Z0-9]{16}|"
    r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----|"
    r"(?:api[_-]?key|access[_-]?token)\s*[:=]\s*['\"][A-Za-z0-9_-]{20,}['\"])",
    re.IGNORECASE,
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def inventory():
    paths = set()
    for directory, dirs, files in os.walk(ROOT):
        folder = Path(directory)
        for name in dirs + files:
            require(not (folder / name).is_symlink(), f"Unexpected symlink: {folder / name}")
        if folder == ROOT and ".git" in dirs:
            dirs.remove(".git")
        dirs[:] = [name for name in dirs if name != "__pycache__"]
        paths.update((folder / name).relative_to(ROOT).as_posix() for name in files)
    return paths


def local_links(path, body):
    targets = set()
    for link in INLINE_LINK.findall(body):
        url = urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        target = (path.parent / unquote(url.path)).resolve()
        require(target.is_relative_to(ROOT) and target.is_file(), f"{path.relative_to(ROOT)}: invalid link {link}")
        targets.add(target)
    return targets


def validate():
    paths = inventory()
    expected = DOCS | {f"skills/zhiheng/{path}" for path in RUNTIME}
    if "LICENSE" in paths:
        expected.add("LICENSE")
    require(paths == expected, f"Unexpected files: {sorted(paths - expected)}; missing: {sorted(expected - paths)}")
    entry = SKILL / "SKILL.md"
    text = entry.read_text(encoding="utf-8")
    yaml_match = re.match(r"\A---\n(.+?)\n---\n", text, re.DOTALL)
    require(yaml_match, "SKILL.md has no valid frontmatter block")
    metadata = yaml.safe_load(yaml_match[1])
    require(isinstance(metadata, dict), "Frontmatter must be a mapping")
    require(set(metadata) <= {"name", "description", "license", "compatibility", "metadata"}, "Unsupported fields")
    name, description = metadata.get("name"), metadata.get("description")
    require(isinstance(name, str) and 1 <= len(name) <= 64 and name == SKILL.name
            and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name), "Invalid skill name")
    require(isinstance(description, str) and 1 <= len(description.strip()) <= 1024, "Invalid description")
    require(metadata.get("metadata") == {"author": "一贰", "version": TAG[1:]}, "Author/version mismatch")
    if metadata.get("compatibility") is not None:
        require(isinstance(metadata["compatibility"], str) and 1 <= len(metadata["compatibility"]) <= 500,
                "Invalid compatibility")
    require(("LICENSE" in paths) == ("license" in metadata), "License file and metadata must agree")
    if "license" in metadata:
        require(metadata["license"] == "MIT", "Update validator for the confirmed licensing choice")
    require(len(text.splitlines()) <= 500, "Entry exceeds recommended length")
    links = local_links(entry, text[yaml_match.end():])
    require(links == {SKILL / target for target in RUNTIME - {"SKILL.md"}}, "Check runtime reference routing")
    for relative in sorted(paths):
        path = ROOT / relative
        body = path.read_text(encoding="utf-8")
        if relative != "tools/validate.py":
            require(not SECRETS.search(body), f"Potential secret in {relative}")
            if relative != "CHANGELOG.md":
                require(not OLD_NAMES.search(body), f"Old name outside history in {relative}")
        if path.suffix == ".md":
            local_links(path, body)
    require("D01" in text and "停止" in text and "不得" in text, "Missing key entry constraints")
    print(f"PASS {len(paths)} public files, {len(RUNTIME)} Skill files, {len(links)} runtime links, YAML and boundary checks")
    return "LICENSE" in paths


def package(output, licensed):
    require(not output.resolve().is_relative_to(ROOT), "Write archives outside the public tree")
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x", compression=ZIP_DEFLATED) as archive:
        files = {name: SKILL / name for name in RUNTIME}
        if licensed:
            files["LICENSE"] = ROOT / "LICENSE"
        for relative, path in sorted(files.items()):
            info = ZipInfo(f"zhiheng/{relative}", (2026, 12, 12, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)
    with ZipFile(output) as archive:
        require(archive.testzip() is None, "ZIP failed CRC verification")
        require(set(archive.namelist()) == {f"zhiheng/{name}" for name in files}, "ZIP contents mismatch")
    print(f"SHA256 {sha256(output.read_bytes()).hexdigest()}  {output.name}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skill-zip", type=Path, help="Write an installation ZIP outside this repository")
    args = parser.parse_args()
    try:
        licensed = validate()
        if args.skill_zip:
            package(args.skill_zip, licensed)
    except (OSError, ValueError, yaml.YAMLError) as error:
        print(f"FAIL {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
