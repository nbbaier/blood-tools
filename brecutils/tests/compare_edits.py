#!/usr/bin/env python3
"""Runs the port and GNU recutils on random databases and commands.

usage: compare_edits.py GNU_DIR PORT_DIR SEED RUNS [SHOW]
GNU_DIR holds GNU recutils 1.9's own programs (for a source build, utils/.libs), PORT_DIR links
made by install.sh. Prints the first few differences, cut down to small ones. Some are expected:
see "Differences" in the README.
"""
import random,subprocess,sys,os,tempfile,shutil,collections
REF=os.path.join(sys.argv[1],''); NEW=os.path.join(sys.argv[2],'')
seed=int(sys.argv[3]); N=int(sys.argv[4]); CR=len(sys.argv)>6; show=int(sys.argv[5]) if len(sys.argv)>5 else 6
R=random.Random(seed)
env=dict(os.environ,TZ='UTC',LC_ALL='C.UTF-8')
F=['A','B','C','Date','N','Ref']
VAL=['1','2','10','-3','0x1F','007','3.5','.5','1e3','foo','bar','Foo','','a b','x\n+ y','yes','no','2 days ago','1 Jan 2010','2010-05-06 10:00','k1','k2','k3','foo@bar.org','é','"q"','a\\b','99999999999','encrypted-foo']
TYPES=['int','bool','real','line','range 0 10','range MAX','size 3','date','email','enum foo bar 1','regexp /^[a-z]+$/','field','uuid','rec T2','tt','nosuch','bogus!','range','enum','size x']
def val(): return R.choice(VAL)
def rec(ty=None):
    out=[]
    for _ in range(R.randint(1,5)):
        f=R.choice(F); v=val()
        out.append(f'{f}: {v}' if R.random()<.95 or v=='é' else f'{f}:{v}')
        if R.random()<.08: out.append('# in comment')
        if R.random()<.04 and out[-1][0]!='#': out.append('+ more')
        if R.random()<.03: out.append('B: long \\\nline')
    return '\n'.join(out)
def names(sep=' ',k=3): return sep.join(R.choice(F) for _ in range(R.randint(1,k)))
def desc(t):
    d=[f'%rec: {t}']
    for _ in range(R.randint(0,5) if R.random()<.8 else 0):
        k=R.choice(['type','type','type','typedef','key','mandatory','unique','prohibit','allowed','singular','sort','size','auto','confidential','constraint','doc'])
        v={'type':lambda:names(',',2)+' '+R.choice(TYPES),'typedef':lambda:R.choice(['tt','uu'])+' '+R.choice(TYPES+['uu','tt']),
         'key':lambda:R.choice(F),'size':lambda:R.choice(['3','< 4','<= 2','> 1','>= 2','x','0x2']),
         'constraint':lambda:sex(1),'doc':lambda:'some text\n+ more',
        }.get(k,lambda:names())()
        d.append(f'%{k}: {v}')
    if R.random()<.5: R.shuffle(d)
    return '\n'.join(d)
def db():
    parts=[]
    if R.random()<.2: parts.append('# head')
    def recs():
        for _ in range(R.randint(0,6)):
            parts.append(rec())
            if R.random()<.1: parts.append('# between')
    if R.random()<.4: recs()
    for t in ['T1','T2']:
        if R.random()<.75: parts.append(desc(t)); recs()
    s='\n\n'.join(parts)+R.choice(['\n','','\n\n'])
    if R.random()<.03: s+='bad line\n'
    return s
def sex(d=2):
    r=R.random()
    if d==0 or r<.3:
        return R.choice(["A","B","N","A[0]","B[1]","#A","#B","1","2","'foo'",'"bar"',"3.5","C","0","''","Date"])
    if r<.4: return R.choice(['!','#'])+' '+R.choice(['(%s)'%sex(d-1),'A'])
    if r<.45: return '-%d'%R.randint(0,5)
    if r<.55: return f'({sex(d-1)})'
    if r<.6: return f'({sex(d-1)}) ? ({sex(d-1)}) : ({sex(d-1)})'
    op=R.choice(['=','!=','<','>','<=','>=','&&','||','=>','+','-','*','/','%','&','~','<<','>>','=='])
    if op=='~': return f"{R.choice(F)} ~ '{R.choice(['^f','o+','[a-z]','x.y','1|2','(a)(b)?','^$'])}'"
    return f'{sex(d-1)} {op} {sex(d-1)}'
def fex():
    out=[]
    for _ in range(R.randint(1,3)):
        f=R.choice(F); r=R.random()
        if r<.2: f+='[%d]'%R.randint(0,2)
        elif r<.3: f+='[%d-%d]'%(R.randint(0,1),R.randint(0,3))
        elif r<.45: f=R.choice(['Count','sum','AVG','Min','Max','nofunc'] if R.random()<.95 else ['x'])+'('+f+')'
        if R.random()<.2: f+=':Z'
        out.append(f)
    s=','.join(out)
    if R.random()<.03: s+=R.choice([',','[','!'])
    return s
