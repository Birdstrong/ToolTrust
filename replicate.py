"""ToolTrust 91 public replay. Run from a clean checkout. No account required."""
from pathlib import Path
import hashlib, os, shutil, subprocess, sys, tempfile, argparse
root=Path(__file__).resolve().parent
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group",nargs="?",choices=["main","all","legacy","extensions","check"],default="main")
    args=parser.parse_args()
    if not __debug__ or os.getenv("PYTHONOPTIMIZE"):
        raise SystemExit("Enable assertions. Remove -O and PYTHONOPTIMIZE.")
    lines=(root/"SHA256SUMS").read_text(encoding="utf-8-sig").splitlines()
    for line in lines:
        expected, name=line.split("  ",1)
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=expected:
            raise ValueError(name)
    print("Verified",len(lines),"files",flush=True)
    if args.group=="check":return
    with tempfile.TemporaryDirectory(prefix="tt91-") as folder:
        work=Path(folder)
        for line in lines:
            name=line.split("  ",1)[1]
            (work/name).parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(root/name,work/name)
        shutil.copyfile(root/"SHA256SUMS",work/"SHA256SUMS")
        def run(command,subdir="."):
            print("\n>>>",subdir,command,flush=True)
            subprocess.run([sys.executable,"-B",*command.split()],cwd=work/subdir,check=True,
                           env={**os.environ,"PYTHONUTF8":"1","MPLBACKEND":"Agg","MPLCONFIGDIR":str(work/"cache")})
        if args.group in ("main","all"):
            run("Study91/replay91.py --previous")
            run("verify84.py","extensions/Review-Code84")
            run("verify85.py","extensions/Figures85")
        if args.group in ("extensions","all"):
            run("Study74/recheck.py")
            run("Study75/verify75.py")
            run("Study76/audit.py . Study76/results","extensions/Study76")
            run("Study77/audit.py history.json results","extensions/Study77")
            run("Study78/audit.py data","extensions/Study78")
            run("Study79/audit.py input results","extensions/Study79-80")
            run("Study80/audit.py robust","extensions/Study79-80")
            run("Study81/audit.py trial81 .","extensions/Study81")
            run("verify.py","extensions/Study82-83")
        if args.group in ("legacy","all"):
            run("reproduce.py --rerun-joint")
        print("PASS",args.group,flush=True)
if __name__=="__main__":main()
