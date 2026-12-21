#!/usr/bin/env python3
"""믹서 precal 지도 팔 묶기 · 판독 블록 (G4) + 시드 검사 (G7) — D3 탐색 팔 등록 초안 v2 §8.

머리 표지 = DEVELOPMENT_DATA_ONLY · PRECAL_MAP · NOT_A_VERDICT.  개발 자료 · 등록 전 · 실행 승인 아님.
이 도구는 런을 띄우지 않고, 범주 · 문턱 · 구간 · 짝 통계 · 시드 불확도를 내지 않는다 (기술 값만).

  bind(name)          PRECAL_R<r>_B<b>_<U|C> → 고정 칸 표 (sha256 고정) 의 칸.  'observe' = R1_B3 하나
                      (오늘 준비 도구의 첫 여덟 레시피) · R1_B1 · R1_B2 = 기존 판독 파일만 (cell_pointer) ·
                      R2 · R3 = 레시피 없음 (cell_no_recipe) · B2 · B2S* · MIXER_B2_* = 거부 (name_b2).
  load_observer(dir)  관측기 9 모듈 바이트를 E0 영수증 (job 366423) 의 observer_modules_sha256 과 맞춘 뒤에만
                      그 바이트를 그대로 컴파일해 읽는다 (다르면 import 전에 거부).
  read_pair(...)      R1_B3 짝 반환을 기존 관측기 (mixer_precal_observe.analyse_run) 로 읽어
                      U · C · C − U · U − N0 기술 값 + 좌표 반올림 범위 (lo ⊆ 등록 ⊆ hi) 를 낸다.
  pointer(pair)       R1_B1 · R1_B2 = 판독 파일 경로 · sha256 · 잡 번호만 (값을 다시 계산하지 않는다).
  check_map_seed      지도 런 시드 (deck_meta seed + 덱 insert 시드) 가 32452843 이 아니면 거부.
  check_map_manifest  지도 런 목록 — 시드 하나 (32452843) · 이름 · 중복.
  check_confirmation_seeds  확인 시드 후보가 금지 시드 6 개 또는 그 층상 삽입 둘째 흐름
                      (make_mixer_deck._next_prime(s + 2)) 과 겹치면 거부.
"""
import argparse
import copy
import hashlib
import importlib
import json
import math
import os
from pathlib import Path
import re
import stat
import sys
import types

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
TOOL_NAME = 'mixer_precal_map_readout/1 (2026-12-21)'
HEADER = ('DEVELOPMENT_DATA_ONLY', 'PRECAL_MAP', 'NOT_A_VERDICT')
ARMS = ('U', 'C')
SCHEMA = 'mixer_precal_observe/1'

# ───────────────────────── 시드 (G7) ─────────────────────────
MAP_SEED = 32452843
#: 9 월 개발 시드 = make_mixer_deck.CAMPAIGN_SEEDS (= mixer_deck_diff.DEV_SEEDS · 시험이 대조한다)
SEPTEMBER_DEV_SEEDS = (32452843, 49979687, 67867967)
#: B2 계열 시드 (B2 · B2S2–S4 와 확인 세 시드) — 등록 초안 v2 §3 · 1저자 12-21 Q5
B2_FAMILY_SEEDS = (49979687, 67867967, 15485863, 86028121, 104395301)
FORBIDDEN_CONFIRMATION_SEEDS = frozenset((MAP_SEED,) + SEPTEMBER_DEV_SEEDS + B2_FAMILY_SEEDS)

# ───────────────────────── 고정값 (pins) ─────────────────────────
OBSERVER_MODULES = ('mixer_precal_observe', 'mixer_precal_prepare', 'mixer_contact_reader',
                    'measure_mixing_index', 'measure_bed_aspect', 'make_mixer_deck',
                    'mixer_deck_readback', 'mixer_deck_diff', 'make_mixer_resume')
APPROVED_OBSERVER_SHA256 = {
    'mixer_precal_observe': 'bb2f322987fa6eb2e49159e6cc1447f5264036fc9cd84b3f4d59a60ffbc63710',
    'mixer_precal_prepare': '6e2eb695b702f71c4bfb1bc32c6bf8643e7f0b0a93df59ec6f4310aeca5514c6',
    'mixer_contact_reader': '6cba281e6c72ca8317117542a0e706d75ce8eea63ed9094e7e7292c2c1f6b6de',
    'measure_mixing_index': '4375ec56c39ac997b9eca4d0bf30feb8ded06456a722329550230c1e0867c31a',
    'measure_bed_aspect': 'b3ab8d59561f0a28d920f0e81cb590ca98391a3b81410ca619bf97f0e63d7880',
    'make_mixer_deck': 'dc253bc8319077bc1e41635ae30ec588eb4a14c899db075e064192c4ef9cf6f7',
    'mixer_deck_readback': '791f72e96bd72d1ad118d347e5dbfdc5fd67e8b30e2ee602c6fbf7109f37091a',
    'mixer_deck_diff': '3642fd8bec56c6d55fbb602950338be248792bb4ea5d25ab95b981bc2fe335b3',
    'make_mixer_resume': 'b0930cd7704fa2298578c147ccdb5f4e38780c867193a221783affc2cd82279e',
}
OBSERVER_PIN_SOURCE = dict(path='docs/data/mixer_e0_pilot_20261116_return/receipt.json',
                           sha256='6b00895f113776c811cf7885d02db8fc31a6a92ace9ab50191f24b83a86f7da7',
                           key='observer_modules_sha256')
E0_REFERENCE = dict(
    case_id='PRECAL_E0', job_id='366423', t0_step=1121000,
    files={'in.mixer': '8b588b24117ab77bf72d93662237268b401f714df8515d62ef7b964d01c6e718',
           'deck_meta.json': '498b941c898ea963ae50d931dc1fb71e164f6b5082436f661d1a474ea8ae80d3',
           'log.liggghts': '26ec53c72a7c647de6769845962481161554cc7b98e9c853b3c5f205e34d956c',
           'post/mix_1121000.liggghts': 'e30390648d2f2d6add0d972e0efe6d880d1341cd807ba99af0b506149c4d3cea'},
    source=dict(path='docs/data/mixer_e0_pilot_20261116_return/case_inventory.json',
                sha256='14a86fb2a02b55cbba6f5d2f50ea66a6641a5105cd0d10268679a723a0f2b3d2'),
    qualification_accepted=False, open_finding='MXE0-02')
N0_RECEIPT = dict(path='docs/reviews/nonrint_go_returns_20261120/n0/observation_receipt.json',
                  sha256='04e7526e70dc767e0787525f5230aefadea26dcc1063aea64d19dd6b4906f980',
                  case_id='PRECAL_N0', job_id='367547', n0_t0_step=1121184, e0_t0_step=1121000,
                  bin1_steps=dict(first=4418784, last=7683408, spacing=32976, count=100))
CELLS_PIN = dict(path='docs/reviews/mixer_precal_map_draft_evidence_20261104/proposed_cells.tsv',
                 sha256='19d04a93f362d4a8d62f46c1f392bd7712694023b53efb62d8c0b182d610c511')
CELLS_COLUMNS = ('proposal_id', 'phase', 'role', 'pair', 'bo_code_proposed', 'rho_uncoated_proposed',
                 'gamma_AM_over_SE_proposed', 'gamma_wall_over_SE_proposed', 'seed_proposed',
                 'revolutions_proposed', 'NP_proposed', 'density_generation_proposed', 'status')
