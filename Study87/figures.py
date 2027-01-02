"""Revision87. Amend vector labels in the two supplied source PDFs and plot sensitivity from Study86."""
from pathlib import Path
import csv
import pymupdf as f
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
home=Path(__file__).resolve().parent.parent
fig=home/'Paper87'/'figures'
def change(d,i,mapping):
    b=d.xref_stream(i)
    for a,z in mapping.items():
        assert a in b,a
        b=b.replace(a,z)
    d.update_stream(i,b)
def save(d,name):
    p=d[0]; assert not p.get_images()
    d.save(fig/(name+'.pdf'),garbage=4,deflate=True)
    p.get_pixmap(matrix=f.Matrix(2,2)).save(home/'Study87'/(name+'.png'))
d=f.open(fig/'scope73.pdf')
change(d,33,{b'.4 .53333339 .58431378 rg':b'.245 .478 .71 rg',b'.51 .81 .59 rg':b'.38 .73 .49 rg',
             b'.95686277 .84313729 .84313729 rg':b'.988 .918 .839 rg',b'.34509806 .34509806 .34901963 rg':b'.21 .21 .23 rg'})
change(d,49,{b'.8627451 .9254902 .9372549 rg':b'.951 .912 .975 rg',b'.9647059 .85490199 .85490199 rg':b'.988 .918 .839 rg',b'.25882355 .43137256 .49019609 rg':b'.45 .16 .59 rg'})
save(d,'scope87')
d=f.open(fig/'framework73.pdf')
change(d,29,{b'480.027 230.09 l':b'480.027 247.1 l',b'477.879 233.008 m 480.027 228.43 l 482.18 233.008 l':b'477.879 245.6 m 480.027 250.2 l 482.18 245.6 l',
    b'.376471 .533333 .584314 rg':b'.39 .34 .48 rg',b'.262745 .407843 .458824 rg':b'.38 .19 .48 rg',b'.956863 .776471 .784314 rg':b'.981 .782 .592 rg',
    b'.890196 .929412 .937255 rg':b'.95 .915 .97 rg',b'.901961 .635294 .65098 rg':b'.85 .52 .46 rg'})
change(d,30,{b'319 82.67018 99 11.900002 re f':b'.55 .173 .718 rg 319 82.67018 99 11.900002 re f',b'330.3564 85.87018':b'334.2 85.87018',b'(Target verification)':b'(Target verified?)'})
p=d[0]
p.draw_rect(f.Rect(455,251.2,505,264.3),color=None,fill=(.988,.918,.839))
p.insert_text((480-f.get_text_length('Reject','hebo',9)/2,261.1),'Reject',fontsize=9,fontname='hebo',color=(.55,.195,.15))
save(d,'framework87')
with (home/'Study86/out/gate_expected.csv').open() as z:rows=list(csv.DictReader(z))
mpl.rcParams.update({'pdf.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'tt87','font.size':9,'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.7,'legend.frameon':False})
v,axes=plt.subplots(1,2,figsize=(6.25,2.45),dpi=260)
v.subplots_adjust(left=.095,right=.978,bottom=.21,top=.736,wspace=.235)
for i,(ax,key,head) in enumerate(zip(axes,['expired','silent_flip'],['Expired link','Undetected redirection'])):
    r=[x for x in rows if x['fault']==key]
    ax.text(-.147,1.085,'ab'[i],weight='bold',fontsize=11,transform=ax.transAxes)
    ax.set_title(head,fontsize=9.6,pad=9,weight='bold')
    for var,label,colour,marker,style in [('correct','Correct','#8c2cb7','o','-'),('wrong','Wrong queue','#d98476','s','--'),('held','Held','#777777','^','-.')]:
        values=[100*float(x['expected_'+var])/624 for x in r]
        ax.plot([int(x['pct']) for x in r],values,label=label,color=colour,linestyle=style,marker=marker,markevery=[0,3,4,5,6],lw=1.7,ms=4.6,mec='white',mew=.45)
    ax.set(xlim=(-3,103),ylim=(-4,81),yticks=[0,20,40,60,80],xticks=[0,25,50,75,100],xlabel='Affected windows (%)')
    ax.tick_params(length=2.8)
axes[0].set_ylabel('Expected requests (%)')
v.legend(*axes[0].get_legend_handles_labels(),ncol=3,loc='upper center',bbox_to_anchor=(.54,1.027),handlelength=2.4)
import os,sys
if os.environ.get('FIGURE_AUDIT_PATH'):
    sys.path.insert(0,os.environ['FIGURE_AUDIT_PATH'])
    from audit_panel_alignment import require_matplotlib_panel_alignment
    require_matplotlib_panel_alignment(v,panel_ids=list('ab'),json_out='Lab87/align.json',overlay_svg='Lab87/align.svg',tolerance_pt=1.5,gutter_tolerance_pt=1.5,strict=True)
v.savefig(fig/'links87.pdf',metadata={'CreationDate':None,'ModDate':None})
v.savefig(home/'Study87/links87.svg',metadata={'Date':None})
v.savefig(home/'Study87/links87.png',dpi=160)

