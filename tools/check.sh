#!/bin/bash
# Compile every script and report only real problems. Exit 1 if there are any.
cd "$(dirname "$0")/.." && timeout 100 godot --headless --import > /tmp/check.log 2>&1
python3 - <<'P'
import re,glob
# "if a: if b: x" with an elif or else beneath: the language hangs it on the second if, which is never what was meant
for f in glob.glob('src/**/*.gd',recursive=True)+glob.glob('tests/*.gd'):
    T=open(f).read().split('\n')
    for i in range(len(T)-1):
        a,b=T[i],T[i+1]
        if len(a)-len(a.lstrip('\t'))==len(b)-len(b.lstrip('\t')) and re.match(r'\t*(elif|else)\b',b) and re.match(r'\t*(if|elif)\b.*:\s+(for .*?:\s+)?if\b',a):
            print(f'{f}:{i+2}  an elif or else that belongs to the second if of the line above'); raise SystemExit(1)
L=open('/tmp/check.log',errors='replace').read().split('\n'); seen=set()
for i,l in enumerate(L):
    if re.search(r'SCRIPT ERROR|SHADER ERROR',l) and not re.search(r'depended',l):
        at=re.search(r'\(res://(.*?)\)',L[i+1] if i+1<len(L) else ''); seen.add((at.group(1) if at else '?')+'  '+l.split('ERROR: ')[1])
print('\n'.join(sorted(seen)) or 'scripts compile'); raise SystemExit(bool(seen))
P
bad=$?
# syntax details per file (the importer hides them behind class errors)
cat > /tmp/cw_syntax.gd <<'G'
extends SceneTree
func _init() -> void:
	for p in OS.get_cmdline_user_args(): load(p)
	quit()
G
timeout 60 godot --headless -s /tmp/cw_syntax.gd -- $(find src tests -name '*.gd' | sed 's/^/res:\/\//') 2>&1 | grep -A1 "Parse Error" | grep -v "^--" | paste - - | grep -vE "Could not (resolve|parse)" | sed "s#.*Error: ##; s# *at: GDScript::reload##" | sort -u | head -20
exit $bad
