#!/usr/bin/env python3
"""Runs the port and GNU recutils on random dates, regular expressions, CSV and options.

usage: compare_parsers.py GNU_DIR PORT_DIR date|re|csv|opt SEED RUNS
GNU_DIR holds GNU recutils 1.9's own programs (for a source build, utils/.libs), PORT_DIR links
made by install.sh. Prints the first few differences, cut down to small ones. Some are expected:
see "Differences" in the README.
"""
import random,subprocess,sys,os,collections
REF=os.path.join(sys.argv[1],''); NEW=os.path.join(sys.argv[2],'')
mode=sys.argv[3]; seed=int(sys.argv[4]); N=int(sys.argv[5]); R=random.Random(seed)
def run(d,t,a,s,tz='UTC'):
    env=dict(os.environ,TZ=tz,LC_ALL='C.UTF-8')
    p=subprocess.run([d+t]+a,input=s,capture_output=True,timeout=10,env=env)
    return p.returncode,p.stdout,p.stderr.replace(REF.encode(),b'').replace(NEW.encode(),b'')
def date():
    r=R.random
    def d():
        y,m,dd=R.randint(1,2100),R.randint(0,13),R.randint(0,32)
        mn=R.choice('Jan February mar Apr May June Jul aug Sept Oct NOV Dec Foo'.split())
        return R.choice([f'{y}-{m}-{dd}',f'{y:04}-{m:02}-{dd:02}',f'{m}/{dd}/{y}',f'{m}/{dd}/{y%100}',f'{m}/{dd}',f'{dd} {mn} {y}',f'{dd} {mn}',f'{mn} {dd}, {y}',f'{mn} {dd}',f'{dd}-{mn}-{y%100}',f'{y}{m:02}{dd:02}',f'{mn} {y}',f'{y}/{m}/{dd}'])
    def t():
        h,m,s=R.randint(0,25),R.randint(0,61),R.randint(0,61)
        x=R.choice([f'{h}:{m:02}',f'{h}:{m:02}:{s:02}',f'{h}:{m:02}:{s:02}.{R.randint(0,999)}',f'{h}pm',f'{h} a.m.',f'{h%13}:{m:02}am',f'T{h:02}:{m:02}',f'{h:02}{m:02}'])
        return x+(R.choice(['','',' +0200','-05:30','Z',' EST','CEST',' UTC+3',' EST DST','+14','+25:00']) if r()<.5 else '')
    def rel():
        n=R.choice([str(R.randint(0,40)),'+%d'%R.randint(0,9),'-%d'%R.randint(0,9),'a','next','last','third','this','twelfth',''])
        return n+' '+R.choice('day days week month months year fortnight hour min sec seconds foo weeks'.split())+R.choice(['',' ago',' hence'])
    def day(): return R.choice(['','next ','last ','third '])+R.choice('Mon tuesday Wed thurs fri SAT Sunday'.split())
    parts=[R.choice([d,t,rel,day,lambda:R.choice(['now','today','tomorrow','yesterday','noon','midnight','@123456','@-5.5','(comment)','20100506T101112','TZ="America/New_York"','jan','x']) ])() for _ in range(R.choice([1,1,2,2,3]))]
    if r()<.6: parts=[d()]+([t()] if r()<.6 else [])+([rel()] if r()<.4 else [])
    return ' '.join(parts)
def regex():
    out=''
    for _ in range(R.randint(1,5)):
        a=R.choice(['a','b','.','[ab]','[^a]','(a|b)','(ab)','[[:alpha:]]','^','$','\\.','\\w','x','(a(b)?)','\\1','[]a]','[a-c]','\\<','\\>','\\b','é','[éü]','|','()','{','a{2}','\\(','\\W','\\s','[a\\]','(','[[:foo:]]',')','*'] if R.random()<.95 else ['+','?'])
        out+=a+R.choice(['','','','*','+','?','{1,2}','{2}','{,2}','{0,}'])
    return out