READOUT_POINTERS = {
    'R1_B1': dict(path='docs/reviews/mixer_b1_pair_return_20261122/readback.json',
                  sha256='8bf55ecd594a82bf916db9d5a8ec0a38e240167397ae6494d98cd8cbb5d7454a',
                  jobs={'U': '368139', 'C': '368316'}),
    'R1_B2': dict(path='docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json',
                  sha256='a352e873f55a3b1f2e7904a12dbbcb3eaf87ca36fa71b98748a1e6d2b0b8d032',
                  jobs={'U': '368758', 'C': '369734'}),
}
#: 받는 런 자산 = 11-09 후보 (candidate_assets) 바이트 = 오늘 생성기 재생성과 같은 바이트 (G2)
ASSET_SOURCE = 'docs/reviews/mixer_inactive_preparation_20261109/candidate/candidate_assets'
RUN_ASSETS = {
    'PRECAL_R1_B3_U': {'in.mixer': 'caa3cda3179602a16215295ac170737124919e42d43aa58ad5a31670c7576745',
                       'deck_meta.json': 'd0135c16fd7372c0d5e7a9ad56d198cd097434cba6a0da24c88561c8eb1ed5fd'},
    'PRECAL_R1_B3_C': {'in.mixer': '26bf0b8c9f90225be813025650678b8e16697cbab415981201e07f1259431d62',
                       'deck_meta.json': '755215549c0288d9c2770bcd313fd388b8111733d139c8c6025fbcf9da32777c'},
}
#: 11-06 준비 원본 메타 — 오늘 validate_case 가 거부한다 (generator_sha256 줄만 다름 · G2) → 이름 붙여 거부
ASSETS_1106_META = {
    'PRECAL_R1_B3_U': 'e9eb1bae83b1ff3e6a2b0385181b588ad8ff95737d12ed094a18122346c39791',
    'PRECAL_R1_B3_C': 'aa0e32f6c239044577ab0700e21fb36c2c3e4748f4ce195e1900b69e351385c3',
}
POINTER_PAIRS = ('R1_B1', 'R1_B2')
OBSERVE_PAIRS = ('R1_B3',)

# ───────────────────────── 판독 항목 ─────────────────────────
S1_KEYS = ('se_frac_in_clusters', 'largest_frac', 'mean_size_number')
S2_KEYS = ('se_attached_any_frac', 'se_attached_frac_AM_P', 'se_attached_frac_AM_S', 'se_per_am_AM_P',
           'se_per_am_AM_S')
GROUPS = (('main', ('se_frac_in_clusters', 'se_attached_any_frac')),
          ('split', ('se_attached_frac_AM_P', 'se_attached_frac_AM_S', 'se_per_am_AM_P', 'se_per_am_AM_S')),
          ('auxiliary', ('largest_frac', 'mean_size_number')))
NONE_ALLOWED = ('se_per_am_AM_P', 'se_per_am_AM_S')     # 그 상 AM 0 개 = 0/0 → None (판독기 규약)
GRIDS = ([16, 16, 4], [12, 12, 3], [8, 8, 2])
NO_READER = ('lacey_theoretical_denominator', 'am_free_surface_coverage', 'wall_contact',
             'persistent_attachment', 'flight_state')
NOTES = [
    '개발 자료 · 등록 전 · 실행 승인 아님 (registered = null · execution_authorized = false)',
    '값 = 기존 관측기 (mixer_precal_observe) 의 bin1 평균 · t0 — 이 도구는 다시 계산하지 않고 옮겨 적는다',
    'C − U · U − N0 = 기술 값 · 범주 · 문턱 · 시드 불확도 없음 (지도 시드 한 개)',
    '반올림 범위 = 덤프 좌표 · 반경 자릿수가 만드는 접촉 판정 폭 (lo ⊆ 등록 ⊆ hi) 의 bin1 평균 · '
    '차이의 범위 = [a.lo − b.hi, a.hi − b.lo] — 시드 불확도 아님',
    'bin1 프레임 SD 는 싣지 않는다 (등록 초안 v2 §4 · 11-04 L59 — 시간 프레임 SD 를 시드 불확도로 쓰지 않는다)',
    'M = (S0 − S) / (S0 − SR) 기존 정의 · 기준 = 자기 t0 와 E0 (job 366423) t0 · 이론 Lacey 분모 아님 · '
    'M 의 반올림 범위 판독기 없음',
    'R1_B1 · R1_B2 값은 다시 계산하지 않는다 — 기존 판독 파일을 가리킨다 (pointer)',
    'B2 · B2S* · MIXER_B2_* 이름과 B2 계열 시드는 받지 않는다',
]

_MAP_NAME = re.compile(r'PRECAL_R([1-3])_B([1-3])_([UC])')
_PAIR_NAME = re.compile(r'R([1-3])_B([1-3])')
_B2_NAME = re.compile(r'(?:MIXER_B2|B2S|B2(?:[_\-.UC]|$))', re.IGNORECASE)
_ABS_PATH = re.compile(r'(?<![\w<>])/[^\s\'",;)\]}]+')


class MapRefused(Exception):
    """거부 — code (기계용) + message (사람용).  str = 'code: message'."""

    def __init__(self, code, message):
        super().__init__('%s: %s' % (code, message))
        self.code = code
        self.message = message


# ───────────────────────── 작은 도구 ─────────────────────────
def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _stamp(st):
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_mode


def _read_plain(path):
    """보통 파일만 (심볼릭 링크 · 폴더 · 장치 거부) · 읽는 동안 바뀌면 거부."""
    p = Path(path)
    first = os.lstat(p)
    if not stat.S_ISREG(first.st_mode):
        raise ValueError('not a plain file')
    raw = p.read_bytes()
    if _stamp(first) != _stamp(os.lstat(p)):
        raise ValueError('changed during read')
    return raw


def _plain_dir(path):
    try:
        st = os.lstat(Path(path))
    except OSError:
        return False
    return stat.S_ISDIR(st.st_mode) and not stat.S_ISLNK(st.st_mode)


def _read_under(base, rel):
    """base 아래 rel (예: post/mix_1121000.liggghts) — 중간 폴더도 링크면 거부."""
    cur = Path(base)
    parts = Path(rel).parts
    if not parts or any(x in ('', '.', '..') for x in parts) or Path(rel).is_absolute():
        raise ValueError('bad relative path')
    for part in parts[:-1]:
        cur = cur / part
        if not _plain_dir(cur):
            raise ValueError('intermediate folder is not a plain directory')
    return _read_plain(cur / parts[-1])


def _strict_json(raw):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise ValueError('duplicate key ' + repr(k))
            out[k] = v
        return out

    def bad_constant(name):
        raise ValueError('non-standard constant ' + name)
    text = raw.decode('utf-8') if isinstance(raw, (bytes, bytearray)) else raw
    return json.loads(text, object_pairs_hook=pairs, parse_constant=bad_constant)


def _resolve(path):
    p = Path(path)
    return p if p.is_absolute() else REPO / p


def _display(path):
    """출력용 경로 — 리포 안이면 상대 경로 · 밖이면 '<repo 밖>/이름' (절대 경로를 싣지 않는다)."""
    p = Path(path)
    try:
        return p.absolute().relative_to(REPO.absolute()).as_posix()
    except ValueError:
        pass
    try:
        return p.resolve().relative_to(REPO).as_posix()
    except (ValueError, OSError):
        return '<repo 밖>/' + p.name


def _num(v):
    return type(v) in (int, float) and math.isfinite(v)


