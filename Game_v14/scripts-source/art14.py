# CLAUDE-LEAD v14: pictures of the new cards (needs card_picture LOOK entries by family)
import sys,sqlite3
sys.path.insert(0,'/home/claude/v11/kit')
import card_picture as cp, art2, cards14, art
from ic import D
WORD={0x10002:'Quick-Play Spell',0x20002:'Continuous Spell',0x20004:'Continuous Trap',0x40002:'Equip Spell',2:'Spell',4:'Trap'}
RACE={1:'Warrior',2:'Spellcaster',4:'Fairy',8:'Fiend',64:'Aqua',0x100:'Rock',0x2000:'Dragon'}
if __name__=='__main__':
    out=sys.argv[1]; only=sys.argv[2:]
    for c in cards14.C:
        if only and str(c['id']) not in only: continue
        a,m,dk=c['col']; bk=c['bk']
        try: art2.scene(c['icon'],a,m,dk,bk,c['id'],'/tmp/_s.png',scale=.94)
        except Exception: art2.scene(c['icon'],a,m,dk,'rays',c['id'],'/tmp/_s.png',scale=.94)
        mon=c['typ']&1
        line=' '.join((art2.ATT.get(c['attr'],''),RACE.get(c['race'],''))) if mon else WORD.get(c['typ'],'')
        cp.make('/tmp/_s.png','%s/%d.jpg'%(out,c['id']),'spell' if c['id']==900000569 else 'twoback' if c['id'] in (900000566,900000568) else c['fam'],c['name'],c['atk'] if mon else None,c['df'] if mon else None,c['lv'] if mon else 0,line,c['desc'],focus=(.5,.5))
    print(len(cards14.C),'pictures v14')
