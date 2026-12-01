"""Authorised Home Repo manifest and repository-qualified path checks."""
from __future__ import annotations
from pathlib import Path
import subprocess
from core import Error, read, require

def load_manifest(home: Path, path: Path) -> dict[str, dict[str, object]]:
    data = read(path)
    require(isinstance(data, dict) and isinstance(data.get("repositories"), list), "Repository manifest must contain a repositories list")
    result = {}
    for item in data["repositories"]:
        require(isinstance(item, dict), "Repository manifest entries must be objects")
        identifier, root_value = item.get("id"), item.get("root")
        require(isinstance(identifier, str) and identifier and identifier not in result, "Repository IDs must be unique non-empty strings")
        require(isinstance(root_value, str) and root_value, f"{identifier}: root is required")
        root = (home / root_value).resolve() if not Path(root_value).is_absolute() else Path(root_value).resolve()
        require((root / ".git").exists(), f"{identifier}: root is not a Git repository")
        result[identifier] = {**item, "root": root}
    require(result, "Repository manifest must list at least one repository")
    return result

def qualify(repositories: dict[str, dict[str, object]], identifier: str, relative: str) -> str:
    require(identifier in repositories, f"Unknown repository: {identifier}")
    path = Path(relative)
    require(not path.is_absolute() and ".." not in path.parts and relative not in ("", "."), "Repository-relative path must be narrow and portable")
    return f"{identifier}::{path.as_posix()}"

def split_qualified(value: str) -> tuple[str, str]:
    require(isinstance(value, str) and value.count("::") == 1, "Path must be repository-qualified as id::path")
    identifier, relative = value.split("::")
    require(identifier and relative and ".." not in Path(relative).parts, "Invalid repository-qualified path")
    return identifier, Path(relative).as_posix()

def git_paths(root: Path) -> set[str]:
    # Directory-level untracked entries lose the declared artefact path. Ask
    # Git to enumerate every untracked file so qualified completion checks can
    # compare exact repository-relative paths.
    result = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--untracked-files=all", "-z"], capture_output=True, text=False, check=True)
    paths = set()
    for record in result.stdout.decode("utf-8", "surrogateescape").split("\0"):
        if not record:
            continue
        value = record[3:]
        if " -> " in value:
            value = value.split(" -> ", 1)[1]
        paths.add(Path(value).as_posix())
    return paths

def execute(repositories: dict[str, dict[str, object]], identifier: str, command: list[str], write_scopes: list[str]) -> dict[str, object]:
    require(identifier in repositories, f"Unknown repository: {identifier}")
    entry = repositories[identifier]
    root = entry["root"]
    qualified_scopes = [split_qualified(value) for value in write_scopes]
    require(all(repo == identifier for repo, _ in qualified_scopes), "Write scopes must target the selected repository")
    scopes = {relative for _, relative in qualified_scopes}
    require(not scopes or entry.get("write") is True, "Manifest entry does not authorise writes")
    before = git_paths(root)
    try:
        process = subprocess.run(command, cwd=root, capture_output=True, text=True, check=False)
    except FileNotFoundError as exc:
        raise Error(f"Command executable is unavailable: {command[0]}") from exc
    after = git_paths(root)
    changed = sorted(after - before | before - after)
    unexpected = [path for path in changed if not any(path == scope or path.startswith(scope + "/") for scope in scopes)]
    require(not unexpected, f"Command changed files outside declared scopes: {unexpected}")
    return {"repository": identifier, "returncode": process.returncode, "stdout": process.stdout, "stderr": process.stderr, "changed_files": [qualify(repositories, identifier, path) for path in changed]}
