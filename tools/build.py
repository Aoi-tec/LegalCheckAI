"""Build the single project attachment with Python 3.9+."""
from pathlib import Path
import re, sys
root = Path(__file__).resolve().parents[1]
def read(name):
    return (root/name).read_text(encoding="utf-8")
entry = read("README.md").split("<!-- ENTRY -->")
if len(entry) != 2:
    raise SystemExit("Invalid entry marker")
parts = [entry[1].strip()]
for n, folder in [(3,"03-light"),(5,"05-standard"),(7,"07-external")]:
    name = folder+"/team.md"
    team = read(name).strip()
    roles = re.findall(r"^(\d+)\. ", team, re.M)
    if name not in parts[0] or not team.startswith(f"# Team {n} |") or roles != list(map(str,range(1,n+1))):
        raise SystemExit("Invalid team: "+name)
    parts.append(team)
parts.append("<!-- License\n"+read("LICENSE")+"-->")
data = ("\n\n".join(parts)+"\n").encode()
out = root/"dist/review-ja.md"
if "--check" in sys.argv:
    if out.read_bytes() != data:
        raise SystemExit("Rebuild dist/review-ja.md")
else:
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(data)
print("OK 3/5/7",len(data))

# Keep README first in archive order and the only Markdown file at the root.
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo
version = re.search(r"review v([0-9.]+) ", parts[0]).group(1)
if read("VERSION").strip()!=version or "v"+version not in entry[0]:
    raise SystemExit("Version mismatch")
archive = out.parent / "LegalCheckAI.zip"
members = ["README.md","03-light/team.md","05-standard/team.md","07-external/team.md","LICENSE"]
if "--check" not in sys.argv:
    with ZipFile(archive, "w", ZIP_DEFLATED) as z:
        for member in members:
            z.writestr(ZipInfo(member), (root/member).read_bytes(), compress_type=ZIP_DEFLATED)
with ZipFile(archive) as z:
    if z.namelist()!=members or z.testzip() is not None:
        raise SystemExit("Invalid distribution archive")
    for member in members:
        if z.read(member)!=(root/member).read_bytes():
            raise SystemExit("Stale package: "+member)
print("Verified",archive.name)
