import json,subprocess
D=json.load(open('/home/claude/v11/package/icons.json'))['icons']
def body(n): return D[n]['body']
def sheet(names,out,cols=10,s=110):
    rows=-(-len(names)//cols); o=['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" fill="#1b1e28"/>'%(cols*s,rows*(s+14))]
    for i,n in enumerate(names):
        x,y=(i%cols)*s,(i//cols)*(s+14)
        o.append('<g transform="translate(%d,%d) scale(%f)" color="#e9e2cf" fill="#e9e2cf">%s</g><text x="%d" y="%d" font-size="10" fill="#9cf">%s</text>'%(x+8,y+2,(s-16)/512,body(n) if n in D else '',x+4,y+s+8,n+('' if n in D else ' ??')))
    o.append('</svg>'); open(out+'.svg','w').write(''.join(o)); subprocess.run(['rsvg-convert',out+'.svg','-o',out+'.png'])
if __name__=='__main__':
    sheet('lion dragon-head spiked-dragon-head double-dragon sea-dragon griffin-symbol minotaur bull owl barn-owl eagle-head hawk-emblem sea-turtle octopus sea-serpent unicorn direwolf wolf-head werewolf battle-mech mecha-head missile-mech robot-golem scarab-beetle angel-wings burning-skull fire-breath flame-spin fox-head tiger-head bear-head gorilla horse-head spartan centaur hydra cerberus raven swan pegasus gargoyle wyvern feathered-wing sphinx winged-sword winged-shield fairy fairy-wings fire-dash small-fire dinosaur-rex samurai-helmet black-knight-helm visored-helm rhinoceros-horn elephant-head shark-jaws whale-tail crab kraken-tentacle metal-golem-head'.split(),'s1')
    sheet('broadsword pointy-sword crossed-swords shining-sword shield round-shield checked-shield bordered-shield edged-shield boxing-glove-surprise gift-trap present magic-hat card-exchange card-pickup card-draw card-random card-play swap-bag body-swapping back-forth clockwise-rotation anticlockwise-rotation cycle return-arrow fast-forward-button next-button previous-button player-next hourglass ringing-bell silence silenced crown queen-crown jewel-crown all-seeing-eye eye-of-horus evil-eyes eye-target surrounded-eye sunrise sun-radiations light-bulb unlocking open-chest open-book magic-portal portal check-mark cancel egyptian-pyramids great-pyramid mayan-pyramid halt hand stop-sign private raise-zombie resurrection card-burn curled-leaf divert contract expand switch-weapon perspective-dice-six-faces-random conversation horizontal-flip vertical-flip rotate'.split(),'s2')