bad=0
for i in range(N):
    tz='UTC'; t='recsel'
    if mode=='date':
        tz=R.choice(['UTC','America/New_York','Europe/Amsterdam','Asia/Kolkata','Australia/Lord_Howe'])
        ds=[date() for _ in range(30)]
        s='%rec: X\n%type: D date\n%sort: D\n\n'+'\n\n'.join('D: '+d for d in ds)+'\n'
        q=run(NEW,'recfix',[],s.encode(),tz); p=run(REF,'recfix',[],s.encode(),tz)
        if q!=p:
            bad+=1
            if bad<4: print(tz); print('\n'.join(l+' :: '+s.split('\n')[int(l.split(':')[1])-1] for l in set(p[2].decode().split('\n'))^set(q[2].decode().split('\n')) if l))
        inv={int(l.split(':')[1]) for l in p[2].decode().split('\n') if l}
        lines=s.split('\n'); ok=[l for k,l in enumerate(lines,1) if l.startswith('D: ') and k not in inv]
        s='%rec: X\n%type: D date\n%sort: D\n\n'+'\n\n'.join(ok)+'\n'
        a=['-t','X']
    elif mode=='re':
        words=[''.join(R.choice(['a','b','c','x','.',' ','é','ab','aa','_','{','(']) for _ in range(R.randint(0,6))) for _ in range(12)]
        rx=regex(); s='\n\n'.join(f'I: {k}\nA: {w}' for k,w in enumerate(words))+'\n'
        a=(['-i'] if R.random()<.2 else [])+['-P','I','-C','-e',"A ~ '"+rx.replace("'","")+"'"]
    elif mode=='csv':
        t='csv2rec'; al=['a','b',' ','"','"',',',',','\n','\n','\r\n','\t','é','""','x y']
        s=R.choice(['A,B,C\n','A, B ,"C d"\n','A\n','\n\nA,B\n',''])+''.join(R.choice(al) for _ in range(R.randint(0,25)))+'\n'
        a=[o for o in ['-s','-e'] if R.random()<.3]+(['-t','Foo'] if R.random()<.3 else [])
    elif mode=='opt':
        t=R.choice('recsel recins recdel recset recinf recfix recfmt csv2rec rec2csv'.split())
        pool=['-t','T','--type','--type=T','--ty=T','-p','A','-c','--count','--cou','-P','-CdU','-pA','-n','0','-n0,1','-e','A=1','-eA','-q','1','-i','-m','1','--random=x','--force','--forc','--no','--no-a','--verb','--set=1','--set','-f','B','-v','2','-s','x','-S','A','--print','--print-r=A','--help','--version','--delete','--sort','--zz','-Z','--','-','--check','--encrypt','--password=x','--descr','--rename=Q','-r','X: 1','-d','--join=A','-j','A','--uniq=3']
        a=[R.choice(pool) for _ in range(R.randint(0,4))]
        s='A: 1\nB: 2\n\nA: 2\n'
        if '--version' in a or '--help' in a or any('-m' in x or 'ran' in x for x in a): continue
    p=run(REF,t,a,s.encode(),tz); n=run(NEW,t,a,s.encode(),tz)
    if p[0]<0: continue
    if mode=='opt':
        if t=='recinf' and p[1][:5]==b'error': continue
        if b'Usage' in p[1]: p=(p[0],b'',b''); n=(n[0],b'' if b'Usage' in n[1] else n[1],b'')
        if b"mbiguous" in p[2]: p=(p[0],p[1],b''); n=(n[0],n[1],b'')
    if mode=='csv' and b'quote is' in n[2]: continue
    if mode=='csv' : p=(p[0],p[1],b'') ; n=(n[0],n[1],b'')
    if p!=n:
        bad+=1
        if bad<12:
            print('='*50,t,a,tz)
            if mode=='date':
                x=p[1].decode().split('\n\n'); y=n[1].decode().split('\n\n')
                print([ (u,v) for u,v in zip(x,y) if u!=v][:4])
            else: print(repr(s)); print(p); print(n)
print(mode,'differences',bad,'of',N)
