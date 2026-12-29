"""Vector reconstruction of the supplied Fig. 2 design. Run with Python and matplotlib."""
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Circle,FancyBboxPatch,Ellipse,Rectangle
import math,csv,json
from pathlib import Path
root=Path(__file__).resolve().parent
p=root/'output';p.mkdir(exist_ok=True)
x=next(x for x in json.loads((root/'placement.json').read_bytes()) if x['tool']=='brotli' and x['id']==14)
assert x['mat']==[[6004,4868,4780],[2042,1696,1662]] and x['obs']==[6004,1696] and x['sizes']==[20665,5681]
mpl.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"],'pdf.fonttype':42,'svg.fonttype':'none'})
f=plt.figure(figsize=(8.96,6.88));a=f.add_axes([0,0,1,1]);a.axis('off');a.set(xlim=(0,896),ylim=(688,0))
k='#303033';g='#686c70';t='#608895';d='#436875';w='white';pink='#f8dede';red='#e6a2a6'
def text(x,y,s,n=16,b=True,c=k,l='center'):
 a.text(x,y,s,fontsize=n*.72,color=c,ha=l,va='center',weight='bold' if b else 'normal',linespacing=1.1)
def box(x,y,W,H,c,r=6,e='none'):
 a.add_patch(FancyBboxPatch((x,y),W,H,boxstyle='round,pad=0,rounding_size='+str(r),fc=c,ec=e,lw=1.6))
def ell(x,y,W,H,c,e='none'):a.add_patch(Ellipse((x,y),W,H,fc=c,ec=e,lw=1.45))
def poly(pts,c,e='none'):a.add_patch(Polygon(pts,fc=c,ec=e,lw=1.7,joinstyle='round'))
def ln(x,y,X,Y,c=g,W=2):a.plot([x,X],[y,Y],color=c,lw=W,zorder=1,solid_capstyle='round')
def arrow(x,y,X,Y):
 a.annotate('',(X,Y),(x,y),arrowprops=dict(arrowstyle='-|>',lw=2,color=g,mutation_scale=15,shrinkA=0,shrinkB=0))
def doc(x,y,W,H,c=w,s=''):
 e=g if c==w else c
 poly([(x,y),(x+W*.72,y),(x+W,y+H*.29),(x+W,y+H),(x,y+H)],c,e)
 poly([(x+.72*W,y),(x+.72*W,y+.29*H),(x+W,y+.29*H)],w,e)
 if s:text(x+W*.48,y+H*.59,s,H*.47,True,w if c==t else k)
 else:
  for j,r in enumerate([.56,.71,.63,.49,.34]):ln(x+.15*W,y+(.22+j*.14)*H,x+(.15+r)*W,y+(.22+j*.14)*H,'#95989b',2.7)
