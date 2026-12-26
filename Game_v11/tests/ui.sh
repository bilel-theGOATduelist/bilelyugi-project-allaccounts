export DISPLAY=:9
c(){ xdotool mousemove $1 $2; sleep 0.3; xdotool click 1; sleep ${3:-1}; }
m(){ xdotool mousemove $1 $2; sleep 0.4; }
s(){ import -window root $1; }
wh(){ for i in $(seq $1); do xdotool click $2; sleep 0.08; done; sleep 0.8; }   # 4 = in, 5 = out
