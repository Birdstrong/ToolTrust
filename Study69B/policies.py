from design69 import *
from re import sub
arms=['replay','refresh','normalize','agree','evidence','full']
def unique(ids):return ids[0] if len(ids)==1 else None
def normalize(text):return sub('[^a-z0-9]',' ',text.lower()).strip()
def decision(i,s,arm,original,active,hits,first,second,stable):
    primary=parse(i,s,first)
    other=parse(i,s,second)
    if arm=='replay':return unique(hits)
    if arm=='refresh':return primary
    if arm=='normalize':return unique([j for j,name in enumerate(active) if normalize(original)==normalize(name)])
    if arm=='agree':return primary if primary==other else None
    dest=unique([j for j in range(2) if key(i,j)==stable])
    if arm=='evidence':return dest
    if arm=='full':return dest if primary==dest else None
    raise KeyError(arm)