for x0,y0,s in [(34,19,'a  Claim scoping'),(34,297,'b  Effect validation'),(442,297,'c  Commit gate')]:text(x0,y0,s,24,l='left')
# Stored record and claimant
ln(111,132,111,112,t,3);ell(111,111,12,12,t)
for i in [66,156]:ell(i,168,15,29,t)
box(69,132,84,67,t,28);box(78,147,66,42,w,18)
for i in [94,128]:ell(i,166,9,13,k)
ln(105,177,111,180,k);ln(111,180,117,177,k)
box(55,202,112,37,t,18);box(99,210,24,21,w,3);box(102,213,18,15,t,2)
for i in [105,112,119]:ln(i,207,i,210,w,1);ln(i,231,i,234,w,1)
text(117,253,'Stored instruction',17)
ell(239,90,192,104,w,g);ell(151,119,12,12,w,g);ell(139,130,6,6,w,g)
for i in [198,251]:doc(i,58,31,37,w,'I')
text(239,113,'Inline if ≤ 1/3',15,False)
arrow(185,185,304,185)
for i,j,u in [(352,183,89),(386,157,88),(427,137,89),(464,164,91),(483,189,78),(404,187,102),(442,189,93)]:ell(i,j,u,u,'#e0e1e2')
doc(377,129,66,76)
poly([(400,210),(465,153),(478,167),(413,224)],'#ccdde1',d)
for j in range(6):ln(413+j*9,199-j*8,419+j*9,206-j*8,d,1.6)
text(414,253,'Keep quota, refresh codes',17)
ln(524,164,555,164);ln(555,96,555,219)
arrow(555,96,613,96);arrow(555,219,613,219)
box(629,55,155,79,t);doc(664,32,78,49);box(623,71,149,70,t,7)
text(698,106,'A   Inline\n(≤ 1/3 size)',18,True,w)
box(661,179,143,81,'#8a8d90');doc(615,184,61,78)
text(741,222,'B   External\n(> 1/3 size)',17,True,w)
text(221,336,'Read disputed file 2: 1,696 B',17)
box(48,389,350,26,pink,3);box(48,445,350,26,pink,3)
for j,row in enumerate([['Quality','Bytes','Effect','Match?'],['1','2,042','AB','No'],['5','1,696','AA','Yes'],['9','1,662','AA','No']]):
 for i,v in enumerate(row):text([84,167,260,349][i],[370,402,430,458][j],v,15.5,j==0 or v=='AA')
for y in [385,415,444,472]:ln(48,y,398,y,'#9a9ca0',.8)
poly([(85,483),(361,483),(268,541),(178,541)],pink)
for x,y,r in [(207,510,23),(245,520,18)]:
 poly([(x+r*(.8 if j%4<2 else 1)*math.cos(j*math.pi/16),y+r*(.8 if j%4<2 else 1)*math.sin(j*math.pi/16)) for j in range(32)],g)
 ell(x,y,r*.75,r*.75,pink)
arrow(223,542,223,565);ln(325,508,416,508);ln(416,508,416,336);arrow(416,336,390,336);text(358,529,'If split,',15);text(358,548,'read again',15)
for x in [168,230]:doc(x,569,49,49,t,'A')
text(224,633,'File 1 retains all three levels',17)
for x,s,c in [(475,'A',t),(536,'B','#f4c6c8'),(692,'A',t),(753,'A',t)]:doc(x,330,52,55,c,s)
arrow(614,360,667,360);text(532,402,'Proposal',16);text(749,402,'Shared action',16)
poly([(506,432),(529,422),(552,432),(549,455),(529,474),(509,455)],d)
ln(519,448,526,455,w,3);ln(526,455,541,439,w,3)
text(561,445,'Verify binding, authority\nand both files',17,l='left')
arrow(646,470,646,490);box(490,495,310,35,w,7,g);text(645,512,'Conditional write',18)
ln(645,531,645,548);ln(543,548,745,548)
for i in [543,745]:arrow(i,548,i,571)
for y in [610,595,580]:box(460,y-4,55,15,t,3);ell(487.5,y+9,55,14,t,w)
ell(487.5,575,55,16,t,w);ell(517,612,32,32,t,w)
ln(510,612,516,618,w);ln(516,618,525,607,w)
ell(718,602,51,51,red)
for x in [712,724]:ln(x,593,x,611,w,4)
for x,v,z in [(540,'Current','Store AA'),(761,'Stale','Defer')]:
 text(x,587,v,16,False,l='left');text(x,608,z,17,l='left')
ln(29,648,867,648,g,.9)
text(448,666,'Defer if evidence runs out, no common action exists or permission is missing.',16)
import os,sys
if os.getenv('NATURE_QA'):
    sys.path.insert(0,os.environ['NATURE_QA'])
    from audit_panel_alignment import require_matplotlib_panel_alignment
    f.canvas.draw()
    require_matplotlib_panel_alignment(f,json_out=root/'output'/'method51.layout.json')
f.savefig(p/'example.svg')
f.savefig(p/'example.pdf')
f.savefig(p/'example.png',dpi=300)

