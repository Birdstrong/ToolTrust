"""Launcher for Gemma after 12 slots exceeded device memory, before any responses."""
import runpy,sys,subprocess
old=subprocess.Popen
def start(opts,*a,**kw):
    opts[opts.index('--parallel')+1]='6'
    opts[opts.index('-c')+1]='3072'
    return old(opts,*a,**kw)
subprocess.Popen=start
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