def _is_b2_name(name):
    return isinstance(name, str) and _B2_NAME.match(name.strip()) is not None


def _scrub(text, labels):
    s = str(text)
    for prefix, tag in labels:
        if prefix and prefix != '/':
            s = s.replace(prefix, tag)
    return _ABS_PATH.sub('<path>', s)


def _labels(dirs):
    out = []
    for d, tag in dirs:
        if d is None:
            continue
        p = Path(d)
        forms = {str(p.absolute())}
        try:
            forms.add(os.path.realpath(p))
        except OSError:
            pass
        out.extend((f, tag) for f in forms)
    out.append((str(REPO), '<repo>'))
    out.sort(key=lambda x: -len(x[0]))
    return out


def _helper(name):
    """시드 검사용 기존 모듈 (make_mixer_deck · mixer_deck_diff) — 이 도구 옆 scripts/ 에서."""
    if str(HERE) not in sys.path:
        sys.path.insert(0, str(HERE))
    return importlib.import_module(name)


def _helper_sha(name):
    try:
        return _sha(_read_plain(HERE / (name + '.py')))
    except (OSError, ValueError):
        return None


# ───────────────────────── 고정값 묶음 ─────────────────────────
def default_pins():
    """판독이 기대는 고정값 전부 (경로는 리포 상대 · 시험은 경로만 바꿔 끼운다)."""
    return copy.deepcopy(dict(
        observer=APPROVED_OBSERVER_SHA256,
        e0_files=E0_REFERENCE['files'],
        n0=dict(path=N0_RECEIPT['path'], sha256=N0_RECEIPT['sha256']),
        cells=dict(CELLS_PIN),
        readouts=READOUT_POINTERS,
        assets=RUN_ASSETS,
        assets_1106_meta=ASSETS_1106_META,
    ))


def _float_or_none(text):
    return None if text == '' else float(text)


def load_cells(pins=None):
    """고정 칸 표 (proposed_cells.tsv · sha256 고정) → {proposal_id: 칸}."""
    pins = default_pins() if pins is None else pins
    path = _resolve(pins['cells']['path'])
    try:
        raw = _read_plain(path)
    except (OSError, ValueError):
        raise MapRefused('cells_pin', '칸 표를 읽을 수 없다: ' + _display(path))
    if _sha(raw) != pins['cells']['sha256']:
        raise MapRefused('cells_pin', '칸 표 sha256 이 고정값과 다르다: ' + _display(path))
    lines = raw.decode('utf-8').splitlines()
    if not lines or tuple(lines[0].split('\t')) != CELLS_COLUMNS:
        raise MapRefused('cells_pin', '칸 표 머리 줄이 다르다')
    cells = {}
    try:
        for line in lines[1:]:
            f = line.split('\t')
            if len(f) != len(CELLS_COLUMNS):
                raise ValueError('column count')
            r = dict(zip(CELLS_COLUMNS, f))
            if r['proposal_id'] in cells:
                raise ValueError('duplicate ' + r['proposal_id'])
            cells[r['proposal_id']] = dict(
                phase=r['phase'], role=r['role'], pair=r['pair'] or None,
                bo_code=_float_or_none(r['bo_code_proposed']),
                rho_uncoated=_float_or_none(r['rho_uncoated_proposed']),
                gamma_AM_over_SE=_float_or_none(r['gamma_AM_over_SE_proposed']),
                gamma_wall_over_SE=_float_or_none(r['gamma_wall_over_SE_proposed']),
                seed=int(r['seed_proposed']), revolutions=int(r['revolutions_proposed']),
                NP=int(r['NP_proposed']), density_generation=r['density_generation_proposed'],
                status=r['status'])
    except ValueError as exc:
        raise MapRefused('cells_pin', '칸 표를 풀 수 없다: ' + str(exc))
    if len(cells) != 20:
        raise MapRefused('cells_pin', '칸 표 행 수 %d ≠ 20' % len(cells))
    return cells


# ───────────────────────── G4 — 묶기 ─────────────────────────
def bind(name, pins=None):
    """지도 팔 이름 → 칸.  R1_B3 만 'observe' · 나머지는 이름 붙은 거부."""
    if type(name) is not str:
        raise MapRefused('name_invalid', '팔 이름은 문자열이어야 한다')
    if _is_b2_name(name):
        raise MapRefused('name_b2', 'B2 · B2S* · MIXER_B2_* 는 지도 팔이 아니다 (B2 판독은 따로 있다)')
    m = _MAP_NAME.fullmatch(name)
    if m is None:
        raise MapRefused('name_invalid', '이름 꼴 PRECAL_R<1-3>_B<1-3>_<U|C> 가 아니다')
    cells = load_cells(pins)
    pair = 'R%s_B%s' % (m.group(1), m.group(2))
    cell = cells.get(name)
    if cell is None or cell['pair'] != pair or cell['role'] != m.group(3):
        raise MapRefused('cells_pin', '칸 표에 이 팔이 없다')
    if pair in POINTER_PAIRS:
        raise MapRefused('cell_pointer', pair + ' 값은 다시 계산하지 않는다 — 기존 판독 파일 (pointer) 을 본다')
    if pair not in OBSERVE_PAIRS:
        raise MapRefused('cell_no_recipe', pair + ' = 준비 도구에 레시피 없음 (첫 여덟 밖 · G2 넓히기 전)')
    return dict(mode='observe', pair=pair, arm=m.group(3), case_id=name, cell=dict(cell),
                recipe='mixer_precal_prepare first eight · validate_case (관측기 안)')


def pointer(pair, pins=None):
    """R1_B1 · R1_B2 — 판독 파일 경로 · sha256 · 잡만 (파일을 해시만 하고 풀지 않는다)."""
    pins = default_pins() if pins is None else pins
    if pair not in POINTER_PAIRS:
        raise MapRefused('pointer_pair', 'pointer 는 R1_B1 · R1_B2 만')
    pin = pins['readouts'][pair]
    path = _resolve(pin['path'])
    out = dict(header=list(HEADER), status='POINTER', codes=[], pair=pair,
               readout=dict(path=_display(path), sha256=pin['sha256'], jobs=dict(pin['jobs'])),
               note='값을 다시 계산하지 않는다 · 이 파일이 그 짝의 판독이다')
    try:
        got = _sha(_read_plain(path))
    except (OSError, ValueError):
        got = None
    if got != pin['sha256']:
        out.update(status='TECH', codes=['pointer_pin'])
        out['readout']['observed_sha256'] = got
    return out


