#!/usr/bin/env python3
"""Runs commands through the shell function in bash, zsh and fish, in new temporary directories.

    tests/commands.py [--update]     # compares with commands.txt, or writes it
"""
import datetime, difflib, os, pty, re, shutil, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))

B = os.path.join(HERE, '..', 'bin', 'btry')
EXPECTED = os.path.join(HERE, 'commands.txt')
TRIES = ['2025-01-01-alpha', '2025-02-02-beta', '2024-03-03-beta', 'plain',
         '2025-05-05-$(touch HACKED)', "2025-06-06-it's;touch HACKED",
         '2025-07-07-back\\', "2025-08-08-q\\';touch HACKED;'"]
STEPS = r'''
cd @W
try list; echo "rc $RC"
try list --print0 | tr '\0' '|'; echo
try list bet --paths --limit 1
try list zzz; echo "rc $RC"
try list --limit x; echo "rc $RC"
try path alph
try go alph; pwd
try go; echo "rc $RC"
try go zzqq; echo "rc $RC"
try go plain; try -; pwd; try -; pwd
mkdir sub; cd sub; try -; pwd
cd @W
try new two words; try new two words; try new 'a;b'; echo "rc $RC"
try rename beta x; echo "rc $RC"
try rename alpha omega y; pwd
try rename 2025-02-02-beta other; try rename other omega-y; pwd
try rename plain 2024-03-03-beta; echo "rc $RC"
try promote omega-y; echo "rc $RC"
try promote plain @W/proj; pwd
try promote plain @W/proj; echo "rc $RC"
try promote 2025-01-01-omega-y; pwd
try remove nope; echo "rc $RC"
try remove plain --and-keys ESC; echo "rc $RC"
try cd new --and-keys ESC; echo "rc $RC"
cd @W; git init -q repo; cd repo; git commit -q --allow-empty -m x
try . wt >/dev/null 2>/dev/null; try rename wt moved
git -C @W/repo worktree list --porcelain | grep ^worktree
export CMUX_SOCKET_PATH=x
try clone file://@W/none/none 2>/dev/null; echo "rc $RC"
'''
SHELLS = {'bash': ['bash', '--norc'], 'zsh': ['zsh', '-f'], 'fish': ['fish', '--no-config']}

def run(shell):
    w = os.path.realpath(tempfile.mkdtemp(prefix='btry-' + shell))
    os.mkdir(w + '/t'); os.mkdir(w + '/proj')
    for i, name in enumerate(TRIES):
        os.mkdir(f'{w}/t/{name}')
        os.utime(f'{w}/t/{name}', (1735689600 + i * 3600,) * 2)
    init = f'"{B}" init {w}/t | source' if shell == 'fish' else f'eval "$("{B}" init {w}/t)"'
    text = init + STEPS.replace('@W', w).replace('$RC', '$status' if shell == 'fish' else '$?')
    with open(w + '/steps', 'w') as f: f.write(text)
    env = dict(os.environ, SHELL='/bin/' + shell, TERM='xterm', HOME=w, GIT_CONFIG_NOSYSTEM='1',
               GIT_AUTHOR_NAME='a', GIT_AUTHOR_EMAIL='a@b', GIT_COMMITTER_NAME='a', GIT_COMMITTER_EMAIL='a@b')
    env.pop('TRY_PROJECTS', None)
    env.pop('TRY_PATH', None)
    chunks = []
    pid, fd = pty.fork()
    if pid == 0:
        os.environ.clear(); os.environ.update(env)
        os.execvp(SHELLS[shell][0], SHELLS[shell] + [w + '/steps'])
    while True:
        try: data = os.read(fd, 65536)
        except OSError: break
        if not data: break
        chunks.append(data)
    os.waitpid(pid, 0)
    out = b''.join(chunks).decode(errors='replace').replace('\r', '').replace(w, '@')
    out = re.sub(r'\x1b\[[0-9;?<>=]*[a-zA-Z]|\x1b[78=>]', '', out)
    hacked = [p for p, _, files in os.walk(w) if 'HACKED' in files]
    out += '\n'.join(sorted(os.listdir(w + '/t'))) + '\n'
    if hacked: out += 'A NAME WAS RUN AS A COMMAND\n'
    return out.replace(datetime.date.today().isoformat(), 'TODAY')

if '--update' in sys.argv:
    with open(EXPECTED, 'w') as f: f.write(run('bash'))
    sys.exit()
with open(EXPECTED) as f: expected = f.read()
failed = False
for shell in SHELLS:
    if not shutil.which(shell):
        print('skipped', shell)
        continue
    got = run(shell)
    print('ok' if got == expected else 'FAILED', shell)
    if got != expected:
        failed = True
        print('\n'.join(difflib.unified_diff(expected.split('\n'), got.split('\n'), 'expected', shell, lineterm='', n=1)))
sys.exit(failed)
