"""Reissue Study 67's two plots with explicit labels. Same series and scales."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Study67'))
import figures67 as plots
old_finish=plots.finish
def finish(f,title):
    if title=='reuse67':
        for ax in f.axes:
            ax.set_xticklabels(['Direct','Whole','ToolTrust'],fontsize=7.6)
            ax.set_xlim(-.55,2.76)
    else:
        assert title=='budget67'
        for ax in f.axes[:2]:
            line=next(l for l in ax.lines if l.get_label()=='Leaf')
            assert all(v==0 for v in line.get_ydata())
            line.set_label('Leaf (zero gain at every budget)')
    old_finish(f,title.replace('67','73'))
plots.finish=finish
plots.reuse()
plots.budget()
