from design69 import *
def probe(path,version):
    sys.path.insert(0,str(path))
    import rapidfuzz
    from rapidfuzz import process,fuzz
    assert rapidfuzz.__version__==version
    results=[]
    for i in range(N):
        def match(s):
            labels=names(i,s)
            return [j for _,score,j in process.extract(names(i,'old')[0],labels,scorer=fuzz.ratio,limit=None,score_cutoff=100)]
        results.append({s:match(s) for s in ['old']+states})
    return results
if __name__=='__main__':
    if len(sys.argv)>2:print(json.dumps(probe(*sys.argv[1:])))
    else:
        import subprocess
        d=Path(sys.argv[1])
        save(d/'resolver.json',{ver:json.loads(subprocess.check_output([sys.executable,'-B',__file__,str(d.parent/'Run68'/f),ver])) for f,ver in [('rf2','2.13.7'),('rf3','3.0.0')]})

