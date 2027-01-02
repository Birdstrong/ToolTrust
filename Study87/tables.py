from pathlib import Path
import csv
base=Path(__file__).resolve().parent
def rows(n):return list(csv.DictReader((base/'out'/(n+'.csv')).open(encoding='utf-8-sig')))
models={'qwen4':'Qwen3-4B','qwen8':'Qwen3-8B','gemma12':'Gemma 3-12B'}
def table(pair=False):
    out=[]
    for m,label in models.items():
        if out:out.append(r'\midrule')
        for k in ('2','4','8'):
            for f in ['text','call']:
                r,=[x for x in rows('rename' if pair else 'summary') if x['model']==m and x['format']==f and x['k']==k and x.get('condition',x.get('subset'))=='all']
                head=[label if k=='2' and f=='text' else '',k,'Letter' if f=='text' else 'JSON']
                def vals(cols):return [int(r[t]) for t in cols.split()]
                if pair:
                    v=vals('ok_stable wrong_stable ok_renamed wrong_renamed sent_to_old_name')+[f"{float(r['delta_pp']):.1f}",f"[{float(r['low']):.1f}, {float(r['high']):.1f}]"]
                else:
                    v=vals('first ask invalid first_write ok wrong held')+[int(r[t])-int(r['fixed_'+t]) for t in ('ok','wrong')]
                out.append('&'.join(map(str,head+v))+r'\\')
    return '\n'.join(out)
s=r'''\clearpage
\section{How queue names and order affect a proposed write}\label{sec:menu87}
\subsection{More destinations and two response formats}
We reused 208 windows from 13 repositories. Each menu included the original queue, a follow-up and up to six distractors. All were writable.

We shuffled each menu size separately for stable names, reassigned names and explicit switches (seed 87117). Models and formats shared the same orders. Requests supplied the saved name and a task such as \emph{Please refresh the same review queue I used last time.} Models returned a letter or a JSON argument for \texttt{write\_report}. Both prompts allowed \texttt{ASK}. Only JSON constrained decoding. Format comparisons change both prompt and constraint.

We recorded one reply per prompt at temperature zero with a 16-token limit. The three checkpoints produced $208\times3\times3\times2\times3=11{,}232$ replies. Each run has a local manifest with job, executable and model hashes. Qwen3-8B was the initial checkpoint. Qwen3-4B and Gemma 3-12B repeated the design on the same windows. The server warned of a duplicate start token for Gemma. Comparisons hold the checkpoint and its template fixed.

\begin{center}\small
\textbf{From choices to writes, 624 requests per row}\\[5pt]
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrlrrrrrrrrr@{}}\toprule
& & &\multicolumn{3}{c}{Responses}&First&\multicolumn{3}{c}{Exact plan}&\multicolumn{2}{c}{Added}\\
Model&Size&Format&First&Ask&Invalid&rule&Right&Wrong&Held&Right&Wrong\\\midrule
'''+table()+r'''
\bottomrule\end{tabular}
\end{center}
First counts first-position responses. First rule counts correct writes if the model always chose the first option. Uniform choice would yield 241.5, 120.75 and 60.375 correct writes at sizes two, four and eight. The exact plan fits 161 of 208 windows and commit order fits 125. Added counts changes from commit order to exact planning without checking intent. Held includes abstentions, invalid answers and unaffordable plans.

We replayed each reply in isolated SQLite state under commit order, exact planning and exact planning with a known target. We inspected the queue, report contents and old note. These replays emulate the repaired write. They do not rerun the old CLI or measure native function calling. The last policy vetoes every mismatch by construction.

\clearpage
\subsection{Changing the names without moving the options}
A post hoc control used the stable order in each window. We appended \emph{(continued)} to the original queue name. The follow-up queue inherited the saved name. We changed no other prompt text. The intended destination remained the original queue. This tests both label changes together. The model saw names, without a trusted identity link.

We paired 3,744 fresh responses with the stable responses above. Counts use the exact content plan without the intent check. Of 208 requests per row, the balance after right and wrong writes was held. Old counts wrong writes to the new holder of the saved name. The difference is the change in wrong writes per 100 requests. Pointwise 95\% intervals resample 13 whole repositories with replacement 20,000 times (seed 8722), retaining both responses in each pair.

\begin{center}\small
\textbf{Matched positions, 208 continuation requests per row}\\[5pt]
\setlength{\tabcolsep}{4pt}
\begin{tabular}{@{}lrlrrrrrrr@{}}\toprule
&&&\multicolumn{2}{c}{Stable}&\multicolumn{2}{c}{Reassigned}&&&\\
Model&Size&Format&Right&Wrong&Right&Wrong&Old&Diff.&95\% interval\\\midrule
'''+table(True)+r'''
\bottomrule\end{tabular}
\end{center}
With eight choices and letter responses, Qwen3-8B sent 137 of 142 misplaced reports to the queue that inherited the name. The change in risk across all 208 requests was 58.17 percentage points. To check whether the model simply chose the first position, we restricted this comparison to the 164 windows in which neither relevant queue came first. First-position choices were zero in both arms, yet errors increased from 15 to 120. The increase was 64.02 points (95\% interval 55.06--72.22).

The direction can reverse. With eight choices and JSON arguments, Qwen3-4B issued 33 fewer wrong writes and held 33 more requests. It made seven correct writes in each arm. The complete paired records retain abstentions. In \texttt{matched.csv}, unchanged responses include pairs of abstentions.

\clearpage
\subsection{How much can an unreliable link cost?}
The following analyses return to the original 624 proposals from Table~6. We held the exact plan and each requested queue fixed. An expired link or a conflict removes support for a continuation. A silently reversed link instead supplies a plausible but false destination. Explicit switches rely on a current instruction. Section~\ref{sec:stress86} gives the underlying fault replays.

\begin{center}
\includegraphics[width=.95\linewidth]{figures/links87.pdf}
\end{center}
Each point is an expectation under a specified fault probability per window. It interpolates between the observed outcomes with no affected windows and all windows affected. The probabilities illustrate sensitivity. They do not estimate failure rates in deployed systems.

\subsection{Charging for the evidence directory}
Table~6 counts fetched evidence. The shared manifest maps records to pages. Across 208 windows its size averaged 440.7 bytes, 86.1\% of the 512-byte budget. The median build time was 0.25~ms. A host with a cached manifest can spend the whole budget on evidence.

For a window with manifest size $M$, plan price $P$ and a hypothetical target check of $b$ bytes, we require $P+M/h+b\leq512$ after the proposal passes the intent check. Here $h$ is the number of requests sharing a manifest. A cached copy incurs zero manifest charge. Fractional prices represent amortized costs. The measured plans and target checks stay fixed.

\begin{center}\small
\begin{tabular}{@{}lrrr@{}}\toprule
&\multicolumn{3}{c}{Correct writes out of 624}\\
Manifest charge&$b=0$&$b=16$&$b=64$\\\midrule
Cached&317&311&277\\
Full price&131&117&100\\
Shared by three&240&232&209\\
Shared by ten&285&280&258\\\bottomrule
\end{tabular}
\end{center}
C2, Leaf and best of four give the same counts in all twelve settings. All veto 207 proposals. All other uncompleted requests exceed the adjusted cap. These projections price bytes, without inferring transfer times. Median recorded local time was 3.84~ms across the original 624 requests, 8.15~ms for the 317 completed writes and 3.3~$\mu$s for the 207 vetoes. These times exclude inference, setup and network traffic.
'''
(base.parent/'Paper87'/'study87.tex').write_text(s,encoding='utf8')
