"""List versioned project files without dependency and runtime folders."""
from pathlib import Path
import subprocess, sys
sys.stdout.reconfigure(encoding="utf-8")
ROOT=Path(__file__).resolve().parents[1]
raw=subprocess.check_output(["git","ls-files","--cached","--others","--exclude-standard","-z"],cwd=ROOT)
paths=set(raw.decode("utf-8").split("\0"))-{""}
paths.add("PROJECT_TREE.txt")
tree={}
for path in sorted(paths):
    node=tree
    for part in path.split("/"):
        node=node.setdefault(part,{})
lines=["PlayLab-AI-Game-Content-Engine/"]
def walk(node,prefix=""):
    entries=sorted(node.items(),key=lambda x:(not bool(x[1]),x[0].lower()))
    for i,(name,children) in enumerate(entries):
        last=i==len(entries)-1
        lines.append(prefix+("└── " if last else "├── ")+name+("/" if children else ""))
        if children: walk(children,prefix+("    " if last else "│   "))
walk(tree)
(ROOT/"PROJECT_TREE.txt").write_text("\n".join(lines)+"\n",encoding="utf-8")
print("\n".join(lines))
