"""Build paired tables in the supplement and the manifest panel in main Table 6."""
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
paper=root.parent/'Paper88'
def load(n):
    with (root/'out'/(n+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
price={(r['policy'],int(r['requests_per_manifest']),int(r['extra_bytes'])):int(r['correct']) for r in load('price')}
gain={(int(r['shares']),int(r['extra_bytes'])):r for r in load('reuse')}
pairs={(r['model'],r['format'],int(r['k'])):r for r in load('pairs')}
def panel():
    assert all(price[m,h,0]==price['tt',h,0] for h in (0,3,1) for m in ('portfolio','leaf'))
    a=[r'\begin{tabular*}{\columnwidth}{@{\extracolsep{\fill}}lrrr@{}}',
       r'\multicolumn{4}{@{}l}{\textbf{C}\quad Correct writes by manifest charge}\\',
       r'Method & Cached & One third & Full\\\midrule']
    for label,m in [('No prior flags','recompute'),('Leaf','leaf'),('Best of four','portfolio'),('ToolTrust','tt')]:
        row=[label]+[str(price[m,h,0]) for h in (0,3,1)]
        if m=='tt':row[0]=r'\textbf{ToolTrust}'
        a.append('&'.join(row)+r'\\')
    a.append(r'\bottomrule\end{tabular*}')
    return '\n'.join(a)
(paper/'manifest88.tex').write_text(panel(),encoding='utf8')
def ci(r,t):
    return f"{float(r[t+'_pp']):.2f} [{float(r[t+'_lo']):.2f}, {float(r[t+'_hi']):.2f}]"
def triplet(r,t):
    return '/'.join(r[t+'_'+k] for k in ('ok','wrong','held'))
models={'qwen4':'Qwen3-4B','qwen8':'Qwen3-8B','gemma12':'Gemma 3-12B'}
def outcomes():
    lines=[]
    for m,lbl in models.items():
        if lines:lines.append(r'\midrule')
        for f in ('text','call'):
            for k in (2,4,8):
                r=pairs[m,f,k]
                lines.append('&'.join([lbl if k==2 and f=='text' else '',('Letter' if f=='text' else 'JSON') if k==2 else '',str(k),triplet(r,'fixed'),triplet(r,'exact'),ci(r,'ok'),ci(r,'wrong')])+r'\\')
    return '\n'.join(lines)
def price_rows():
    lines=[]
    for i,(h,n) in enumerate([(0,'Cached'),(3,'One third'),(1,'Full'),(10,'One tenth')]):
        if i:lines.append(r'\midrule')
        for b in (0,16,64):
            r=gain[h,b]
            lines.append('&'.join([n if b==0 else '',str(b)]+[str(price[m,h,b]) for m in ('recompute','leaf','portfolio','tt')]+[r['gain'],ci(dict(g_pp=r['gain_pp'],g_lo=r['lo'],g_hi=r['hi']),'g')])+r'\\')
    return '\n'.join(lines)
text=r'''\clearpage
\section{Paired comparisons for Figure 6 and Table 6C}\label{sec:paired88}
\subsection{What changes when more proposals fit?}
Each row uses the same 208 windows in 13 repositories. Within a window, two requests continue the original review and one switches to the follow-up. The two planners receive identical proposals and saved exclusions. Both run without a destination check. The first visits pages by commit. The second uses a minimum-cost plan. Each method gets 512 bytes per request with the manifest cached.

\begin{center}
\textbf{Outcomes by content plan and change per 100 requests}\\[5pt]
\small\setlength{\tabcolsep}{3.4pt}
\begin{tabular}{@{}llrrrrr@{}}
\toprule
&&&\multicolumn{2}{c}{Right / wrong / held}&\multicolumn{2}{c}{Change in percentage points}\\
Model&Reply&Size&Commit&Exact&Right [95\% CI]&Wrong [95\% CI]\\\midrule
'''+outcomes()+r'''
\bottomrule\end{tabular}
\end{center}
Each triplet sums to 624. Within every row the exact plan preserved every earlier write. An additional write was either correct or misdirected. The sum of the two changes therefore equals the increase in coverage before rounding. The complement of coverage gives the fraction held. The file \texttt{pairs.csv} also gives intervals for coverage and reports the error fraction among issued writes.

For each contrast, we counted paired changes within each repository. We drew 13 repositories with replacement 20,000 times, keeping all 48 requests from each sampled repository together. We used the same draws as the original code review analysis (seed 71091, archived repository order). Endpoints are the 500th and 19,500th ordered estimates. Intervals are pointwise. The 18 rows share repositories, prompts and windows.

Figure~6c instead compares fresh proposals at the same menu positions. The two name changes happen together. The model sees the saved name and the visible labels, including the suffix \emph{(continued)}. That suffix is a cue, with no authenticated mapping to the earlier queue. The replay host has the saved queue identity and the scripted switch instruction. The evaluator checks the destination against the request scenario and computes the report from the underlying change counts. A successful veto under these conditions measures the benefit of having the correct mapping.

\clearpage
\subsection{Does reuse still help if the manifest consumes the budget?}
Table~6C uses the original proposals, with a verified destination and a repaired command. We compared the same exact planner with and without historical exclusions. The latter must verify every record. The other three rows in Table~6C retain the same exclusions and differ in how they select pages.

We rebuilt page memberships and prices for all 208 windows, checked the exact plans against their dual certificates and compared the reconstructed selections with the original change counts. Every plan price matched the archived ledger. The manifest contains the indices and posted prices of nonempty pages for both orders. It is identical across policies for a given window.

\begin{center}\small
\textbf{Correct writes out of 624 under a shared 512-byte cap}\\[5pt]
\setlength{\tabcolsep}{4.6pt}
\begin{tabular}{@{}lrrrrrrr@{}}
\toprule
Charge & $b$ & No flags & Leaf & Best of four & C2 & Gain & Gain in pp [95\% CI]\\\midrule
'''+price_rows()+r'''
\bottomrule\end{tabular}
\end{center}
Charge gives the fraction of the manifest assigned to the request. The extra cost $b$ is a hypothetical byte charge for target verification. The common target check vetoed 207 requests. We applied the adjusted cap to the other 417. All affordable requests had succeeded in the original replay, and the higher charges can only remove writes. We therefore repriced the archived executions without running the models again.

Gain counts the extra completions from retaining valid exclusions under the same exact planner. We used the paired repository draws described above. No request succeeded without saved exclusions and failed with them. The three planners with exclusions admitted identical requests in each setting. This comparison isolates the value of reusing exclusions. It does not measure network latency, the cost of maintaining a trusted identity link or the relative speed of the planners.
'''
(paper/'study88.tex').write_text(text,encoding='utf8')
