import csv,collections
a=list(csv.DictReader(open('rows.csv')))
f=open('gains.csv','w',newline='')
w=csv.writer(f)
w.writerow('arm cap model workflow domain target action truth'.split())
for i in range(0,len(a),4):
 u,r,e,b=a[i:i+4]
 if e['allow']!=r['allow']:w.writerow([e[k] for k in 'arm cap model workflow domain target action gold'.split()])
f.close()
g=list(csv.DictReader(open('gains.csv')))
print(collections.Counter((r['arm'],r['cap'],r['domain']) for r in g))
print(collections.Counter(x['allowed_wrong'] for x in csv.DictReader(open('summary.csv'))))
