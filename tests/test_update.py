"""Offline update tests using a temporary origin and a local Git URL mapping."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

with tempfile.TemporaryDirectory() as directory:
    base = Path(directory).resolve()
    src, dst = base/"origin", base/"checkout"
    src.mkdir()
    env = dict(os.environ, GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_AUTHOR_NAME="Test", GIT_COMMITTER_NAME="Test",
               GIT_AUTHOR_EMAIL="test@example.invalid", GIT_COMMITTER_EMAIL="test@example.invalid")

    def git(path, *args):
        return subprocess.check_output(["git", *args], cwd=path, env=env, text=True).strip()

    def update(*args, failure=False):
        r = subprocess.run([sys.executable,"tools/update.py",*args],cwd=dst,
                           env=env,text=True,capture_output=True)
        assert r.returncode == int(failure), (r.stderr,r.stdout)
        print(r.stderr.strip() or r.stdout.splitlines()[-1])

    def change(repo, value):
        (repo/"VERSION").write_text(value)
        git(repo,"add",".")
        git(repo,"commit","-qm",value)

    git(src,"init","-q","-b","main")
    (src/"tools").mkdir()
    shutil.copyfile(Path(__file__).resolve().parents[1]/"tools/update.py",src/"tools/update.py")
    change(src,"v1")
    # Allow only the local fixture in the isolated test copy.
    target=src/"tools/update.py"
    target.write_text(target.read_text().replace('OFFICIAL = {','OFFICIAL = {'+repr(str(src))+', '))
    change(src,"v2")
    git(base,"clone","-q",str(src),str(dst))
    update("--apply")
    change(src,"v3")
    update()
    assert (dst/"VERSION").read_text()=="v2"
    dirty=dst/"note"
    dirty.write_text("local")
    update("--apply",failure=True)
    assert dirty.read_text()=="local"
    dirty.unlink()
    git(dst,"switch","-qc","feature")
    update("--apply",failure=True)
    git(dst,"switch","-q","main")
    update("--apply")
    assert git(dst,"rev-parse","HEAD")==git(src,"rev-parse","HEAD")
    change(dst,"local")
    change(src,"remote")
    update("--apply",failure=True)
    assert (dst/"VERSION").read_text()=="local"
    git(dst,"remote","set-url","origin","unknown")
    update("--apply",failure=True)
