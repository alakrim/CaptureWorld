#!/bin/bash
# Builds what tools/adreno/shade.sh needs, once: Mesa's own driver for the Adreno chips, with a stand-in for the chip itself, so
# that it compiles shaders here just as for a phone and says what they cost. Goes to $ADRENO (~/.cache/adreno), nothing of it
# into the project. Ubuntu, as root; some minutes on four cores. Run it again if it was cut off.
set -e; A=${ADRENO:-$HOME/.cache/adreno}; HERE=$(cd "$(dirname "$0")"; pwd); V=${MESA:-25.2.8}; mkdir -p "$A"; cd "$A"
WANT="flex bison ninja-build gcc g++ pkg-config libdrm-dev libelf-dev libexpat1-dev zlib1g-dev libxml2-dev libarchive-dev glslang-tools python3-pip"
apt-get install -y --no-install-recommends $WANT > apt.txt 2>&1 || { apt-get update > /dev/null 2>&1; apt-get install -y --no-install-recommends $WANT > apt.txt 2>&1; }
[ -d py/mesonbuild ] || pip install --target py mako pyyaml packaging meson > pip.txt 2>&1
[ -d mesa-$V ] || { curl -sfL -o m.tar.xz http://archive.ubuntu.com/ubuntu/pool/main/m/mesa/mesa_$V.orig.tar.xz; tar xf m.tar.xz; }
export PYTHONPATH=$A/py PATH=$A/py/bin:$PATH
[ -f b/build.ninja ] || meson setup b mesa-$V -Dgallium-drivers=freedreno -Dvulkan-drivers= -Dplatforms= -Dglx=disabled -Degl=enabled -Dgbm=enabled -Dglvnd=disabled -Dopengl=true -Dgles1=disabled -Dgles2=enabled -Dllvm=disabled -Dtools=drm-shim -Dbuildtype=release -Dvideo-codecs= -Dzstd=disabled -Dgallium-va=disabled -Dfreedreno-kmds=msm > meson.txt 2>&1
ninja -C b -j${JOBS:-3} > build.txt 2>&1 || { tail -5 build.txt; exit 1; }
gcc -O1 -w -o cost "$HERE/cost.c" -I mesa-$V/include -Lb/src/egl -lEGL; echo "ready: $A"
