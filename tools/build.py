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
data = ("\n\n".join(parts)+"\n").encode()
out = root/"dist/review-ja.md"
if "--check" in sys.argv:
    if out.read_bytes() != data:
        raise SystemExit("Rebuild dist/review-ja.md")
else:
    out.parent.mkdir(exist_ok=True)
    out.write_bytes(data)
print("OK 3/5/7",len(data))
