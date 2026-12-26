#!/bin/bash
# usage: mk.sh <core dir> <obj dir> <out .so>
cd $1; export O=$2 OUT=$3
python3 - <<'P'
import glob,re,os
O=os.environ['O'];OUT=os.environ['OUT']
bad=re.compile(r'(lbitlib|lcorolib|ldblib|linit|loadlib|loslib|ltests|/lua\.c|luac|lutf8lib|onelua)')
objs=[];out=['all: '+OUT]
for f in glob.glob('lua/src/*.c'):
    if bad.search(f): continue
    o='%s/lua_%s.o'%(O,f.split('/')[-1][:-2]); objs.append(o)
    out.append('%s: %s\n\tg++ -O1 -DNDEBUG -fPIC -x c++ -include lua/luaconf-customize.h -Ilua -c %s -o %s'%(o,f,f,o))
for f in glob.glob('*.cpp')+glob.glob('RNG/*.cpp'):
    o='%s/core_%s.o'%(O,f.split('/')[-1][:-4]); objs.append(o)
    out.append('%s: %s $(wildcard *.h)\n\tg++ -O1 -DNDEBUG -fPIC -std=c++17 -fno-rtti -fvisibility=hidden -DOCGCORE_EXPORT_FUNCTIONS -Ilua/src -c %s -o %s'%(o,f,f,o))
out.insert(1,'%s: %s\n\tg++ -shared -o $@ %s'%(OUT,' '.join(objs),' '.join(objs)))
open(O+'.mk','w').write('\n'.join(out)+'\n')
P
mkdir -p $O; make -s -j$(nproc) -f $O.mk
