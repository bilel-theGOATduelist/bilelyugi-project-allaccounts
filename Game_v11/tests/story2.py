import v9,drv
def pick(w,cap,b,st):
    if w==0 and st['turn']==2 and st['phase']==4:
        for want in ('Vex-set from','3 cards','Yes'):
            for i,x in enumerate(b):
                if x.startswith(want) and (want not in done): done.add(want); return i
    for i,x in enumerate(b):
        if x.startswith('Pass'): return i
    return 0
done=set()
def cards(s,w,st,n):
    if w==1 and 'you' and s.seen.get('x') is None and 'Vex' in str(st.get('ev1')) and n: s.seen['x']=1; return 0
    return None
P=drv.Policy(battle=lambda *a:'end',idle=lambda s,w,st,i:'ep',cards=cards)
o=v9.play(v9.PZ[0],P,pick,turns=3)
i=next(i for i,l in enumerate(o) if 'turn 2' in l); print('\n'.join(l for l in o[:i] if 'cards?' in l)); print('\n'.join(o[i:][:60]))
