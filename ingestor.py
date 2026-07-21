import os
import stat
import shutil
import git
from pathlib import Path

SUPPORTED_EXTENSIONS = {'.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rs', '.md'}

def force_remove(action, name, exc):
    """Fix for Windows permission error on .git folders"""
    os.chmod(name, stat.S_IWRITE)
    os.remove(name)

def clone_repo(repo_url: str, target_dir: str = "temp_repo") -> str:
    if os.path.exists(target_dir):
        shutil.rmtree(target_dir, onerror=force_remove)  # ← handles Windows lock
    git.Repo.clone_from(repo_url, target_dir, depth=1)
    return target_dir

def load_files(repo_path: str) -> list:
    files = []
    for path in Path(repo_path).rglob("*"):
        if path.suffix in SUPPORTED_EXTENSIONS and path.is_file():
            try:
                content = path.read_text(encoding="utf-8", errors="ignore")
                files.append({
                    "path": str(path.relative_to(repo_path)),
                    "content": content,
                    "extension": path.suffix
                })
            except Exception:
                pass
    return files