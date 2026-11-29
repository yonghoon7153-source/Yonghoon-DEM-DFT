"""Verify local request ZIP and optionally compare exact Git blobs; no fetch or checkout."""
import argparse
import hashlib
from pathlib import Path, PurePosixPath
import subprocess
import zipfile

PIN = 'f841c299f7b1ed7502302999884a965109c2e056'
LIT = '163aeb4282aa7c737d35497dd02307a1b8f9f097'
ZIP_SHA = '0d8ccd65aab66e873c2e5f212d6d672b31d1a8f05cdd4473d6192e93c27be172'
DOC_SHA = '85c0d1be7045104ec1fef317e1d199bccc8eb843ba6f723cee70f8b64e90570e'
DOC = 'docs/reviews/coating_dem_s1a_prereg_draft_20261127.md'
PRIMARY = ('kim2023_mechanofusion', 'lee2026_lpscl', 'kissel2026', 'kim2025_conductive',
           'choi2026_bzox', 'lee2026_mechanical', 'wolf2026_extruder', 'pfeffer2001',
           'dave2003', 'kawaguchi2018', 'frankenberg2025_milling')
SUPPLEMENT = ('chen2004', 'kawaguchi2017', 'kawaguchi2023', 'nakamura2020')

def sha(data):
    return hashlib.sha256(data).hexdigest()

def require(condition, message):
    if not condition:
        raise ValueError(message)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive', type=Path)
    parser.add_argument('--git-dir', type=Path, help='Local Git object repository with both commits')
    args = parser.parse_args()
    actual = sha(args.archive.read_bytes())
    require(actual == ZIP_SHA, 'archive identity mismatch')
    print('ARCHIVE_SHA256', actual)
    with zipfile.ZipFile(args.archive) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) == 10 and z.testzip() is None, 'members or CRC')
        for name in names:
            p = PurePosixPath(name)
            require(not p.is_absolute() and '..' not in p.parts and chr(92) not in name and ':' not in name, 'unsafe member')
        lines = [line.split(maxsplit=1) for line in z.read('SHA256SUMS').decode('utf-8-sig').splitlines() if line.strip()]
        require(len(lines) == 9 and {n for h,n in lines} == set(names)-{'SHA256SUMS'}, 'manifest set')
        for expected, name in sorted(lines, key=lambda row: row[1]):
            data = z.read(name)
            require(sha(data) == expected, name)
            print('MEMBER', len(data), expected, name)
        require(sha(z.read(DOC)) == DOC_SHA, 'registration SHA')
        print('ZIP_CRC PASS; UNIQUE 10; INNER_SHA256 9/9')
        if args.git_dir is None:
            print('Git comparison skipped (no object repository supplied)')
            return
        def git(*argv):
            return subprocess.check_output(['git', '--no-optional-locks', '--no-lazy-fetch',
                                           '--git-dir='+str(args.git_dir), *argv])
        print('REPO_PIN', PIN, 'LITDB_PIN', LIT)
        repo_names = sorted(n for n in names if n.startswith(('docs/', 'scripts/')))
        require(len(repo_names) == 8, 'unexpected number of repo members')
        for name in repo_names:
            obj = PIN+':'+name
            require(git('cat-file','blob',obj)==z.read(name), 'Git mismatch '+name)
            print('EXACT_REPO_MEMBER', git('rev-parse',obj).decode().strip(),name)
        print('EXACT_REPO_MEMBERS 8/8')
        cards = git('ls-tree','-r','--name-only',LIT,'litdb/papers').decode().splitlines()
        for prefix in PRIMARY+SUPPLEMENT:
            match = [n for n in cards if PurePosixPath(n).name.startswith(prefix) and n.endswith('.md')]
            require(len(match) == 1, prefix)
            obj=LIT+':'+match[0]
            print('CARD' if prefix in PRIMARY else 'SUPPLEMENTARY_CARD',git('rev-parse',obj).decode().strip(),sha(git('cat-file','blob',obj)),match[0])
        for name in ('scripts/make_mixer_deck.py','docs/reviews/coating_dem_s0_prereg_draft_20261126.md',
                     'docs/reviews/mixer_first8_launch_preparation_20261106/planned_assets/PRECAL_R1_B2_C/in.mixer'):
            obj=PIN+':'+name
            print('REFERENCE',git('rev-parse',obj).decode().strip(),sha(git('cat-file','blob',obj)),name)

if __name__=='__main__':
    main()