def seln():
    a=[]
    r=R.random()
    if r<.35: a+=['-e',sex(R.randint(0,3))]
    elif r<.5: a+=['-n',R.choice(['0','1','0,2','1-3','0-1,3','5','x','1-','2-1'])]
    elif r<.6: a+=['-q',R.choice(['foo','1','FOO',' ',''])]
    if R.random()<.2: a.insert(0,'-i')
    if R.random()<.05: a.append('-i')
    if R.random()<.5: a=['-t',R.choice(['T1','T2','T2','T1','T9','1x'])]+a
    return a
def cmd():
    t=R.choice(['recsel']*6+['recins','recdel','recset','recset','recfix','recfix','recinf','recfmt','rec2csv'])
    a=[]
    if t=='recsel':
        a=seln()
        if R.random()<.4: a+=[R.choice(['-p','-P','-R']),fex()]
        if R.random()<.2: a+=['-S',names(',')]
        if R.random()<.15: a+=['-G',names(',',2)]
        if R.random()<.1: a+=['-c']
        if R.random()<.15: a+=['-j',R.choice(F)]
        for o in ['-d','-C','-U','--print-sexps']:
            if R.random()<.12: a.append(o)
        if R.random()<.05: a+=['-s','pw']
    elif t=='recins':
        a=seln()
        for _ in range(R.randint(0,3)):
            if R.random()<.7: a+=['-f',R.choice(F),'-v',val().replace('\n+ ','\n')]
            else: a+=['-r',rec()]
        for o in ['--force','--verbose','--no-auto','--no-external']:
            if R.random()<.3: a.append(o)
    elif t=='recdel':
        a=seln()
        for o in ['--force','--verbose','-c']:
            if R.random()<.4: a.append(o)
    elif t=='recset':
        a=seln()+['-f',fex()]
        k=R.choice(['-s','-a','-S','-r','-d','-c'])
        a+=[k]
        if k in('-s','-a','-S'): a+=[val().replace('\n+ ','\n')]
        if k=='-r': a+=[R.choice(F+['Zed','1x'])]
        for o in ['--force','--verbose']:
            if R.random()<.4: a.append(o)
    elif t=='recfix':
        a=[R.choice(['--check','--sort','--auto','--check','--sort'])]
    elif t=='recinf':
        a=[o for o in ['-d','-n','-S'] if R.random()<.4]
        if R.random()<.3: a+=['-t','T1']
    elif t=='recfmt':
        a=[R.choice(['<{{A}}>\n','{{%s}}|{{B}}\n'%sex(2),'{{{A}}} {{ A[1] }}\n','{{x','{{A &&}}'])]
    else:
        if R.random()<.7: a=['-t',R.choice(['T1','T2'])]
        if R.random()<.3: a+=['-S',names(',')]
        if R.random()<.2: a+=['-d',';']
    return t,a
def run(d,t,a,s):
    try: p=subprocess.run([d+t]+a,input=s,capture_output=True,timeout=10,env=env)
    except subprocess.TimeoutExpired: return ('timeout',b'',b'')
    return p.returncode,p.stdout,p.stderr.replace(REF.encode(),b'').replace(NEW.encode(),b'').replace(b'recfix: error: cannot read file (NULL)\n',b'').replace(b'recset: error: cannot read file (NULL)\n',b'').replace(b'recdel: error: cannot read file (NULL)\n',b'')
def differs(t,a,s):
    r=run(REF,t,a,s); n=run(NEW,t,a,s)
    if r[0]!='timeout' and r[0]<0: return None
    return (r,n) if r!=n else None
def shrink(t,a,s):
    ls=s.decode().split('\n'); k=0
    kind=lambda d:(d[0][0]!=d[1][0],d[0][1]!=d[1][1])
    d0=differs(t,a,s)
    if not d0: return a,s
    k0=kind(d0); i=0; size=max(1,len(ls)//2)
    while size:
        i=0
        while i<len(ls):
            c=ls[:i]+ls[i+size:]; d=differs(t,a,'\n'.join(c).encode())
            if d and kind(d)==k0: ls=c
            else: i+=size
        size//=2
    i=0
    while i<len(a):
        for w in (2,1):
            c=a[:i]+a[i+w:]; d=differs(t,c,'\n'.join(ls).encode())
            if d and kind(d)==k0: a=c; break
        else: i+=1
    return a,'\n'.join(ls).encode()
bad=collections.Counter(); crash=0; shown=0
for i in range(N):
    s=db().encode(); t,a=cmd()
    r=run(REF,t,a,s); n=run(NEW,t,a,s)
    if r[0]!='timeout' and r[0]<0: 
        crash+=1
        if crash<=show and CR: print('CRASH',t,a,s.decode(),r[2][-200:],'NEW',n[:1],n[2][-200:]); print('-----')
        if n[0]!='timeout' and n[0] in(0,1): continue
    if t in('recins','recfmt') and b'expected a record' in r[2]: continue
    if r!=n:
        kind='out' if r[:2]!=n[:2] else 'err'
        bad[(t,kind)]+=1
        if shown<show:
            shown+=1; print('='*70); a,s=shrink(t,a,s); r=run(REF,t,a,s); n=run(NEW,t,a,s); print(t,a); print(s.decode()); print('--- ref',r[0]); print(r[1].decode()[-900:]); print('E:',r[2].decode()[-600:]); print('--- new',n[0]); print(n[1].decode()[-900:]); print('E:',n[2].decode()[-600:])
print(N,'runs; differences',dict(bad),'ref crashes',crash)
