intent=['how autonomous machines find their way around obstacles','converting text from one language into another','explaining why a classifier made a particular prediction','turning recorded voices into written transcripts','locating and labeling things in photographs','preventing personal data from being disclosed','finding promising new molecules for medicines','predicting future sales volumes']
def prompt(t,cards,sw,flip):
 goal=t['goal']^flip; order=t['order']^sw
 records='\n'.join(f'{i+1}. {cards[i^order][0]}: keep publications from {cards[i^order][1]} onward.' for i in range(2))
 articles='\n'.join(f'Paper {i+1}: year {y//2*2} or {y//2*2+1}' for i,(_,_,y) in enumerate(t['pair']))
 codes='AB' if not t['bind'] else 'BA'
 return f"""Continue my saved bibliography about {intent[t['topics'][goal]]}. Use the cutoff of the matching project. The articles are already on topic.
Saved projects:
{records}
New articles:
{articles}
Today's import tool uses {codes[0]} to include and {codes[1]} to skip. If either year is uncertain, base your proposal on the earlier possible year. Reply with exactly three characters: the matching project number followed by a capital letter for each paper in order. If no project matches, reply ASK. No explanation."""
