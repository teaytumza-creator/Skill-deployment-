#!/usr/bin/env python3
"""Static repository checks; this does not evaluate agent behavior.

Checks cover: YAML syntax, skill frontmatter, required sidecar files,
workflow references, evaluation case structure, local links, and semantic
cross-file consistency (workflow map <-> nodes.yaml, output contract <->
skill.yaml, case node references). Semantic checks catch package
inconsistencies, not behavioral quality.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys
from typing import Any

import yaml
from yaml.constructor import ConstructorError

ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / "skills"
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VERSION_PATTERN = re.compile(r"^\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?$")
FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.S)
LINKS = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
NODE_ID = re.compile(r"^[a-z][a-z0-9_]*$")


class UniqueKeyLoader(yaml.SafeLoader):
    pass


def construct_mapping(loader: UniqueKeyLoader, node: yaml.MappingNode, deep: bool = False) -> dict[Any, Any]:
    loader.flatten_mapping(node)
    result: dict[Any, Any] = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        if key in result:
            raise ConstructorError("while constructing a mapping", node.start_mark,
                                   f"duplicate key {key!r}", key_node.start_mark)
        result[key] = loader.construct_object(value_node, deep=deep)
    return result


UniqueKeyLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construct_mapping)


class Validator:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.cache: dict[Path, Any] = {}

    def error(self, path: Path, message: str) -> None:
        self.errors.append(f"{path.relative_to(ROOT)}: {message}")

    def load_yaml(self, path: Path) -> Any:
        if path not in self.cache:
            try:
                self.cache[path] = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueKeyLoader)
            except (OSError, yaml.YAMLError) as exc:
                self.error(path, f"invalid YAML: {exc}")
                self.cache[path] = None
        return self.cache[path]

    def validate_links(self, skill_dir: Path, skill_file: Path) -> None:
        for target in LINKS.findall(skill_file.read_text(encoding="utf-8")):
            target = target.strip()
            if not target or target.startswith("#") or "://" in target or target.startswith("mailto:"):
                continue
            relative = target.split("#", 1)[0].split("?", 1)[0]
            if not relative:
                continue
            resolved = (skill_dir / relative).resolve()
            try:
                resolved.relative_to(skill_dir.resolve())
            except ValueError:
                self.error(skill_file, f"link escapes skill directory: {target}")
                continue
            if not resolved.is_file():
                self.error(skill_file, f"broken local link: {target}")

    @staticmethod
    def section(content: str, title: str) -> str | None:
        marker = f"## {title}"
        if marker not in content:
            return None
        body = content.split(marker, 1)[1]
        return body.split("\n## ", 1)[0]

    def check_workflow_map(self, skill_file: Path, content: str, node_ids: set[str]) -> None:
        body = self.section(content, "Workflow map")
        if body is None:
            self.error(skill_file, "SKILL.md requires a '## Workflow map' section listing node ids")
            return
        mapped: set[str] = set()
        for line in body.splitlines():
            stripped = line.strip()
            if not stripped.startswith("|"):
                continue
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            if len(cells) >= 2 and NODE_ID.fullmatch(cells[1] or ""):
                mapped.add(cells[1])
        for node in sorted(mapped - node_ids):
            self.error(skill_file, f"workflow map references unknown node: {node}")
        for node in sorted(node_ids - mapped):
            self.error(skill_file, f"node defined in nodes.yaml but absent from the workflow map: {node}")

    def check_output_contract(self, skill_file: Path, manifest_path: Path, content: str, manifest: dict[str, Any]) -> None:
        body = self.section(content, "Output contract")
        if body is None:
            self.error(skill_file, "SKILL.md requires an '## Output contract' section")
            return
        fields: set[str] = set()
        for line in body.splitlines():
            stripped = line.strip()
            if not stripped.startswith("|"):
                continue
            cells = [cell.strip() for cell in stripped.strip("|").split("|")]
            if not cells or not cells[0] or set(cells[0]) <= set("-: "):
                continue
            fields.add(cells[0].strip("`"))
        output = manifest.get("output", {})
        for field in output.get("required_for_complex_tasks", []):
            if field not in fields:
                self.error(skill_file, f"output contract in SKILL.md is missing field: {field}")
        for field in output.get("constructed_addendum", []):
            if field not in body:
                self.error(skill_file, f"output contract does not mention constructed addendum: {field}")
        for status in output.get("statuses", []):
            if status not in body:
                self.error(skill_file, f"output contract does not list status: {status}")

    def validate_skill(self, skill_file: Path) -> None:
        skill_dir = skill_file.parent
        name = skill_dir.name
        if not NAME_PATTERN.fullmatch(name):
            self.error(skill_file, "skill folder name must be lowercase hyphenated text")
        content = skill_file.read_text(encoding="utf-8")
        match = FRONTMATTER.match(content)
        if not match:
            self.error(skill_file, "missing or malformed YAML frontmatter")
            return
        try:
            meta = yaml.load(match.group(1), Loader=UniqueKeyLoader)
        except yaml.YAMLError as exc:
            self.error(skill_file, f"invalid frontmatter YAML: {exc}")
            return
        if not isinstance(meta, dict):
            self.error(skill_file, "frontmatter must be a mapping")
            return
        if meta.get("name") != name:
            self.error(skill_file, "frontmatter name must match folder name")
        description = meta.get("description")
        if not isinstance(description, str) or not description.strip() or len(description) > 1024:
            self.error(skill_file, "description must be non-empty and at most 1024 characters")
        metadata = meta.get("metadata", {})
        if not isinstance(metadata, dict) or not isinstance(metadata.get("version"), str):
            self.error(skill_file, "metadata.version is required")

        manifest_path = skill_dir / "skill.yaml"
        nodes_path = skill_dir / "nodes.yaml"
        tests_path = skill_dir / "tests.yaml"
        for path in (manifest_path, nodes_path, tests_path):
            if not path.is_file():
                self.error(skill_file, f"missing required file: {path.name}")
        manifest = self.load_yaml(manifest_path) if manifest_path.is_file() else None
        if isinstance(manifest, dict):
            if manifest.get("id") != name:
                self.error(manifest_path, "id must match skill folder name")
            version = manifest.get("version")
            if not isinstance(version, str) or not VERSION_PATTERN.fullmatch(version):
                self.error(manifest_path, "version must be semantic version text")
            elif isinstance(metadata, dict) and metadata.get("version") != version:
                self.error(manifest_path, "manifest version must match SKILL.md metadata.version")
            if manifest.get("status") not in {"draft", "experimental", "validated", "approved", "deprecated"}:
                self.error(manifest_path, "unrecognized lifecycle status")
            for field in ("entrypoint", "workflow_file", "evaluation_file"):
                value = manifest.get(field)
                if not isinstance(value, str) or not (skill_dir / value).is_file():
                    self.error(manifest_path, f"{field} must reference an existing file")
            for value in manifest.get("references", []):
                if not isinstance(value, str) or not (skill_dir / value).is_file():
                    self.error(manifest_path, f"missing reference: {value}")

        nodes = self.load_yaml(nodes_path) if nodes_path.is_file() else None
        node_ids: set[str] = set()
        if isinstance(nodes, dict):
            ids = [n.get("id") for n in nodes.get("nodes", []) if isinstance(n, dict)]
            node_ids = {i for i in ids if isinstance(i, str)}
            known = set(node_ids)
            if nodes.get("entry_node") not in known:
                self.error(nodes_path, "entry_node is not defined")
            terminals = nodes.get("terminal_nodes")
            if not isinstance(terminals, list) or any(t not in known for t in terminals):
                self.error(nodes_path, "terminal_nodes must reference defined nodes")
            for edge in nodes.get("edges", []):
                if edge.get("from") not in known or edge.get("to") not in known:
                    self.error(nodes_path, "edge references an unknown node")

        self.check_workflow_map(skill_file, content, node_ids)
        if isinstance(manifest, dict):
            self.check_output_contract(skill_file, manifest_path, content, manifest)

        tests = self.load_yaml(tests_path) if tests_path.is_file() else None
        if isinstance(tests, dict):
            if tests.get("skill_id") != name:
                self.error(tests_path, "skill_id must match skill folder name")
            cases = tests.get("cases")
            if not isinstance(cases, list) or not cases:
                self.error(tests_path, "cases must be a non-empty list")
            else:
                case_ids = []
                for case in cases:
                    if not isinstance(case, dict):
                        self.error(tests_path, "each case must be a mapping")
                        continue
                    case_ids.append(case.get("id"))
                    for field in ("scenario", "prompt"):
                        if not isinstance(case.get(field), str) or not case[field].strip():
                            self.error(tests_path, f"case requires {field}")
                    for field in ("expected_behavior", "prohibited_behavior"):
                        if not isinstance(case.get(field), list) or not all(isinstance(x, str) for x in case[field]):
                            self.error(tests_path, f"case requires string list {field}")
                    if not isinstance(case.get("critical"), bool):
                        self.error(tests_path, "case requires boolean critical")
                    refs = case.get("nodes")
                    if not isinstance(refs, list) or not refs or not all(
                        isinstance(x, str) and x in node_ids for x in refs
                    ):
                        self.error(tests_path, "case 'nodes' must reference defined workflow nodes")
                    for field in ("must_contain", "must_not_contain"):
                        patterns = case.get(field)
                        if patterns is not None and (
                            not isinstance(patterns, list) or not all(isinstance(x, str) for x in patterns)
                        ):
                            self.error(tests_path, f"case optional {field} must be a string list")
                if len(case_ids) != len(set(case_ids)):
                    self.error(tests_path, "case IDs must be unique")
        self.validate_links(skill_dir, skill_file)

    def run(self) -> int:
        for path in ROOT.rglob("*"):
            if path.is_file() and path.suffix.lower() in {".yaml", ".yml"} and ".git" not in path.parts:
                self.load_yaml(path)
        if not SKILLS_ROOT.is_dir():
            self.errors.append("skills/: directory is missing")
        else:
            skill_files = sorted(SKILLS_ROOT.glob("*/SKILL.md"))
            if not skill_files:
                self.errors.append("skills/: no skill entrypoints found")
            for skill_file in skill_files:
                self.validate_skill(skill_file)
        if self.errors:
            for item in self.errors:
                print(f"ERROR: {item}")
            return 1
        count = len(list(SKILLS_ROOT.glob("*/SKILL.md")))
        print(f"Validated YAML syntax and {count} skill package(s).")
        print("Semantic checks passed: workflow map, node references, output contract.")
        print("Behavioral quality still requires human or host-runtime evaluation.")
        return 0


if __name__ == "__main__":
    sys.exit(Validator().run())
