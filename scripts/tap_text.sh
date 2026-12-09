#!/usr/bin/env bash
# tap_text.sh <xml> <regex>  -> taps centre of first node whose text or content-desc matches
x=$(python3 -I - "$1" "$2" <<'P'
import sys,re,xml.etree.ElementTree as E
r=re.compile(sys.argv[2],re.I)
for n in E.parse(sys.argv[1]).iter('node'):
  if r.search(n.get('text','')) or r.search(n.get('content-desc','')):
    a,b,c,d=map(int,re.findall(r'\d+',n.get('bounds')));print((a+c)//2,(b+d)//2);break
P
)
[ -n "$x" ] && adb shell input tap $x && echo "tapped $x" || echo "NOTFOUND $2"