# ───────────────────────── G4 — 관측기 ─────────────────────────
def load_observer(directory, pins=None):
    """9 모듈 바이트 = 고정값일 때만 관측기를 읽는다 (그 바이트를 그대로 컴파일 · .pyc 안 씀)."""
    pins = dict(APPROVED_OBSERVER_SHA256 if pins is None else pins)
    if set(pins) != set(OBSERVER_MODULES):
        raise MapRefused('observer_pin', '고정값 목록은 관측기 9 모듈이어야 한다 (빠짐 %s · 더함 %s)'
                         % (sorted(set(OBSERVER_MODULES) - set(pins)), sorted(set(pins) - set(OBSERVER_MODULES))))
    d = Path(directory)
    if not _plain_dir(d):
        raise MapRefused('observer_pin', '관측기 폴더는 심볼릭 링크가 아닌 폴더여야 한다')
    raws, bad = {}, []
    for name in OBSERVER_MODULES:
        try:
            raw = _read_plain(d / (name + '.py'))
        except (OSError, ValueError):
            bad.append(name + ' (없음 · 링크 · 보통 파일 아님)')
            continue
        if _sha(raw) != pins[name]:
            bad.append('%s (sha256 %s… ≠ 고정 %s…)' % (name, _sha(raw)[:12], pins[name][:12]))
        raws[name] = raw
    if bad:
        raise MapRefused('observer_pin', '관측기 모듈이 E0 영수증 고정값과 다르다: ' + '; '.join(bad))
    path = (d / 'mixer_precal_observe.py').absolute()
    module = types.ModuleType('mixer_precal_observe_pinned')
    module.__file__ = str(path)
    try:
        code = compile(raws['mixer_precal_observe'], str(path), 'exec', dont_inherit=True,
                       optimize=sys.flags.optimize)
        exec(code, module.__dict__)
    except (Exception, SystemExit) as exc:
        raise MapRefused('observer_boot', '관측기를 읽다 멈췄다: ' + type(exc).__name__)
    boot = module.__dict__.get('_BOOT_ERROR', 'missing _BOOT_ERROR')
    if boot is not None:
        raise MapRefused('observer_boot', '관측기 부트스트랩 실패: ' + _scrub(boot, _labels([(d, '<observer>')])))
    if module.__dict__.get('_BOUND_DIGESTS') != pins:
        raise MapRefused('observer_bound', '관측기가 묶은 모듈 sha256 이 고정값과 다르다')
    return module


def _check_observer_object(obs, pins):
    want = pins['observer']
    if set(want) != set(OBSERVER_MODULES):
        raise MapRefused('observer_pin', '고정값 목록은 관측기 9 모듈이어야 한다')
    if getattr(obs, '_BOOT_ERROR', 'missing') is not None:
        raise MapRefused('observer_boot', '관측기 부트스트랩 실패')
    if getattr(obs, '_BOUND_DIGESTS', None) != want:
        raise MapRefused('observer_bound', '관측기가 묶은 모듈 sha256 이 고정값과 다르다')
    if not callable(getattr(obs, 'analyse_run', None)):
        raise MapRefused('observer_boot', '관측기에 analyse_run 이 없다')


# ───────────────────────── G4 — 기준 (E0 · N0) ─────────────────────────
def _check_e0(reference_dir, pins):
    if reference_dir is None or not _plain_dir(reference_dir):
        raise MapRefused('e0_pin', 'E0 기준 폴더가 없거나 심볼릭 링크다')
    want = pins['e0_files']
    if set(want) != set(E0_REFERENCE['files']):
        raise MapRefused('e0_pin', 'E0 고정 파일 목록이 다르다')
    bad = []
    for rel, digest in want.items():
        try:
            raw = _read_under(reference_dir, rel)
        except (OSError, ValueError):
            bad.append(rel + ' (없음 · 링크 · 보통 파일 아님)')
            continue
        if _sha(raw) != digest:
            bad.append(rel + ' (sha256 다름)')
    if bad:
        raise MapRefused('e0_pin', 'E0 (job %s) 파일이 고정값과 다르다: %s' % (E0_REFERENCE['job_id'], '; '.join(bad)))
    return dict(want)


def _triple_ok(item, keys):
    vals = [item[k] for k in keys]
    return all(_num(v) for v in vals) and vals[1] <= vals[0] <= vals[2]


def load_n0(pins=None):
    """N0 영수증 (job 367547) — sha256 고정 + 꼴 (단계 · bin1 · 8 항목 · 세 격자 M)."""
    pins = default_pins() if pins is None else pins
    path = _resolve(pins['n0']['path'])
    try:
        raw = _read_plain(path)
    except (OSError, ValueError):
        raise MapRefused('n0_pin', 'N0 영수증을 읽을 수 없다: ' + _display(path))
    if _sha(raw) != pins['n0']['sha256']:
        raise MapRefused('n0_pin', 'N0 영수증 sha256 이 고정값과 다르다: ' + _display(path))
    problems = []
    try:
        d = _strict_json(raw)
        for key in ('case_id', 'job_id', 'n0_t0_step', 'e0_t0_step', 'bin1_steps'):
            if d[key] != N0_RECEIPT[key] or type(d[key]) is not type(N0_RECEIPT[key]):
                problems.append(key)
        if d['status'] != 'OK' or d['development_only'] is not True:
            problems.append('status')
        b = d['bin1_steps']
        if len(range(b['first'], b['last'] + 1, b['spacing'])) != b['count']:
            problems.append('bin1_steps.count')
        if set(d['contact']) != set(S1_KEYS + S2_KEYS):
            problems.append('contact keys')
        contact = {}
        for k in S1_KEYS + S2_KEYS:
            item = d['contact'].get(k)
            if not (isinstance(item, dict) and _triple_ok(item, ('t0', 't0_lo', 't0_hi'))
                    and _triple_ok(item, ('bin1_mean', 'bin1_mean_lo', 'bin1_mean_hi'))):
                problems.append('contact.' + k)
                continue
            contact[k] = {f: item[f] for f in ('t0', 't0_lo', 't0_hi', 'bin1_mean', 'bin1_mean_lo', 'bin1_mean_hi')}
        grids = []
        if [g['grid'] for g in d['grids']] != list(GRIDS):
            problems.append('grids')
        else:
            for g in d['grids']:
                if not all(_num(g[f]) for f in ('M', 's0', 'sr')):
                    problems.append('grids.%r' % (g['grid'],))
                grids.append(dict(grid=list(g['grid']), M_mean=g['M'], S0=g['s0'], SR=g['sr']))
    except (ValueError, KeyError, TypeError, AttributeError, UnicodeDecodeError) as exc:
        raise MapRefused('n0_shape', 'N0 영수증 꼴이 다르다: ' + type(exc).__name__)
    if problems:
        raise MapRefused('n0_shape', 'N0 영수증 꼴이 다르다: ' + ', '.join(problems))
    return dict(path=_display(path), sha256=pins['n0']['sha256'], case_id=d['case_id'], job_id=d['job_id'],
                n0_t0_step=d['n0_t0_step'], e0_t0_step=d['e0_t0_step'], bin1=dict(d['bin1_steps']),
                contact=contact, grids=grids)


# ───────────────────────── G7 — 시드 ─────────────────────────
def _derived(seed):
    """층상 덱의 둘째 insert 시드 (make_mixer_deck.deck: seedB = _next_prime(seed + 2))."""
    return _helper('make_mixer_deck')._next_prime(seed + 2)


def _b2_streams():
    return frozenset(B2_FAMILY_SEEDS) | frozenset(_derived(s) for s in B2_FAMILY_SEEDS)


