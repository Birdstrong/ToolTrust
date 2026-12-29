from store67 import worker,save,P,sys
d=P(sys.argv[1])
# A canary input contains only one band. A second group of batches serves as a separate functional test.
tests=[[2022],[],[2020,2020],[2022,2024],[2020,2022,2024]]
probe={}
for v in ['2.2.3','3.0.0']:
 rows=worker([(t,m) for t in tests for m in ['D','F','O']],v)
 probe[v]=[dict(zip(['D','F','O'],rows[j:j+3])) for j in range(0,len(rows),3)]
save(d/'probes.json',probe)

