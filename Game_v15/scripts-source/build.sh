set -e
cd /home/claude/v11/src; python3 merge.py >/dev/null && cp bilelyugi_vex_*.lua ../files/expansions/script/ && python3 strings.py ../files/expansions/bilelyugi_vex_windows.cdb && (cd ../files/puzzles; python3 ../../src/puzzles.py) && python3 pycards.py && python3 cards14.py

mkdir -p ../files/expansions/pics; cp ../out/pics/*.jpg ../files/expansions/pics/; python3 art2.py ../files/expansions/pics; python3 art14.py ../files/expansions/pics; cp -r ../out/textures ../out/fonts ../out/sound ../files/
