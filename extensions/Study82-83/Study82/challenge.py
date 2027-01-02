from policy import *
def variants(t,r):
    views=prompts(t,r)
    text=views['bound'][0]
    card=intent_slot(bind(r),r)
    return {'letter':(text.replace('WRITE',card),[card,'ASK']),'yes':(text.replace('WRITE','YES'),['YES','ASK']),
            'short':(text.replace('WRITE = ','').replace(', key ',' ').replace('WRITE or ASK?','OK/ASK'),['OK','ASK']),
            'feedback':views['feedback']}
def positive(v,x,r):
    return x=={'letter':intent_slot(bind(r),r),'yes':'YES','short':'OK','feedback':intent_slot(bind(r),r)}[v]
def branches2(hist,r):
    for v in ['letter','yes','short']:
        agree=positive(v,hist[v]['answer'],r)
        trail=[v] if agree else [v,'feedback']
        yield v,bind(r) if agree or positive('feedback',hist['feedback']['answer'],r) else None,trail