def check_map_seed(deck_text, meta):
    """지도 런 시드 검사 — deck_meta seed (int 정확히) + 덱 insert 시드 (주석 무시 · 생성기와 같은 파서)."""
    if not isinstance(meta, dict) or 'seed' not in meta:
        raise MapRefused('seed_meta', 'deck_meta 에 seed 가 없다')
    ms = meta['seed']
    if type(ms) is not int:
        raise MapRefused('seed_meta', 'deck_meta seed 가 정수가 아니다 (%s)' % type(ms).__name__)
    if ms in B2_FAMILY_SEEDS:
        raise MapRefused('seed_b2', 'deck_meta seed %d = B2 계열 시드' % ms)
    if ms != MAP_SEED:
        raise MapRefused('seed_meta', 'deck_meta seed %d ≠ 지도 시드 %d' % (ms, MAP_SEED))
    if type(deck_text) is not str:
        raise MapRefused('seed_deck', '덱 글이 문자열이 아니다')
    sig = _helper('mixer_deck_diff').seed_signature(deck_text)
    b2 = _b2_streams()
    for fid, style, value in sig:
        if type(value) is int and value in b2:
            raise MapRefused('seed_b2', '%s (%s) 시드 %d = B2 계열 흐름' % (fid, style, value))
    ins = [(fid, value) for fid, style, value in sig if style.startswith('insert/')]
    if len(ins) not in (1, 2):
        raise MapRefused('seed_deck', 'insert 명령 수 %d (1 = 균일 · 2 = 층상 만)' % len(ins))
    got = [value for _, value in ins]
    want = [MAP_SEED] if len(ins) == 1 else [MAP_SEED, _derived(MAP_SEED)]
    if any(type(v) is not int for v in got) or got != want:
        raise MapRefused('seed_deck', 'insert 시드 %r ≠ 기대 %r' % (got, want))
    return dict(status='OK', meta_seed=ms, insert_seeds=got,
                signature=[[fid, style, value] for fid, style, value in sig],
                helpers_sha256={n: _helper_sha(n) for n in ('mixer_deck_diff', 'make_mixer_deck', 'make_mixer_resume')})


def check_map_manifest(entries):
    """지도 런 목록 [{name, seed}] — 이름 (지도 18 칸 + PRECAL_N0 · PRECAL_E0) · 중복 · 시드 하나."""
    if not isinstance(entries, list):
        raise MapRefused('manifest_type', '목록 (list) 이어야 한다')
    if not entries:
        raise MapRefused('manifest_empty', '빈 목록')
    allowed = {'PRECAL_R%d_B%d_%s' % (r, b, a) for r in (1, 2, 3) for b in (1, 2, 3) for a in ARMS}
    allowed |= {'PRECAL_N0', 'PRECAL_E0'}
    seen, seeds = [], set()
    for i, e in enumerate(entries):
        if not isinstance(e, dict) or set(e) != {'name', 'seed'}:
            raise MapRefused('manifest_type', '%d 번째 항목은 {name, seed} 여야 한다' % i)
        name, seed = e['name'], e['seed']
        if _is_b2_name(name):
            raise MapRefused('manifest_name', '%d 번째 이름이 B2 계열이다' % i)
        if type(name) is not str or name not in allowed:
            raise MapRefused('manifest_name', '%d 번째 이름이 지도 팔 이름이 아니다' % i)
        if name in seen:
            raise MapRefused('manifest_duplicate', '이름 중복: ' + name)
        seen.append(name)
        if type(seed) is not int:
            raise MapRefused('manifest_seed', '%s 시드가 정수가 아니다' % name)
        if seed in B2_FAMILY_SEEDS:
            raise MapRefused('manifest_seed', '%s 시드 %d = B2 계열 시드' % (name, seed))
        if seed != MAP_SEED:
            raise MapRefused('manifest_seed', '%s 시드 %d ≠ 지도 시드 %d' % (name, seed, MAP_SEED))
        seeds.add(seed)
    return dict(status='OK', entries=len(entries), seed_set=sorted(seeds), names=seen,
                missing=sorted(allowed - set(seen)))


def check_confirmation_seeds(seeds):
    """확인 시드 후보 — 금지 6 개 · 그 둘째 흐름 · 후보끼리 흐름 겹침 · 소수 (insert/pack 조건)."""
    if not isinstance(seeds, (list, tuple)):
        raise MapRefused('confirm_type', '시드 목록 (list) 이어야 한다')
    if not seeds:
        raise MapRefused('confirm_empty', '빈 목록')
    gen = _helper('make_mixer_deck')
    for s in seeds:
        if type(s) is not int or s <= 0 or s > gen.INSERT_SEED_MAX:
            raise MapRefused('confirm_type', '시드는 1 … 2^31−1 정수여야 한다: %r' % (s,))
    if len(set(seeds)) != len(seeds):
        raise MapRefused('confirm_duplicate', '같은 시드가 두 번')
    hit = sorted(set(seeds) & FORBIDDEN_CONFIRMATION_SEEDS)
    if hit:
        raise MapRefused('confirm_forbidden', '이미 쓴 시드 (지도 · 9 월 개발 · B2 계열): %s' % hit)
    for s in seeds:
        if not gen._is_prime(s):
            raise MapRefused('confirm_prime', '%d 은 소수가 아니다 (insert/pack 시드는 소수여야 한다)' % s)
    forbidden_streams = {}
    for f in sorted(FORBIDDEN_CONFIRMATION_SEEDS):
        for v in (f, gen._next_prime(f + 2)):
            forbidden_streams.setdefault(v, f)
    own = {}
    for s in seeds:
        streams = (s, gen._next_prime(s + 2))
        for v in streams:
            if v in forbidden_streams:
                raise MapRefused('confirm_derived', '%d 의 삽입 흐름 %d 가 금지 시드 %d 의 흐름과 같다'
                                 % (s, v, forbidden_streams[v]))
            if v in own and own[v] != s:
                raise MapRefused('confirm_derived', '%d 와 %d 의 삽입 흐름 %d 가 겹친다' % (own[v], s, v))
        for v in streams:
            own[v] = s
    return dict(status='OK', seeds=list(seeds),
                insert_streams={str(s): [s, gen._next_prime(s + 2)] for s in seeds},
                forbidden=sorted(FORBIDDEN_CONFIRMATION_SEEDS))


# ───────────────────────── G4 — 판독 ─────────────────────────
def _precheck_arm(arm, case_id, run_dir, pins):
    """관측기 부르기 전 — 폴더 · 이름 · 시드 · 자산 고정값.  (codes, reasons, hashes)"""
    codes, reasons, hashes = [], [], {}

    def bad(code, msg):
        if code not in codes:
            codes.append(code)
        reasons.append(msg)
    d = Path(run_dir)
    if not _plain_dir(d):
        bad('run_dir', '%s 런 폴더가 없거나 심볼릭 링크다' % arm)
        return codes, reasons, hashes
    if _is_b2_name(d.absolute().name):
        bad('name_b2', '%s 런 폴더 이름이 B2 계열이다' % arm)
    raws = {}
    for f in ('in.mixer', 'deck_meta.json'):
        try:
            raws[f] = _read_plain(d / f)
            hashes[f] = _sha(raws[f])
        except (OSError, ValueError):
            bad('run_files', '%s %s 가 없거나 보통 파일이 아니다' % (arm, f))
    try:
        hashes['log.liggghts'] = _sha(_read_plain(d / 'log.liggghts'))
    except (OSError, ValueError):
        hashes['log.liggghts'] = None
    if len(raws) != 2:
        return codes, reasons, hashes
    try:
        text = raws['in.mixer'].decode('utf-8')
    except UnicodeDecodeError:
        text = None
    try:
        meta = _strict_json(raws['deck_meta.json'])
    except (ValueError, UnicodeDecodeError):
        meta = None
    try:
        check_map_seed(text, meta)
    except MapRefused as exc:
        bad(exc.code, '%s %s' % (arm, exc.message))
    want = pins['assets'].get(case_id)
    if want is None:
        bad('asset_pin', '%s 고정 자산이 없다' % arm)
    elif (hashes['in.mixer'], hashes['deck_meta.json']) != (want['in.mixer'], want['deck_meta.json']):
        old = pins['assets_1106_meta'].get(case_id)
        other = pins['assets'].get(case_id[:-1] + ('C' if arm == 'U' else 'U'), {})
        if hashes['in.mixer'] == want['in.mixer'] and hashes['deck_meta.json'] == old:
            bad('asset_1106_meta', '%s deck_meta = 11-06 준비 원본 (generator_sha256 줄만 다름 · 오늘 '
                                   'validate_case 거부) — 11-09 후보 메타를 쓴다' % arm)
        elif other and (hashes['in.mixer'], hashes['deck_meta.json']) == (other.get('in.mixer'),
                                                                            other.get('deck_meta.json')):
            bad('asset_pin', '%s 자리에 다른 팔 자산이 있다 (U · C 바뀜)' % arm)
        else:
            bad('asset_pin', '%s in.mixer · deck_meta.json sha256 이 고정 자산과 다르다' % arm)
    return codes, reasons, hashes


