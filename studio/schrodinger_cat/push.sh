#!/bin/bash
# copy scripts and geometry to the folder the PC bridge can read, and write a job file:  push.sh <job> <call> '<args json>' code...
O=/mnt/user-data/outputs/cat/pc; mkdir -p $O/geo $O/jobs; cp *.py $O/ 2>/dev/null; cp geo/*.npz $O/geo/ 2>/dev/null; cp -r tex $O/ 2>/dev/null
j=$1; c=$2; a=$3; shift 3; python3 - "$j" "$c" "$a" "$@" <<'P'
import sys,json; j,c,a,*code=sys.argv[1:]; json.dump(dict(code=code,call=c,args=json.loads(a or '{}')),open(f'/mnt/user-data/outputs/cat/pc/jobs/{j}.json','w'))
P
cat $O/jobs/$j.json; echo
