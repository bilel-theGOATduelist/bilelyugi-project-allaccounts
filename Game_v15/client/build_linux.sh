cd /home/claude/edo4102/gframe; for f in *.cpp *.h *.inl; do cmp -s $f /home/claude/edolin/gframe/$f || cp $f /home/claude/edolin/gframe/$f; done
cp -ru /home/claude/edo4102/gframe/SoundBackends/. /home/claude/edolin/gframe/SoundBackends/
cd /home/claude/edolin; sed -E -i 's/fmt::localtime\(([A-Za-z_]+)\)/*std::localtime(\&\1)/g' gframe/*.cpp gframe/*.h
export VCPKG_ROOT=/home/claude/vcpkg TRAVIS_OS_NAME=linux BUILD_CONFIG=release ARCH=x64; bash travis/build.sh
