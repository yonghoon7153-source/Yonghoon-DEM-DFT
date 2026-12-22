"""Use the runner's own previous round, then deny only its two publication renames."""
import os, sys, tempfile, shutil
from pathlib import Path
sys.path.insert(0,'scripts')
import test_coating_mpm_stage3b0_r3 as T
D=T._drv()
assert not shutil.which('sbatch') and not shutil.which('squeue')
j=T._V28_LAUNCH
aid=D.spec_by_tag()['R7']['arm_id']
for deny in (False,True):
    with tempfile.TemporaryDirectory() as tmp:
        s,run,out,env=T._v28_folder(D,Path(tmp),T._v28_cut(D,['R7'],env=D.env_record()))
        assert Path(shutil.which('sbatch',path=env['PATH'])).parent==s.fake.bin
        s.over(j,'TIMEOUT')
        q=T._rsh(env,'status')
        assert q.returncode==0 and D.load_accounting(out)=={j:'TIMEOUT'}
        s.queued(j,'RUNNING')
        if deny:
            T._mkexe(s.fake.bin/'mv','case "$*" in *job_accounting.txt*) exit 1 ;; esac\nexec /bin/mv "$@"\n')
        q=T._rsh(env,'status')
        rc,txt=T._v28_cli(D,'--rerun-check','--out',str(out),'--arm',aid)
        print('rename refused',deny,'status',q.returncode,'says running','state=RUNNING' in q.stdout,
              'accounting',D.load_accounting(out),'default guard',rc,txt.strip().split(' guide=')[0])
        r=T._rsh(env,'rerun','--arm',aid,*T._V28_GO)
        print('runner',r.returncode,'submitted',len(s.submitted()))
