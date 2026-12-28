#!/bin/bash
set -e
cd /home/claude/v11/core
CXX=i686-w64-mingw32-g++
OBJ=/tmp/b11/obj32; mkdir -p $OBJ; rm -f $OBJ/*.o
COMMON="-O1 -DNDEBUG -DWIN32 -D_WIN32 -DNOMINMAX -DUNICODE -D_UNICODE"
LUAFILES=$(ls lua/src/*.c | grep -v -E 'lbitlib|lcorolib|ldblib|linit|loadlib|loslib|ltests|/lua\.c|luac|lutf8lib|onelua')
COREFILES="$(ls *.cpp) $(ls RNG/*.cpp 2>/dev/null || true)"
compile_lua() { $CXX $COMMON -x c++ -include lua/luaconf-customize.h -Ilua -c "$1" -o $OBJ/lua_$(basename $1 .c).o; }
compile_core() { $CXX $COMMON -std=c++17 -fno-rtti -fvisibility=hidden -DOCGCORE_EXPORT_FUNCTIONS -Ilua/src -c "$1" -o $OBJ/core_$(basename $1 .cpp).o; }
export -f compile_lua compile_core; export CXX COMMON OBJ
echo $LUAFILES | tr ' ' '\n' | xargs -P 4 -I{} bash -c 'compile_lua {}'
echo $COREFILES | tr ' ' '\n' | xargs -P 4 -I{} bash -c 'compile_core {}'
$CXX -shared -static -static-libgcc -static-libstdc++ -o /tmp/b11/ocgcore32.dll $OBJ/*.o
ls -la /tmp/b11/ocgcore32.dll