def _arm_values(res, bad):
    """관측기 결과 → 8 항목 (t0 · t0 범위 · bin1 평균 · bin1 범위).  값 · 순서 검사."""
    contact = res['contact']
    t0, b = contact['t0'], contact['bin']
    mean = b['mean']
    out = {}
    for k in S1_KEYS + S2_KEYS:
        src = 's1_se_clusters' if k in S1_KEYS else 's2_am_se_attach'
        item = dict(t0=t0[src][k], t0_lo=t0['resolution']['lo'][k], t0_hi=t0['resolution']['hi'][k],
                    bin1_mean=mean[k], bin1_mean_lo=mean['lo.' + k], bin1_mean_hi=mean['hi.' + k])
        for trio in (('t0', 't0_lo', 't0_hi'), ('bin1_mean', 'bin1_mean_lo', 'bin1_mean_hi')):
            vals = [item[f] for f in trio]
            if k in NONE_ALLOWED and all(v is None for v in vals):
                continue
            if not all(_num(v) for v in vals):
                bad('value', '%s %s 가 유한 실수가 아니다' % (k, trio[0]))
                continue
            if not vals[1] <= vals[0] <= vals[2]:
                bad('range_order', '%s %s: lo ≤ 값 ≤ hi 가 아니다' % (k, trio[0]))
        out[k] = item
    return out


def _arm_grids(res, bad):
    grids = res['mixing']['grids']
    if [g['grid'] for g in grids] != list(GRIDS):
        bad('observer_output', '격자 셋이 [16,16,4] · [12,12,3] · [8,8,2] 가 아니다')
        return None
    out = []
    for g in grids:
        if g['status'] != 'OK':
            bad('observer_output', '격자 %r 상태 %r' % (g['grid'], g['status']))
        vals = dict(M_mean=g['M_mean'], S0=g['S0'], SR=g['SR'])
        if not all(_num(v) for v in vals.values()):
            bad('value', '격자 %r M · S0 · SR 가 유한 실수가 아니다' % (g['grid'],))
        out.append(dict(grid=list(g['grid']), **vals))
    return out


def _arm_provenance(prov, run_dir, reference_dir):
    run_abs, ref_abs = Path(run_dir).absolute(), Path(reference_dir).absolute()
    out = {}
    ms = prov.get('module_sha256')
    if isinstance(ms, dict):
        out['module_sha256'] = {str(n): (v.get('sha256') if isinstance(v, dict) else None) for n, v in ms.items()}
    inputs = {}
    for k, v in (prov.get('input_sha256') or {}).items():
        p = Path(k)
        for base, tag in ((run_abs, 'run'), (ref_abs, 'e0')):
            try:
                inputs[tag + '/' + p.relative_to(base).as_posix()] = v
                break
            except ValueError:
                continue
        else:
            inputs['<기타>/' + p.name] = v
    out['inputs'] = dict(sorted(inputs.items()))
    frames = prov.get('frames') or []
    try:
        lines = ''.join('%d %s\n' % (f['step'], f['sha256']) for f in frames)
        out['frames'] = dict(count=len(frames), first_step=frames[0]['step'] if frames else None,
                             last_step=frames[-1]['step'] if frames else None,
                             step_sha256_list_digest=_sha(lines.encode('ascii')))
    except (KeyError, TypeError, ValueError, UnicodeEncodeError):
        out['frames'] = None
    return out


def _check_result(res, arm, case_id, cell, run_dir, reference_dir, pins, plan, pre_hashes, labels):
    """관측기 결과 대조 → (상태, codes, reasons, 값, 격자, 출처)."""
    codes, reasons = [], []

    def bad(code, msg):
        if code not in codes:
            codes.append(code)
        reasons.append(msg)
    if type(res) is not dict:
        bad('observer_output', '관측기 결과가 dict 가 아니다')
        return 'TECH', codes, reasons, None, None, None
    if (res.get('schema') != SCHEMA or res.get('case_id') != case_id or res.get('registered') is not None
            or res.get('execution_authorized') is not False or res.get('status') not in ('OK', 'TECH', 'UNDEFINED')
            or type(res.get('provenance')) is not dict):
        bad('observer_output', '관측기 결과 머리 (schema · case_id · registered · 상태) 가 다르다')
        return 'TECH', codes, reasons, None, None, None
    prov, status = res['provenance'], res['status']
    try:
        got = {n: v['sha256'] for n, v in prov['module_sha256'].items()}
    except (KeyError, TypeError, AttributeError):
        got = None
    if got != pins['observer']:
        bad('module_digest', '결과의 관측기 모듈 sha256 이 고정값과 다르다')
    run_abs, ref_abs = Path(run_dir).absolute(), Path(reference_dir).absolute()
    expected = {str(run_abs / f): pre_hashes.get(f) for f in ('in.mixer', 'deck_meta.json', 'log.liggghts')}
    expected.update({str(ref_abs / rel): digest for rel, digest in pins['e0_files'].items()})
    inp = prov.get('input_sha256')
    if type(inp) is not dict:
        bad('observer_output', '결과에 input_sha256 이 없다')
    else:
        for path, digest in expected.items():
            label = ('run/' if path.startswith(str(run_abs) + os.sep) else 'e0/') + Path(path).name
            if path in inp:
                if digest is None or inp[path] != digest:
                    bad('input_digest', '%s %s sha256 이 이 도구가 읽은 값 · 고정값과 다르다' % (arm, label))
            elif status == 'OK':
                bad('input_digest', '%s %s 가 관측기 입력 목록에 없다' % (arm, label))
    for f in ('in.mixer', 'deck_meta.json', 'log.liggghts'):
        try:
            now = _sha(_read_plain(Path(run_dir) / f))
        except (OSError, ValueError):
            now = None
        if now != pre_hashes.get(f):
            bad('input_digest', '%s %s 가 판독 동안 바뀌었다' % (arm, f))
    prov_out = _arm_provenance(prov, run_dir, reference_dir)
    if status != 'OK':
        bad('observer_status', '관측기 상태 ' + status)
        reasons.extend(_scrub(r, labels) for r in (res.get('reasons') or []))
        return status, codes, reasons, None, None, prov_out
    values = grids = None
    try:
        B, R = prov['binding'], prov['reference_binding']
        if not (B['case_id'] == case_id and B['role'] == arm and type(B['seed']) is int and B['seed'] == MAP_SEED
                and type(B['revolutions']) is int and B['revolutions'] == cell['revolutions']
                and B['np_proposed'] == cell['NP'] and B['density_generation'] == cell['density_generation']):
            bad('binding', '%s 관측기 묶음 (case · role · seed · revolutions · NP · 밀도 세대) 이 칸과 다르다' % arm)
        if not (R['case_id'] == E0_REFERENCE['case_id'] and R['role'] == 'E0' and type(R['seed']) is int
                and R['seed'] == MAP_SEED and R['revolutions'] == 0
                and R['density_generation'] == cell['density_generation']):
            bad('binding', '%s 기준 묶음이 E0 (seed %d · 회전 0) 와 다르다' % (arm, MAP_SEED))
        t0_step, bin_steps = plan
        contact = res['contact']
        if not (contact['t0']['step'] == t0_step and contact['bin']['status'] == 'OK'
                and contact['bin']['n'] == len(bin_steps) and contact['bin']['steps'] == bin_steps
                and [f['step'] for f in prov['frames']] == [t0_step] + bin_steps):
            bad('frame_plan', '%s 프레임 계획이 N0 창 (t0 %d · bin1 %d 장) 과 다르다' % (arm, t0_step, len(bin_steps)))
        rf = prov['reference_frames']
        e0_key = 'post/mix_%d.liggghts' % E0_REFERENCE['t0_step']
        if not (len(rf) == 1 and rf[0]['step'] == E0_REFERENCE['t0_step']
                and rf[0]['sha256'] == pins['e0_files'][e0_key]):
            bad('reference_frame', '%s 기준 프레임이 E0 t0 (step %d · 고정 sha256) 가 아니다' % (arm, E0_REFERENCE['t0_step']))
        values = _arm_values(res, bad)
        grids = _arm_grids(res, bad)
    except (KeyError, TypeError, AttributeError, IndexError) as exc:
        bad('observer_output', '%s 관측기 결과 구조가 다르다 (%s)' % (arm, type(exc).__name__))
    if codes:
        return 'TECH', codes, reasons, None, None, prov_out
    return 'OK', codes, reasons, values, grids, prov_out


