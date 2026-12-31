#cap.sh N: N quick screenshots in /tmp/cap (jpg)
rm -rf /tmp/cap; mkdir -p /tmp/cap; for i in $(seq -w $1); do DISPLAY=:9 import -window root -quality 85 /tmp/cap/$i.jpg; sleep 0.15; done
