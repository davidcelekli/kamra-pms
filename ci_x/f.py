import subprocess,sys
B=sys.argv[1]; F=B+'/apps/kamra/kamra/crs.py'; M=sys.argv[2]
def run():
    o=subprocess.run(f"cd {B} && printf 'exec(open(\"{M}\").read())\\nexit\\n' | bench --site test.localhost console",shell=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True).stdout
    if 'MINI ' not in o: print(o[-3500:])
    return [l[l.index('MINI'):] for l in o.splitlines() if 'MINI ' in l]
base=run(); print('base',base)
assert len(base)==2 and all('MINI PASS' in x for x in base)
s=open(F).read()
for n,o,w in [('no locale','loc.get("locale")}','None}'),('one locale for all','"locale": loc.get("locale")}','"locale": "en-IN"}')]:
    assert s.count(o)==1,(n,s.count(o))
    open(F,'w').write(s.replace(o,w)); r=run(); open(F,'w').write(s)
    print('caught' if any('FAIL' in x for x in r) else 'MISS' if len(r)==2 else 'BROKEN',n,'|',[x[:300] for x in r if 'FAIL' in x])