def _cell_out(cell):
    keys = ('bo_code', 'rho_uncoated', 'gamma_AM_over_SE', 'gamma_wall_over_SE', 'seed', 'revolutions', 'NP',
            'density_generation', 'status')
    return {k: cell[k] for k in keys}


def _diff(a, b):
    """a − b (bin1 평균) + 반올림 범위 [a.lo − b.hi, a.hi − b.lo] · 한쪽이라도 없으면 None."""
    if a is None or b is None:
        return None
    fields = ('bin1_mean', 'bin1_mean_lo', 'bin1_mean_hi')
    if any(not _num(x[f]) for x in (a, b) for f in fields):
        return None
    return dict(bin1_mean=a['bin1_mean'] - b['bin1_mean'],
                rounding_range=[a['bin1_mean_lo'] - b['bin1_mean_hi'], a['bin1_mean_hi'] - b['bin1_mean_lo']])


def _sub(a, b):
    return a - b if _num(a) and _num(b) else None


def _new_output(pair):
    return dict(header=list(HEADER), status=None, codes=[], reasons=[], registered=None, execution_authorized=False,
                pair=pair, arms={arm: dict(status='NOT_READ', codes=[], reasons=[]) for arm in ARMS})


def _tail(out, pins):
    out['no_reader'] = {k: dict(status='판독기 없음', value=None) for k in NO_READER}
    out['notes'] = list(NOTES)
    out['provenance'] = dict(
        tool=TOOL_NAME, tool_sha256=_helper_sha('mixer_precal_map_readout'),
        cells=dict(path=_display(_resolve(pins['cells']['path'])), sha256=pins['cells']['sha256']),
        observer_pins=dict(path=OBSERVER_PIN_SOURCE['path'], sha256=OBSERVER_PIN_SOURCE['sha256'],
                           key=OBSERVER_PIN_SOURCE['key']),
        e0_inventory=dict(E0_REFERENCE['source']), asset_source=ASSET_SOURCE)
    return out


def read_pair(obs, pair, u_dir, c_dir, reference_dir, pins=None):
    """R1_B3 짝 판독 — 짝 단위 검사 (이름 · 칸 · 관측기 · E0 · N0) 를 모두 지난 뒤에만 관측기를 부른다."""
    pins = default_pins() if pins is None else pins
    out = _new_output(None)
    codes, reasons = out['codes'], out['reasons']

    def refuse(code, msg):
        if code not in codes:
            codes.append(code)
        reasons.append(msg)
    binds = None
    if type(pair) is not str:
        refuse('name_invalid', '짝 이름은 문자열이어야 한다')
    elif _is_b2_name(pair):
        refuse('name_b2', 'B2 · B2S* · MIXER_B2_* 는 지도 짝이 아니다')
    elif _PAIR_NAME.fullmatch(pair) is None:
        refuse('name_invalid', '짝 이름 꼴 R<1-3>_B<1-3> 이 아니다')
    else:
        out['pair'] = pair
        try:
            binds = {arm: bind('PRECAL_%s_%s' % (pair, arm), pins) for arm in ARMS}
        except MapRefused as exc:
            refuse(exc.code, exc.message)
            if exc.code == 'cell_pointer':
                out['pointer'] = pointer(pair, pins)
    if codes:
        out['status'] = 'REFUSED'
        return _tail(out, pins)
    for check in (lambda: _check_observer_object(obs, pins), lambda: _check_e0(reference_dir, pins)):
        try:
            check()
        except MapRefused as exc:
            refuse(exc.code, exc.message)
    n0 = None
    try:
        n0 = load_n0(pins)
    except MapRefused as exc:
        refuse(exc.code, exc.message)
    if codes:
        out['status'] = 'REFUSED'
        return _tail(out, pins)
    labels = _labels([(u_dir, '<U>'), (c_dir, '<C>'), (reference_dir, '<E0>')])
    b = n0['bin1']
    plan = (n0['n0_t0_step'], list(range(b['first'], b['last'] + 1, b['spacing'])))
    dirs = dict(U=u_dir, C=c_dir)
    same = (u_dir is not None and c_dir is not None and _plain_dir(u_dir) and _plain_dir(c_dir)
            and os.path.samefile(u_dir, c_dir))
    values, grids = {}, {}
    for arm in ARMS:
        case_id = binds[arm]['case_id']
        cell = binds[arm]['cell']
        blk = dict(status=None, codes=[], reasons=[], case_id=case_id, cell=_cell_out(cell), observer_status=None,
                   assets=None, provenance=None)
        out['arms'][arm] = blk
        values[arm] = grids[arm] = None
        if dirs[arm] is None:
            blk['status'] = 'NOT_PROVIDED'
            continue
        if same:
            blk.update(status='REFUSED', codes=['run_dir'], reasons=['U 와 C 가 같은 폴더다'])
            continue
        pcodes, preasons, hashes = _precheck_arm(arm, case_id, dirs[arm], pins)
        blk['assets'] = {f: hashes.get(f) for f in ('in.mixer', 'deck_meta.json', 'log.liggghts')}
        if pcodes:
            blk.update(status='REFUSED', codes=pcodes, reasons=preasons)
            continue
        try:
            res = obs.analyse_run(case_id, dirs[arm], reference_dir)
        except (Exception, SystemExit) as exc:
            blk.update(status='TECH', codes=['observer_output'], reasons=['관측기가 예외를 냈다: ' + type(exc).__name__])
            continue
        status, rcodes, rreasons, vals, grd, prov = _check_result(
            res, arm, case_id, cell, dirs[arm], reference_dir, pins, plan, hashes, labels)
        blk.update(status=status, codes=rcodes, reasons=rreasons, provenance=prov,
                   observer_status=res.get('status') if isinstance(res, dict) else None)
        values[arm], grids[arm] = vals, grd
    out['status'] = 'OK' if all(out['arms'][a]['status'] == 'OK' for a in ARMS) else 'INCOMPLETE'
    out['reference'] = dict(case_id=E0_REFERENCE['case_id'], job_id=E0_REFERENCE['job_id'],
                            t0_step=E0_REFERENCE['t0_step'], qualification_accepted=E0_REFERENCE['qualification_accepted'],
                            open_finding=E0_REFERENCE['open_finding'], files=dict(pins['e0_files']))
    out['n0'] = dict(case_id=n0['case_id'], job_id=n0['job_id'], path=n0['path'], sha256=n0['sha256'],
                     n0_t0_step=n0['n0_t0_step'], e0_t0_step=n0['e0_t0_step'])
    out['bin1'] = dict(n0['bin1'])
    ind = {}
    for group, keys in GROUPS:
        ind[group] = {}
        for k in keys:
            u = values['U'][k] if values['U'] else None
            c = values['C'][k] if values['C'] else None
            n = n0['contact'][k]
            ind[group][k] = dict(U=u, C=c, N0=n, C_minus_U=_diff(c, u), U_minus_N0=_diff(u, n))
    out['indicators'] = ind
    mm = []
    for i, g in enumerate(GRIDS):
        u = grids['U'][i] if grids['U'] else None
        c = grids['C'][i] if grids['C'] else None
        n = n0['grids'][i]
        mm.append(dict(grid=list(g),
                       U=None if u is None else dict(M_mean=u['M_mean'], S0=u['S0'], SR=u['SR']),
                       C=None if c is None else dict(M_mean=c['M_mean'], S0=c['S0'], SR=c['SR']),
                       N0=dict(M_mean=n['M_mean'], S0=n['S0'], SR=n['SR']),
                       C_minus_U=_sub(c['M_mean'], u['M_mean']) if (u and c) else None,
                       U_minus_N0=_sub(u['M_mean'], n['M_mean']) if u else None,
                       rounding_range=None, rounding_range_status='판독기 없음'))
    out['mixing_M'] = dict(
        denominator='팔마다 자기 t0 와 E0 (job %s · 균일 · 점착 0 · 회전 0 · 자격 미승인 · %s 열림) t0 의 칸 분산 · '
                    '이론 Lacey 분모 아님' % (E0_REFERENCE['job_id'], E0_REFERENCE['open_finding']),
        definition='M = (S0 − S) / (S0 − SR) · bin1 프레임 평균 · 기존 정의 그대로 (자르지 않음)',
        grids=mm)
    return _tail(out, pins)


