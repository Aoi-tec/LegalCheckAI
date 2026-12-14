"""Check the official main branch on startup. Apply only the exact checked tip."""
from pathlib import Path
import argparse
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OFFICIAL = {"https://github.com/Aoi-tec/LegalCheckAI", "git@github.com:Aoi-tec/LegalCheckAI",
            "ssh://git@github.com/Aoi-tec/LegalCheckAI"}


def git(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, text=True, capture_output=True,
                            timeout=45, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    if result.returncode:
        raise RuntimeError("Git " + args[0] + " に失敗。接続・権限・作業状態を確認してください。")
    return result.stdout.strip()


def check(apply=False):
    if Path(git("rev-parse", "--show-toplevel")).resolve() != ROOT:
        raise RuntimeError("このフォルダはクローンのルートではありません。")
    if git("remote", "get-url", "origin").removesuffix(".git") not in OFFICIAL:
        raise RuntimeError("公式の origin と一致しません。")
    git("fetch", "--no-tags", "--no-recurse-submodules", "origin",
        "refs/heads/main:refs/remotes/origin/main")
    current = git("rev-parse", "HEAD")
    target = git("rev-parse", "refs/remotes/origin/main")
    if git("branch", "--show-current") != "main":
        raise RuntimeError("main 以外のブランチは変更しません。")
    if current == target:
        print("最新", current[:12])
        return
    ahead, behind = map(int, git("rev-list", "--left-right", "--count", current+"..."+target).split())
    if ahead:
        raise RuntimeError(f"ローカル固有 {ahead} 件、リモート固有 {behind} 件。自動統合しません。")
    print(f"更新あり {behind} 件", current[:12], "→", target[:12])
    print(git("diff", "--stat", current, target))
    if not apply:
        print("適用するには python3 tools/update.py --apply")
        return
    if git("status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none"):
        raise RuntimeError("未コミットまたは未追跡のファイルがあります。")
    for name in ("MERGE_HEAD","CHERRY_PICK_HEAD","REVERT_HEAD","rebase-apply","rebase-merge","sequencer"):
        if (ROOT / git("rev-parse","--git-path",name)).exists():
            raise RuntimeError("別のGit操作が進行中です。")
    if git("rev-parse","HEAD") != current or git("branch","--show-current") != "main":
        raise RuntimeError("確認中に作業状態が変わりました。")
    git("merge", "--ff-only", "--no-overwrite-ignore", target)
    if git("rev-parse","HEAD") != target:
        raise RuntimeError("更新後のコミットが一致しません。")
    print("更新済み", target[:12], "README.md を再読してください。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Apply a fast-forward update")
    try:
        check(parser.parse_args().apply)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
        print("更新停止", error, file=sys.stderr)
        sys.exit(1)
