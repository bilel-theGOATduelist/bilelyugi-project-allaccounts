#!/bin/bash
# CLAUDE-LEAD 2027-01-02. Rebuilds the Lead's whole workspace in the EMPTY sandbox of a new chat.
# usage: bash restore.sh          = engine, scripts, automatic duels (a few minutes)
#        bash restore.sh client   = the same + the real game on Linux (client build, screenshots)
set -e
HERE=$(cd "$(dirname "$0")"; pwd)
say(){ echo "== $*"; }
say "1 tools"; need=""; for p in xz:xz-utils g++:g++ rsvg-convert:librsvg2-bin convert:imagemagick i686-w64-mingw32-g++:g++-mingw-w64-i686 7z:p7zip-full; do command -v ${p%%:*} >/dev/null || need="$need ${p##*:}"; done
[ -z "$need" ] || (apt-get update -qq; apt-get install -y -qq $need >/dev/null)
python3 -c "import numpy,PIL,fontTools" 2>/dev/null || pip install -q --break-system-packages numpy pillow fonttools
say "2 files"; tar -C / --no-same-owner -xJf "$HERE/workspace.tar.xz"
say "3 official cards and scripts"; [ -d /tmp/cs ] || git clone -q --depth 1 https://github.com/ProjectIgnis/CardScripts /tmp/cs; cp /home/claude/keep/eng14.diff /tmp/; [ -d /tmp/bc ] || git clone -q --depth 1 https://github.com/ProjectIgnis/BabelCDB /tmp/bc
cp /home/claude/keep/harness_vex2_rand.py /home/claude/keep/stress2.py /home/claude/keep/open.sh /home/claude/keep/mm.sh /tmp/
say "4 engine"; bash /home/claude/keep/mk.sh /home/claude/v11/core /home/claude/v11/obj /home/claude/v11/ocg.so; ls -la /home/claude/v11/ocg.so
if [ "$1" = client ]; then
 say "5 game (85 MB)"; mkdir -p /home/claude/v11/rel/x; cd /home/claude/v11/rel; [ -f l.tgz ] || curl -sSL -o l.tgz https://github.com/ProjectIgnis/edopro-assets/releases/download/41.0.2/ProjectIgnis-EDOPro-41.0.2-linux.tar.gz; tar -C x -xzf l.tgz
 mkdir -p /srv/game; cp -rn x/ProjectIgnis/* /srv/game/; cp /tmp/bc/cards.cdb /srv/game/; cp -rn /tmp/cs /srv/game/script/CardScripts 2>/dev/null || true; cp -r /home/claude/v11/files/* /srv/game/; id gamer >/dev/null 2>&1 || useradd -m gamer; mkdir -p /tmp/xdg; chown gamer /tmp/xdg
 say "6 client"; sed -i 's/^bash travis\/install-premake5.sh$/[ -x premake5 ] || bash travis\/install-premake5.sh/' /home/claude/keep/linbuild.sh; bash /home/claude/keep/linbuild.sh > /home/claude/lin.log 2>&1 || (tail -20 /home/claude/lin.log; exit 1); ls -la /home/claude/edolin/bin/x64/release/ygoprodll
fi
say "READY. Test: PZ='*Test37*' bash /home/claude/t/r.sh 3   |  start the game: bash /home/claude/keep/inst.sh"
