# glamor fault: compare each commit of the reconstructed tree (src-mesa25-auz) with auzieman's per-file
# source hashes. For every json and every file it records, print the first and last chain commits whose
# file hash matches, or MISS. Usage: python3 -I check-auz-src.py <json dir> <tree>
import hashlib, json, subprocess, sys
from pathlib import Path
jd, tree = Path(sys.argv[1]), sys.argv[2]
revs = subprocess.run(["git","-C",tree,"rev-list","--reverse","HEAD"],capture_output=True,text=True).stdout.split()
names = [subprocess.run(["git","-C",tree,"log","-1","--format=%s",r],capture_output=True,text=True).stdout.strip()[:24] for r in revs]
def walk(o):
    for k,v in o.items():
        if isinstance(v,dict): yield from walk(v)
        elif isinstance(v,str) and len(v)==64 and "/" in k: yield k,v
for j in sorted(jd.iterdir()):
    print("==", j.name)
    for f,h in walk(json.loads(j.read_text())):
        f2 = f.split("mesa-25.0.7/")[-1].lstrip("/")
        hit = []
        for r,n in zip(revs,names):
            b = subprocess.run(["git","-C",tree,"show",f"{r}:{f2}"],capture_output=True).stdout
            if hashlib.sha256(b).hexdigest()==h: hit.append(n)
        print("  %-60s %s" % (f2[-60:], (hit[0]+" .. "+hit[-1]) if hit else "MISS"))
