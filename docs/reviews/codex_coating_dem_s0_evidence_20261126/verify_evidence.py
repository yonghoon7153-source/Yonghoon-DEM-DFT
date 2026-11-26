"""Reproduce the review tables in a temporary directory without a DEM engine."""
import csv
import math
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent

def run(path):
    result = subprocess.run([sys.executable, '-I', '-B', '-X', 'utf8', str(path)],
                            capture_output=True, check=True)
    print('\n'.join(result.stdout.decode('utf-8').splitlines()).strip())

def records(name):
    with (here / name).open(encoding='utf-8', newline='') as stream:
        return list(csv.reader(stream, delimiter='\t'))[1:]

with tempfile.TemporaryDirectory() as scratch:
    for code, tables in [('check_s0.py', ['s0_numbers.tsv']),
                         ('memo/recalculate.py', ['memo/numbers.tsv', 'memo/assumptions.tsv'])]:
        copy = Path(scratch) / code
        copy.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(here / code, copy)
        run(copy)
        for name in tables:
            if (Path(scratch) / name).read_bytes() != (here / name).read_bytes():
                raise ValueError('replay mismatch: ' + name)
            print('byte-equal', name, 'rows', len(records(name)))
run(here / 'gate_examples.py')
cards = records('memo/bibliography.tsv')
sources = {row[1] for row in records('memo/sources.tsv')}
assert len(cards) == len({row[5] for row in cards}) == 23
assert sum(row[4].startswith('10.') for row in cards) == 22
assert all(row[5] in sources for row in cards)
s = {row[0]: float(row[2]) for row in records('s0_numbers.tsv')}
assert math.isclose(sum(s[f'고리{k} 자유부피'] for k in range(1, 8)), s['자유부피'], abs_tol=5e-9)
assert len([k for k in s if '팔 ' in k]) == 27
assert s['양끝 포함 스냅샷'] == 201
print('PASS seven-ring sum, 27 costs, 201 closed frames; 23 card identities, 22 DOI')
