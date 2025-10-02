#!/usr/bin/env python3
"""
Improved git_commit.py
- Uses timezone-aware UTC datetimes
- Better repo detection and diagnostics
- Optional auto-init (disabled by default)
"""

from datetime import datetime, timezone
import os
import sys

try:
    from git import Repo, GitCommandError, InvalidGitRepositoryError, NoSuchPathError
except ModuleNotFoundError:
    print("ERROR: GitPython is not installed in this Python environment.")
    print("Install it with: python -m pip install GitPython")
    sys.exit(1)

# --- User-configurable ---
REPO_PATH = os.getcwd()  # default: current working directory
AUTO_INIT_REPO = False   # set True to auto-run `git init` when no repo is found
COMMIT_ALL = True        # whether to stage all changes before commit
# -------------------------

def iso_utc_now():
    return datetime.now(timezone.utc).isoformat()

def find_repo(path):
    """Try to open a Repo at path, or search parent directories."""
    try:
        repo = Repo(path, search_parent_directories=True)
        # Ensure the repo root is actually under the requested path or its parents
        repo_root = repo.working_tree_dir
        return repo, repo_root
    except InvalidGitRepositoryError:
        return None, None
    except NoSuchPathError:
        return None, None

def main():
    print(f"Running in Python: {sys.executable}")
    print(f"Target path: {REPO_PATH}")

    repo, repo_root = find_repo(REPO_PATH)
    if repo is None:
        print("No git repository found at or above that path.")
        if AUTO_INIT_REPO:
            print("AUTO_INIT_REPO is enabled: initializing a new repository...")
            try:
                repo = Repo.init(REPO_PATH)
                repo_root = repo.working_tree_dir
                print(f"Initialized empty Git repo at: {repo_root}")
            except Exception as e:
                print("Failed to initialize repository:", e)
                sys.exit(1)
        else:
            print("To fix: cd into your repo (where .git exists) or enable AUTO_INIT_REPO.")
            print("Example:")
            print(f"  cd /Users/tejkdno1/Documents/GitHub/Firewall-Log-Analyzer")
            print("  python3 git_commit.py")
            sys.exit(2)

    print(f"Using repository at: {repo_root}")

    try:
        if COMMIT_ALL:
            # Stage all changes
            repo.git.add(all=True)
            print("Staged all changes (git add -A).")

        commit_message = f"New commit: {iso_utc_now()}"
        # Create commit if there is anything to commit
        if repo.index.diff("HEAD") or repo.untracked_files:
            new_commit = repo.index.commit(commit_message)
            print("Committed:", new_commit.hexsha)
            # Try pushing if remote exists & is configured
            try:
                remote = repo.remote()
                print("Pushing to remote:", ", ".join([r.name for r in repo.remotes]))
                push_info = remote.push()
                for info in push_info:
                    print(info.summary)
                print("Push completed.")
            except Exception as e:
                print("Warning: push failed or no remote configured:", e)
        else:
            print("Nothing to commit (working tree clean).")
    except GitCommandError as e:
        print("Git command error:", e)
        sys.exit(3)
    except Exception as e:
        print("Unexpected error:", e)
        sys.exit(4)

if __name__ == "__main__":
    main()
