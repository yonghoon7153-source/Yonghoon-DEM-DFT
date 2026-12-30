"""Review-only cross-check of the retained output, no integration and no external I/O.
Run on the shipped bytes. P1 conditions are asserted PRESENT at this pin.
DEVELOPMENT_DATA_ONLY / physics_result=false.
"""
from hashlib import sha256
from pathlib import Path
import re

HERE=Path(__file__).resolve().parent

def read(key):
    return (HERE/(key+'.txt')).read_text(encoding='utf-8')

def tests():
    a=read('suite')
    assert re.search(r'^Ran 45 tests in [.\d]+s\s+OK$',a,re.M)
    red=[line.split(': ')[1] for line in read('mutants').splitlines() if line.startswith('red: ')]
    assert (len(set(red)),len(red))==(52,60)
    assert read('facts').count('\nequal ')==5
    assert read('prior').count('actual=0 additional_side_travel=0')==6
    assert len(re.findall(r'^file \S+\.py sha256 ',read('prior'),re.M))==5
    print('5 inputs match, 45 passes, 52 mutants / 60 detections, 5 replays, 6 completed shear controls')

def blockers():
    z=read('faces').split("AM_cells 3.002000 SE_cells 5.998000 plate 3")[1].split('AM_cells')[0]
    a,b=map(float,re.findall(r'read_MPa=([\d.]+)',z))
    assert abs(a-300)<.04 and abs(b-300)>15 and 'centres=1+7' in z
    print('P101 actual face / nominal face MPa',a,b,'tool relative error percent',round((b-300)/3,6))
    cuts=re.findall(r'^cut (\d+) buffered \d+ changed_final \[\] changed_rows (.+)$',read('cuts'),re.M)
    missing=[int(n) for n,msg in cuts if 'stage' in msg]
    assert len(cuts)==20 and missing==[20,680,700,903,983,1003,1132]
    assert sum(row=='[]' for n,row in cuts)==13
    assert read('cuts').count('rows_equal True final_equal True')==3
    sec=read('fork').split('position 700')[1].split('position 701')[0]
    assert '[(203, 270.644' in sec and 'stage None vx 0.0' in sec and 'final arrays equal True' in sec
    print('P102 same 11 final arrays at 20 cuts, missing stage at',missing,'3 flushed controls match')
    edge=read('edge')
    assert edge.count('unsolved 0 0')==4
    pos=[float(s) for s in re.findall(r"final max abs diff \{'x': ([.0-9e+-]+),",edge)]
    assert len(pos)==4 and pos[0]>0 and pos[1]==0 and pos[2]>0 and pos[3]==0
    print('P103 max abs delta x by A/B at 0.25 and 1.25 steps',pos)
    for name in ['faces','fork','edge']:
        data=(HERE/(name+'.txt')).read_bytes()
        assert name+' exit 0 bytes '+str(len(data))+' sha256 '+sha256(data).hexdigest()+' equal_to_original True' in read('repeat')
    print('all three output sizes and hashes match repeat.txt')

def comparison():
    a=read('arms')
    assert a.count('changed final fields [] equal frames True')==2
    assert a.count(' rejected ')==5 and a.count(' accepted MAX_FRAMES')==3
    r=[line.split() for line in read('transfer').splitlines() if line.startswith('solid 3 1.0 ')]
    ratios=[float(row[5]) for row in r]
    assert len(set(row[3] for row in r))==11 and all(row[-1]=='0' for row in r)
    assert min(ratios)>.9 and max(ratios)<1.1
    n,m=map(int,re.search('scheduled A B ([0-9]+) ([0-9]+)',a).groups())
    print('load duration contrast 5100 steps as pct of two holds',round(510000/n,4),round(510000/m,4))
    print('fork controls 2/2, refused 5/5, stated changes accepted 3/3, preloaded plateau ratio range',min(ratios),max(ratios))
    assert read('steps').count('exact direct vs branch+observer: all frames, 11 arrays;')==2
    print('paired B checks match direct at full requested B strain and zero shear')

if __name__=='__main__':
    tests()
    blockers()
    comparison()