# ───────────────────────── CLI ─────────────────────────
def _print_header():
    print(' '.join(HEADER))


def _dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1, allow_nan=False)


def _parse_seed_list(text):
    toks = text.split(',')
    out = []
    for t in toks:
        if re.fullmatch(r'[0-9]+', t) is None:
            raise MapRefused('confirm_type', '쉼표로 가른 ASCII 양의 정수만: %r' % (t,))
        out.append(int(t))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description='precal 지도 팔 묶기 · 판독 (개발 자료 · 판정 아님) + 시드 검사')
    sub = ap.add_subparsers(dest='cmd', required=True)
    r = sub.add_parser('read', help='R1_B3 짝 반환 판독 → --out JSON (화면에는 상태 · sha256 만)')
    r.add_argument('--pair', default='R1_B3')
    r.add_argument('--observer', required=True, help='관측기 9 모듈 폴더 (E0 영수증 고정값과 같아야 한다)')
    r.add_argument('--u')
    r.add_argument('--c')
    r.add_argument('--reference', required=True, help='E0 (job 366423) 반환 폴더')
    r.add_argument('--n0', help='N0 영수증 경로 (sha256 은 고정 · 경로만 바꾼다)')
    r.add_argument('--cells', help='칸 표 경로 (sha256 은 고정 · 경로만 바꾼다)')
    r.add_argument('--out', required=True)
    p = sub.add_parser('pointer', help='R1_B1 · R1_B2 판독 파일 가리키기')
    p.add_argument('--pair', required=True)
    o = sub.add_parser('check-observer', help='관측기 폴더 9 모듈 고정값 대조')
    o.add_argument('--observer', required=True)
    s = sub.add_parser('check-map-seed', help='런 폴더 (in.mixer · deck_meta.json) 의 시드 = 32452843 인가')
    s.add_argument('--run', required=True)
    m = sub.add_parser('check-manifest', help='지도 런 목록 시드 검사 (기본 = 고정 칸 표)')
    m.add_argument('--json', help='[{"name": …, "seed": …}] 파일')
    k = sub.add_parser('check-confirmation-seeds', help='확인 시드 후보 (쉼표로 가름) 검사')
    k.add_argument('seeds')
    a = ap.parse_args(argv)
    _print_header()
    try:
        if a.cmd == 'read':
            pins = default_pins()
            if a.n0:
                pins['n0']['path'] = str(Path(a.n0).absolute())
            if a.cells:
                pins['cells']['path'] = str(Path(a.cells).absolute())
            obs = load_observer(a.observer)
            res = read_pair(obs, a.pair, a.u, a.c, a.reference, pins=pins)
            raw = (_dump(res) + '\n').encode('utf-8')
            Path(a.out).write_bytes(raw)
            print('status=%s codes=%s' % (res['status'], ','.join(res['codes']) or '-'))
            for arm in ARMS:
                blk = res['arms'][arm]
                print('%s status=%s codes=%s' % (arm, blk['status'], ','.join(blk['codes']) or '-'))
            print('out_sha256=%s' % _sha(raw))
            return 0 if res['status'] == 'OK' else 2
        if a.cmd == 'pointer':
            res = pointer(a.pair)
            print(_dump(res))
            return 0 if res['status'] == 'POINTER' else 2
        if a.cmd == 'check-observer':
            mod = load_observer(a.observer)
            print(_dump(dict(status='OK', modules=dict(mod._BOUND_DIGESTS))))
            return 0
        if a.cmd == 'check-map-seed':
            d = Path(a.run)
            if not _plain_dir(d):
                raise MapRefused('run_dir', '런 폴더가 없거나 심볼릭 링크다')
            if _is_b2_name(d.absolute().name):
                raise MapRefused('name_b2', '런 폴더 이름이 B2 계열이다')
            try:
                text = _read_plain(d / 'in.mixer').decode('utf-8')
                meta = _strict_json(_read_plain(d / 'deck_meta.json'))
            except (OSError, ValueError, UnicodeDecodeError):
                raise MapRefused('run_files', 'in.mixer · deck_meta.json 을 읽을 수 없다')
            print(_dump(check_map_seed(text, meta)))
            return 0
        if a.cmd == 'check-manifest':
            if a.json:
                try:
                    entries = _strict_json(_read_plain(a.json))
                except (OSError, ValueError, UnicodeDecodeError):
                    raise MapRefused('manifest_type', '목록 파일을 읽을 수 없다')
            else:
                entries = [dict(name=n, seed=c['seed']) for n, c in load_cells().items()]
            print(_dump(check_map_manifest(entries)))
            return 0
        if a.cmd == 'check-confirmation-seeds':
            text = a.seeds.strip()
            if not text:
                raise MapRefused('confirm_empty', '빈 목록')
            print(_dump(check_confirmation_seeds(_parse_seed_list(text))))
            return 0
    except MapRefused as exc:
        print(_dump(dict(status='REFUSED', code=exc.code, reason=exc.message)))
        return 2
    return 2


if __name__ == '__main__':
    sys.exit(main())
