import v9,drv,re,collections
R=collections.Counter()
for pz in (0,1,2):
  for seed in range(40):
    try: e,o=v9.one(pz,seed)
    except Exception as x: R['exc '+repr(x)[:50]]+=1; continue
    since=None; budget=0; turnp=None; stat=False
    for i,l in enumerate(o):
        if l.startswith('== turn'): turnp=l[-3:-1]; budget=0; since=None; stopped={}
        if '=> Yes: Vex-set' in l: since=i
        m=re.search(r'\[P0\] (.*?) \|\| (.*?)  =>',l)
        if m and 'Vex-set from' in m[2]:
            if turnp=='P0': R['BAD offered on own turn']+=1
            if m[1].startswith('Vex step'): R['BAD in Vex step']+=1
            if since is not None:
                seg=[x for x in o[since+1:i] if 'loc 1 ->' not in x and 'card-window' not in x and 'cards?' not in x and '[P0]' not in x]
                seg2=[x for x in o[since+1:i] if '=>' in x and re.search(r'=> (Beta|Alpha|Mani|Change|Pos)',x)]
                if not seg and not seg2: R['BAD twice in a row']+=1; print(pz,seed,o[since:i+1])
                else: R['ok offered again after something happened']+=1
                since=None
        if m and '=>' in l and re.search(r'=> [1-5] cards?$',l): budget+=int(re.search(r'=> (\d)',l)[1])
        if budget>5: R['BAD budget']+=1
        if '(card-window text for P1: Your opponent Vex-set' in l:
            nxt=[x for x in o[i+1:i+6] if 'cards? P1' in x]
            R['opponent card window after Vex-set' if nxt else 'opponent had no card to use after Vex-set']+=1
            if nxt and 'Typhoon' in nxt[0]: R['  ... and could use MST']+=1
        if l.startswith('   [P0] ') and 'Stop asking' in l and l.startswith('   [P0] Last Vex window: ') and 'End Phase ||' in l: R['BAD stop at End last call']+=1
    caps=set(re.findall(r'\[P\d\] (.*?) \|\|','\n'.join(o))); R.update('CAP '+c for c in caps)
for k,v in sorted(R.items()): print(v,k)
