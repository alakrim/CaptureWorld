#!/bin/bash
# film.sh outdir "x,z,yaw" program every   LIBGLB=<clips.glb>; NOW=1 keeps our own movement
cd /home/user/CaptureWorld; mkdir -p $1; export XDG_DATA_HOME=$(mktemp -d) SKY=clear
timeout ${LIMIT:-100} xvfb-run -a -s "-screen 0 1920x1080x24" godot --path . --fixed-fps 30 --audio-driver Dummy --resolution ${RES:-1280x720} --script tools/trials/clips_run.gd -- $1/f.jpg drive "$2" "$3" ${4:-1} side 2>&1 | grep -E 'SCRIPT|at:|drive|speed' | head -8
