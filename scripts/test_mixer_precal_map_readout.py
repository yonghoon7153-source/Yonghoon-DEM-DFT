"""Synthetic contracts for the precal map arm binding and readout (G4) and the seed checks (G7).

DEVELOPMENT_DATA_ONLY.  No simulator run, no map data: frames are tiny synthetic clouds read by the
real contact reader, the observer is a fake object (or the real nine pinned files on a run folder
that has no frames, which must stay TECH), the E0 reference and the N0 receipt are synthetic files.
Committed preparation assets (11-09 candidate decks) are used as deck/meta bytes only.
"""
import copy
import functools
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
TOOL = HERE / 'mixer_precal_map_readout.py'
CAND = REPO / 'docs/reviews/mixer_inactive_preparation_20261109/candidate/candidate_assets'
PLANNED_1106 = REPO / 'docs/reviews/mixer_first8_launch_preparation_20261106/planned_assets'
APPROVED_RESUME_COMMIT = '974181de3'
OBS_NAMES = ('mixer_precal_observe', 'mixer_precal_prepare', 'mixer_contact_reader',
             'measure_mixing_index', 'measure_bed_aspect', 'make_mixer_deck',
             'mixer_deck_readback', 'mixer_deck_diff', 'make_mixer_resume')
MAIN = ('se_frac_in_clusters', 'se_attached_any_frac')
SPLIT = ('se_attached_frac_AM_P', 'se_attached_frac_AM_S', 'se_per_am_AM_P', 'se_per_am_AM_S')
AUX = ('largest_frac', 'mean_size_number')
ALL_KEYS = MAIN + SPLIT + AUX
T0 = 1121184
BIN = list(range(4418784, 7683408 + 1, 32976))
E0_T0 = 1121000
FAKE_PINS = {n: hashlib.sha256(('fake-' + n).encode()).hexdigest() for n in OBS_NAMES}
FORBIDDEN_WORDS = ('practical', 'direction', 'paired', 'interval', 'threshold', 'significan',
                   'p_value', 'verdict', '%p')


@functools.lru_cache(maxsize=None)
def _load_tool():
    spec = importlib.util.spec_from_file_location('mixer_precal_map_readout_under_test', TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def M():
    return _load_tool()


@functools.lru_cache(maxsize=None)
def _reader():
    sys.path.insert(0, str(HERE))
    spec = importlib.util.spec_from_file_location('mixer_contact_reader_for_test', HERE / 'mixer_contact_reader.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def sha_file(p):
    return sha(Path(p).read_bytes())


# ───────────────────────── synthetic observer output ─────────────────────────
PM = {'phases': {'AM_P': {'type': 1, 'radius_m': 0.001}, 'AM_S': {'type': 2, 'radius_m': 0.0005},
                 'SE': {'type': 3, 'radius_m': 0.0001}}}


def _frame(seed, se_box):
    rng = np.random.default_rng(seed)
    n = 40
    t = np.array([1, 1, 2, 2, 2] + [3] * (n - 5), float)
    rad = np.where(t == 1, 0.001, np.where(t == 2, 0.0005, 0.0001))
    P = rng.uniform(0, 0.004, (n, 3))
    P[t == 3] = rng.uniform(0, se_box, (int((t == 3).sum()), 3))
    return dict(id=np.arange(1, n + 1, dtype=float), type=t, x=P[:, 0], y=P[:, 1], z=P[:, 2], radius=rad)


@functools.lru_cache(maxsize=None)
def _rows(se_box):
    r = _reader()
    rows = [dict(step=int(s), **r.frame_quantities(_frame(i, se_box), PM))
            for i, s in enumerate([T0] + BIN)]
    return rows


def contact_block(se_box=0.0012):
    """t0 row and bin summary made by the REAL contact reader on synthetic frames."""
    r = _reader()
    rows = copy.deepcopy(_rows(se_box))
    return dict(t0=rows[0], bin=r.bin_summary(rows[1:], BIN), observable_label='synthetic',
                attachment_definition='synthetic', attachment_note='synthetic')


def grids_block(base):
    out = []
    for i, g in enumerate(([16, 16, 4], [12, 12, 3], [8, 8, 2])):
        out.append(dict(grid=g, n_min=20, axis='x', r_container=0.5, status='OK', S0=0.18 + i / 100,
                        SR=0.06 - i / 100, M_mean=base + i / 50, M_sd=0.05, frames=[], qc={},
                        sd_note='frame SD only'))
    return dict(grids=out, denominator='own t0 and qualified uniform zero-cohesion E0 t0; not theoretical Lacey')


def fake_result(case_id, run_dir, reference_dir, se_box=0.0012, m_base=0.80, digests=None):
    run = Path(run_dir).absolute()
    ref = Path(reference_dir).absolute()
    inputs = {str(run / f): sha_file(run / f) for f in ('in.mixer', 'deck_meta.json', 'log.liggghts')}
    for f in ('in.mixer', 'deck_meta.json', 'log.liggghts', 'post/mix_%d.liggghts' % E0_T0):
        inputs[str(ref / f)] = sha_file(ref / f)
    digests = FAKE_PINS if digests is None else digests
    role = case_id.rsplit('_', 1)[-1]
    prov = dict(
        module_sha256={n: dict(path='/observer/' + n + '.py', sha256=d) for n, d in digests.items()},
        source_binding='synthetic',
        binding=dict(case_id=case_id, role=role, seed=32452843, revolutions=2, np_proposed=20,
                     density_generation='lab20261014', n_planned=40),
        reference_binding=dict(case_id='PRECAL_E0', role='E0', seed=32452843, revolutions=0,
                               density_generation='lab20261014'),
        frames=[dict(step=s, path=str(run / 'post' / ('mix_%d.liggghts' % s)), sha256=sha(b'%d' % s))
                for s in [T0] + BIN],
        reference_frames=[dict(step=E0_T0, path=str(ref / 'post' / ('mix_%d.liggghts' % E0_T0)),
                               sha256=sha_file(ref / 'post' / ('mix_%d.liggghts' % E0_T0)))],
        input_sha256=inputs, frame_listing_snapshot={}, optional_presence_snapshot={})
    return dict(schema='mixer_precal_observe/1', case_id=case_id, status='OK', reasons=[], registered=None,
                execution_authorized=False, contact=contact_block(se_box), mixing=grids_block(m_base),
                counts=dict(planned_total=40), reference_counts=dict(planned_total=40), provenance=prov,
                limitations=['synthetic'])


class FakeObs:
    def __init__(self, fn=None, digests=None, boot=None):
        self._BOOT_ERROR = boot
        self._BOUND_DIGESTS = dict(FAKE_PINS if digests is None else digests)
        self.calls = []
        self.fn = fn or (lambda c, r, e: fake_result(c, r, e))

    def analyse_run(self, case_id, run_dir, reference_dir=None):
        self.calls.append((case_id, run_dir, reference_dir))
        return self.fn(case_id, run_dir, reference_dir)


def synthetic_n0():
    contact = {}
    for i, k in enumerate(ALL_KEYS):
        v = 0.3 + i / 40
        contact[k] = dict(t0=v + 0.2, t0_lo=v + 0.19, t0_hi=v + 0.21, bin1_mean=v, bin1_sd=0.05,
                          bin1_mean_lo=v - 0.003, bin1_mean_hi=v + 0.004)
    grids = [dict(grid=g, s0=0.18, sr=0.06, M=0.85 + i / 100, M_sd=0.05)
             for i, g in enumerate(([16, 16, 4], [12, 12, 3], [8, 8, 2]))]
    return dict(case_id='PRECAL_N0', job_id='367547', status='OK', development_only=True,
                n0_t0_step=T0, e0_t0_step=E0_T0,
                bin1_steps=dict(first=BIN[0], last=BIN[-1], spacing=32976, count=len(BIN)),
                contact=contact, grids=grids)


class Fixture:
    """Temporary U/C run folders (candidate deck/meta bytes), a synthetic E0 reference and N0 receipt."""

    def __init__(self, td, pair='R1_B3'):
        self.td = Path(td)
        self.dirs = {}
        for arm in ('U', 'C'):
            d = self.td / ('run_' + arm)
            d.mkdir()
            for f in ('in.mixer', 'deck_meta.json'):
                shutil.copyfile(CAND / ('PRECAL_%s_%s' % (pair, arm)) / f, d / f)
            (d / 'log.liggghts').write_bytes(b'synthetic log ' + arm.encode() + b'\n')
            self.dirs[arm] = d
        self.e0 = self.td / 'e0'
        (self.e0 / 'post').mkdir(parents=True)
        files = {'in.mixer': b'synthetic e0 deck\n', 'deck_meta.json': b'{"synthetic": true}\n',
                 'log.liggghts': b'synthetic e0 log\n', 'post/mix_%d.liggghts' % E0_T0: b'synthetic e0 t0\n'}
        for k, v in files.items():
            (self.e0 / k).write_bytes(v)
        self.n0_path = self.td / 'n0_receipt.json'
        self.n0_path.write_text(json.dumps(synthetic_n0()), encoding='utf-8')
        pins = M().default_pins()
        pins['observer'] = dict(FAKE_PINS)
        pins['e0_files'] = {k: sha(v) for k, v in files.items()}
        pins['n0'] = dict(path=str(self.n0_path), sha256=sha_file(self.n0_path))
        self.pins = pins

    def rewrite_n0(self, mutate):
        d = json.loads(self.n0_path.read_text(encoding='utf-8'))
        mutate(d)
        self.n0_path.write_text(json.dumps(d), encoding='utf-8')
        self.pins['n0']['sha256'] = sha_file(self.n0_path)


def walk(obj, path=()):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield ('key', path + (k,), k)
            yield from walk(v, path + (k,))
    elif isinstance(obj, (list, tuple)):
        for i, v in enumerate(obj):
            yield from walk(v, path + (i,))
    else:
        yield ('value', path, obj)


class Base(unittest.TestCase):
    def setUp(self):
        self._td = tempfile.TemporaryDirectory(prefix='mapread_')
        self.td = Path(self._td.name)

    def tearDown(self):
        self._td.cleanup()

    def fixture(self, pair='R1_B3'):
        return Fixture(self.td, pair)

    def read(self, fx, obs=None, u=True, c=True, pair='R1_B3'):
        obs = obs or FakeObs()
        out = M().read_pair(obs, pair, fx.dirs['U'] if u else None, fx.dirs['C'] if c else None,
                            fx.e0, pins=fx.pins)
        return obs, out


# ═════════════════════════════════ G4 — binding ═════════════════════════════════
class Binding(Base):
    def test_01_eighteen_cells_and_modes(self):
        m = M()
        seen = 0
        for r in (1, 2, 3):
            for b in (1, 2, 3):
                for arm in ('U', 'C'):
                    name = 'PRECAL_R%d_B%d_%s' % (r, b, arm)
                    if r == 1 and b == 3:
                        got = m.bind(name)
                        self.assertEqual(got['mode'], 'observe')
                        self.assertEqual((got['pair'], got['arm'], got['case_id']), ('R1_B3', arm, name))
                        self.assertEqual(got['cell']['seed'], 32452843)
                        self.assertEqual(got['cell']['bo_code'], 212.44)
                    elif r == 1:
                        with self.assertRaises(m.MapRefused) as cm:
                            m.bind(name)
                        self.assertEqual(cm.exception.code, 'cell_pointer')
                    else:
                        with self.assertRaises(m.MapRefused) as cm:
                            m.bind(name)
                        self.assertEqual(cm.exception.code, 'cell_no_recipe')
                    seen += 1
        self.assertEqual(seen, 18)

    def test_02_cell_values_come_from_pinned_table(self):
        m = M()
        c = m.load_cells()
        self.assertEqual(len(c), 20)
        self.assertEqual(c['PRECAL_R1_B3_U']['gamma_AM_over_SE'], 0.1)
        self.assertEqual(c['PRECAL_R1_B3_C']['gamma_AM_over_SE'], 1.0)
        self.assertEqual(c['PRECAL_R2_B3_U']['gamma_wall_over_SE'], 0.00896)
        self.assertEqual(c['PRECAL_R3_B1_U']['rho_uncoated'], 0.5)

    def test_03_tampered_cell_table_refused(self):
        m = M()
        src = REPO / m.default_pins()['cells']['path']
        bad = self.td / 'cells.tsv'
        bad.write_bytes(src.read_bytes().replace(b'212.44\t0.1\t0.1', b'212.44\t0.1\t0.2', 1))
        pins = m.default_pins()
        pins['cells'] = dict(path=str(bad), sha256=m.default_pins()['cells']['sha256'])
        with self.assertRaises(m.MapRefused) as cm:
            m.load_cells(pins)
        self.assertEqual(cm.exception.code, 'cells_pin')

    def test_04_b2_family_names_refused(self):
        m = M()
        for name in ('B2', 'b2', 'B2S2U', 'B2S3C', 'b2s4u', 'MIXER_B2_15485863_U', 'mixer_b2_seed_u', 'B2S'):
            with self.subTest(name=name), self.assertRaises(m.MapRefused) as cm:
                m.bind(name)
            self.assertEqual(cm.exception.code, 'name_b2')

    def test_05_malformed_names_refused(self):
        m = M()
        bad = ('PRECAL_R4_B1_U', 'PRECAL_R1_B4_U', 'PRECAL_R1_B1_X', 'PRECAL_R1_B1_U ', ' PRECAL_R1_B1_U',
               'PRECAL_R1_B1_U\n', 'precal_r1_b1_u', 'PRECAL_R\uff11_B1_U', 'PRECAL_R1_B1_U\u200b',
               'PRECAL_N0', 'PRECAL_E0', '', 'PRECAL_R1_B3', 'R1_B3_U')
        for name in bad:
            with self.subTest(name=name), self.assertRaises(m.MapRefused) as cm:
                m.bind(name)
            self.assertEqual(cm.exception.code, 'name_invalid')
        for name in (None, b'PRECAL_R1_B3_U', 13, ['PRECAL_R1_B3_U']):
            with self.subTest(name=name), self.assertRaises(m.MapRefused) as cm:
                m.bind(name)
            self.assertEqual(cm.exception.code, 'name_invalid')

    def test_06_pair_names(self):
        m = M()
        fx = self.fixture()
        for pair, code in (('B2', 'name_b2'), ('B2S2', 'name_b2'), ('MIXER_B2_X', 'name_b2'),
                           ('R1_B3 ', 'name_invalid'), ('R4_B1', 'name_invalid'), ('PRECAL_R1_B3', 'name_invalid')):
            obs = FakeObs()
            out = m.read_pair(obs, pair, fx.dirs['U'], fx.dirs['C'], fx.e0, pins=fx.pins)
            with self.subTest(pair=pair):
                self.assertEqual(out['status'], 'REFUSED')
                self.assertIn(code, out['codes'])
                self.assertEqual(obs.calls, [])


# ═════════════════════════════════ G4 — observer pins ═════════════════════════════════
FAKE_OBSERVER_SOURCE = '''import hashlib
from pathlib import Path
_here = Path(__file__).absolute().parent
Path(%(marker)r).write_text('imported')
_NAMES = %(names)r
_BOOT_ERROR = %(boot)r
_BOUND_DIGESTS = {n: hashlib.sha256((_here / (n + '.py')).read_bytes()).hexdigest() for n in _NAMES}
%(override)s
def analyse_run(case_id, run_dir, reference_dir=None):
    return {}
'''


class ObserverPins(Base):
    def make_dir(self, boot=None, override=''):
        d = self.td / 'obs'
        d.mkdir()
        marker = self.td / 'imported.marker'
        src = FAKE_OBSERVER_SOURCE % dict(marker=str(marker), names=OBS_NAMES, boot=boot, override=override)
        (d / 'mixer_precal_observe.py').write_text(src, encoding='utf-8')
        for n in OBS_NAMES[1:]:
            (d / (n + '.py')).write_text('# synthetic dependency %s\n' % n, encoding='utf-8')
        pins = {n: sha_file(d / (n + '.py')) for n in OBS_NAMES}
        return d, pins, marker

    def test_01_matching_pins_load(self):
        m = M()
        d, pins, marker = self.make_dir()
        obs = m.load_observer(d, pins)
        self.assertTrue(marker.exists())
        self.assertEqual(obs._BOUND_DIGESTS, pins)

    def test_02_mismatch_refused_before_import(self):
        m = M()
        d, pins, marker = self.make_dir()
        (d / 'make_mixer_resume.py').write_text('# changed\n', encoding='utf-8')
        with self.assertRaises(m.MapRefused) as cm:
            m.load_observer(d, pins)
        self.assertEqual(cm.exception.code, 'observer_pin')
        self.assertFalse(marker.exists())

    def test_03_missing_or_symlinked_file_refused(self):
        m = M()
        d, pins, marker = self.make_dir()
        (d / 'mixer_deck_diff.py').unlink()
        with self.assertRaises(m.MapRefused) as cm:
            m.load_observer(d, pins)
        self.assertEqual(cm.exception.code, 'observer_pin')
        shutil.rmtree(d)
        d, pins, marker = self.make_dir()
        real = self.td / 'real_dep.py'
        shutil.copyfile(d / 'mixer_deck_diff.py', real)
        (d / 'mixer_deck_diff.py').unlink()
        os.symlink(real, d / 'mixer_deck_diff.py')
        with self.assertRaises(m.MapRefused) as cm:
            m.load_observer(d, pins)
        self.assertEqual(cm.exception.code, 'observer_pin')
        self.assertFalse(marker.exists())

    def test_04_symlinked_directory_refused(self):
        m = M()
        d, pins, marker = self.make_dir()
        link = self.td / 'obs_link'
        os.symlink(d, link)
        with self.assertRaises(m.MapRefused) as cm:
            m.load_observer(link, pins)
        self.assertEqual(cm.exception.code, 'observer_pin')

    def test_05_boot_error_refused(self):
        m = M()
        d, pins, marker = self.make_dir(boot='synthetic bootstrap failure')
        with self.assertRaises(m.MapRefused) as cm:
            m.load_observer(d, pins)
        self.assertEqual(cm.exception.code, 'observer_boot')

    def test_06_bound_digests_mismatch_refused(self):
        m = M()
        d, pins, marker = self.make_dir(override="_BOUND_DIGESTS = {n: '0' * 64 for n in _NAMES}")
        with self.assertRaises(m.MapRefused) as cm:
            m.load_observer(d, pins)
        self.assertEqual(cm.exception.code, 'observer_bound')

    def test_07_pin_set_must_be_the_nine_modules(self):
        m = M()
        d, pins, marker = self.make_dir()
        short = dict(pins)
        short.pop('make_mixer_resume')
        with self.assertRaises(m.MapRefused) as cm:
            m.load_observer(d, short)
        self.assertEqual(cm.exception.code, 'observer_pin')
        self.assertFalse(marker.exists())

    def test_08_approved_pins_equal_e0_receipt(self):
        m = M()
        src = m.OBSERVER_PIN_SOURCE
        raw = (REPO / src['path']).read_bytes()
        self.assertEqual(sha(raw), src['sha256'])
        self.assertEqual(json.loads(raw)[src['key']], m.APPROVED_OBSERVER_SHA256)
        self.assertEqual(set(m.APPROVED_OBSERVER_SHA256), set(OBS_NAMES))
        self.assertEqual(m.APPROVED_OBSERVER_SHA256['mixer_precal_observe'],
                         'bb2f322987fa6eb2e49159e6cc1447f5264036fc9cd84b3f4d59a60ffbc63710')

    def test_09_e0_and_n0_pins_equal_committed_records(self):
        m = M()
        e0 = m.E0_REFERENCE
        raw = (REPO / e0['source']['path']).read_bytes()
        self.assertEqual(sha(raw), e0['source']['sha256'])
        inv = {f['path']: f['sha256'] for f in json.loads(raw)['files']}
        for k, v in e0['files'].items():
            self.assertEqual(inv[k], v)
        self.assertEqual(set(e0['files']), {'in.mixer', 'deck_meta.json', 'log.liggghts',
                                            'post/mix_1121000.liggghts'})
        self.assertEqual((e0['job_id'], e0['t0_step'], e0['qualification_accepted']), ('366423', 1121000, False))
        n0 = m.N0_RECEIPT
        self.assertEqual(sha_file(REPO / n0['path']), n0['sha256'])
        rec = json.loads((REPO / n0['path']).read_text(encoding='utf-8'))
        self.assertEqual((rec['job_id'], rec['n0_t0_step'], rec['e0_t0_step']), ('367547', T0, E0_T0))
        self.assertEqual(sorted(rec['contact']), sorted(ALL_KEYS))

    def test_11_committed_n0_receipt_passes_shape(self):
        """(green 단계에서 더함) the committed N0 receipt (job 367547) passes the shape check used before any call."""
        n0 = M().load_n0()
        self.assertEqual((n0['job_id'], n0['n0_t0_step'], n0['e0_t0_step']), ('367547', T0, E0_T0))
        self.assertEqual(n0['bin1'], dict(first=BIN[0], last=BIN[-1], spacing=32976, count=100))
        self.assertEqual(sorted(n0['contact']), sorted(ALL_KEYS))
        self.assertEqual([g['grid'] for g in n0['grids']], [[16, 16, 4], [12, 12, 3], [8, 8, 2]])

    def test_10_today_scripts_folder_is_not_the_approved_set(self):
        """Today's scripts/make_mixer_resume.py was changed after the E0 receipt: the folder must be refused."""
        m = M()
        with self.assertRaises(m.MapRefused) as cm:
            m.load_observer(HERE)
        self.assertEqual(cm.exception.code, 'observer_pin')
        self.assertIn('make_mixer_resume', str(cm.exception))


# ═════════════════════════════════ G4 — readout ═════════════════════════════════
class Readout(Base):
    def test_01_header_and_ok_pair(self):
        fx = self.fixture()
        obs, out = self.read(fx)
        self.assertEqual(list(out)[0], 'header')
        self.assertEqual(out['header'], ['DEVELOPMENT_DATA_ONLY', 'PRECAL_MAP', 'NOT_A_VERDICT'])
        self.assertEqual(out['status'], 'OK')
        self.assertEqual([c[0] for c in obs.calls], ['PRECAL_R1_B3_U', 'PRECAL_R1_B3_C'])
        self.assertIsNone(out['registered'])
        self.assertIs(out['execution_authorized'], False)
        self.assertEqual(out['arms']['U']['status'], 'OK')
        self.assertEqual(out['arms']['C']['status'], 'OK')
        self.assertEqual(out['reference']['job_id'], '366423')
        self.assertIs(out['reference']['qualification_accepted'], False)
        self.assertEqual(out['n0']['job_id'], '367547')
        self.assertEqual(out['bin1'], dict(first=BIN[0], last=BIN[-1], spacing=32976, count=100))

    def test_02_values_are_the_observer_numbers(self):
        fx = self.fixture()
        obs, out = self.read(fx)
        cb = contact_block()
        for group, keys in (('main', MAIN), ('split', SPLIT), ('auxiliary', AUX)):
            self.assertEqual(sorted(out['indicators'][group]), sorted(keys))
            for k in keys:
                for arm in ('U', 'C'):
                    a = out['indicators'][group][k][arm]
                    self.assertEqual(a['bin1_mean'], cb['bin']['mean'][k])
                    self.assertEqual(a['bin1_mean_lo'], cb['bin']['mean']['lo.' + k])
                    self.assertEqual(a['bin1_mean_hi'], cb['bin']['mean']['hi.' + k])
                    src = 's1_se_clusters' if k in ('se_frac_in_clusters', 'largest_frac', 'mean_size_number') \
                        else 's2_am_se_attach'
                    self.assertEqual(a['t0'], cb['t0'][src][k])
                    self.assertEqual(a['t0_lo'], cb['t0']['resolution']['lo'][k])
                    self.assertEqual(a['t0_hi'], cb['t0']['resolution']['hi'][k])

    def test_03_differences_and_rounding_ranges(self):
        fx = self.fixture()

        def fn(case_id, run_dir, ref):
            res = fake_result(case_id, run_dir, ref)
            mean = res['contact']['bin']['mean']
            if case_id.endswith('_U'):
                mean['se_frac_in_clusters'], mean['lo.se_frac_in_clusters'], mean['hi.se_frac_in_clusters'] = 0.40, 0.39, 0.42
            else:
                mean['se_frac_in_clusters'], mean['lo.se_frac_in_clusters'], mean['hi.se_frac_in_clusters'] = 0.35, 0.33, 0.36
            return res
        obs, out = self.read(fx, FakeObs(fn))
        blk = out['indicators']['main']['se_frac_in_clusters']
        self.assertEqual(blk['C_minus_U']['bin1_mean'], 0.35 - 0.40)
        self.assertEqual(blk['C_minus_U']['rounding_range'], [0.33 - 0.42, 0.36 - 0.39])
        n0 = synthetic_n0()['contact']['se_frac_in_clusters']
        self.assertEqual(blk['N0']['bin1_mean'], n0['bin1_mean'])
        self.assertEqual(blk['U_minus_N0']['bin1_mean'], 0.40 - n0['bin1_mean'])
        self.assertEqual(blk['U_minus_N0']['rounding_range'],
                         [0.39 - n0['bin1_mean_hi'], 0.42 - n0['bin1_mean_lo']])
        self.assertEqual(sorted(blk), ['C', 'C_minus_U', 'N0', 'U', 'U_minus_N0'])

    def test_04_mixing_index_blocks(self):
        fx = self.fixture()

        def fn(case_id, run_dir, ref):
            return fake_result(case_id, run_dir, ref, m_base=0.70 if case_id.endswith('_U') else 0.90)
        obs, out = self.read(fx, FakeObs(fn))
        mm = out['mixing_M']
        self.assertIn('366423', mm['denominator'])
        self.assertEqual([g['grid'] for g in mm['grids']], [[16, 16, 4], [12, 12, 3], [8, 8, 2]])
        n0 = synthetic_n0()['grids']
        for i, g in enumerate(mm['grids']):
            u, c = 0.70 + i / 50, 0.90 + i / 50
            self.assertEqual(g['U']['M_mean'], u)
            self.assertEqual(g['C']['M_mean'], c)
            self.assertEqual(g['C_minus_U'], c - u)
            self.assertEqual(g['N0']['M_mean'], n0[i]['M'])
            self.assertEqual(g['U_minus_N0'], u - n0[i]['M'])
            self.assertIsNone(g['rounding_range'])
            self.assertEqual(g['rounding_range_status'], '판독기 없음')

    def test_05_no_reader_fields_stay_empty(self):
        fx = self.fixture()
        obs, out = self.read(fx)
        nr = out['no_reader']
        self.assertEqual(sorted(nr), sorted(['lacey_theoretical_denominator', 'am_free_surface_coverage',
                                             'wall_contact', 'persistent_attachment', 'flight_state']))
        for k, v in nr.items():
            self.assertEqual(v, dict(status='판독기 없음', value=None))

    def test_06_no_forbidden_words_or_frame_sd_in_output(self):
        fx = self.fixture()
        obs, out = self.read(fx)
        for kind, path, item in walk(out):
            if kind == 'value' and item == 'NOT_A_VERDICT' and path == ('header', 2):
                continue
            text = str(item).lower()
            for w in FORBIDDEN_WORDS:
                self.assertNotIn(w, text, msg='%s at %r' % (w, path))
            if kind == 'key':
                self.assertFalse(text.endswith('_sd') or text == 'sd', msg=repr(path))

    def test_07_tool_source_has_no_category_logic(self):
        src = TOOL.read_text(encoding='utf-8').lower()
        for w in ('practical', 'direction_only', 'paired', '4.30265', 'ttest', 'scipy.stats', 't_interval',
                  'two_direction', 'both_directions'):
            self.assertNotIn(w, src)

    def test_08_output_carries_no_absolute_path(self):
        fx = self.fixture()
        obs, out = self.read(fx)
        blob = json.dumps(out, ensure_ascii=False)
        self.assertNotIn(str(self.td), blob)
        self.assertNotIn('/observer/', blob)
        for kind, path, item in walk(out):
            if isinstance(item, str):
                self.assertFalse(item.startswith('/'), msg=repr(path))

    def test_09_single_arm(self):
        fx = self.fixture()
        obs, out = self.read(fx, c=False)
        self.assertEqual(out['arms']['C']['status'], 'NOT_PROVIDED')
        blk = out['indicators']['main']['se_attached_any_frac']
        self.assertIsNone(blk['C'])
        self.assertIsNone(blk['C_minus_U'])
        self.assertIsNotNone(blk['U_minus_N0'])
        self.assertNotEqual(out['status'], 'OK')

    def test_10_observer_tech_and_undefined_carry_no_values(self):
        fx = self.fixture()
        for status in ('TECH', 'UNDEFINED'):
            def fn(case_id, run_dir, ref, status=status):
                res = fake_result(case_id, run_dir, ref)
                if case_id.endswith('_C'):
                    res.update(status=status, reasons=['synthetic ' + status], contact=None, mixing=None)
                return res
            obs, out = self.read(fx, FakeObs(fn))
            with self.subTest(status=status):
                self.assertEqual(out['arms']['C']['status'], status)
                self.assertIn('observer_status', out['arms']['C']['codes'])
                self.assertEqual(out['arms']['U']['status'], 'OK')
                for group in out['indicators'].values():
                    for blk in group.values():
                        self.assertIsNone(blk['C'])
                        self.assertIsNone(blk['C_minus_U'])
                        self.assertIsNotNone(blk['U'])
                self.assertNotEqual(out['status'], 'OK')

    def test_11_none_auxiliary_value_passes_as_none(self):
        fx = self.fixture()

        def fn(case_id, run_dir, ref):
            res = fake_result(case_id, run_dir, ref)
            for side in ('', 'lo.', 'hi.'):
                res['contact']['bin']['mean'][side + 'se_per_am_AM_S'] = None
            return res
        obs, out = self.read(fx, FakeObs(fn))
        blk = out['indicators']['split']['se_per_am_AM_S']
        self.assertEqual(out['arms']['U']['status'], 'OK')
        self.assertIsNone(blk['U']['bin1_mean'])
        self.assertIsNone(blk['C_minus_U'])
        self.assertIsNone(blk['U_minus_N0'])

    def test_12_bad_values_are_tech(self):
        fx = self.fixture()
        for bad in (None, True, float('nan'), float('inf'), '0.5', [0.5]):
            def fn(case_id, run_dir, ref, bad=bad):
                res = fake_result(case_id, run_dir, ref)
                res['contact']['bin']['mean']['se_attached_any_frac'] = bad
                return res
            obs, out = self.read(fx, FakeObs(fn), c=False)
            with self.subTest(bad=bad):
                self.assertEqual(out['arms']['U']['status'], 'TECH')
                self.assertIn('value', out['arms']['U']['codes'])
                self.assertIsNone(out['indicators']['main']['se_attached_any_frac']['U'])

    def test_13_rounding_order_violation_is_tech(self):
        fx = self.fixture()
        for side, delta in (('lo.', +0.001), ('hi.', -0.001)):
            def fn(case_id, run_dir, ref, side=side, delta=delta):
                res = fake_result(case_id, run_dir, ref)
                mean = res['contact']['bin']['mean']
                mean[side + 'se_frac_in_clusters'] = mean['se_frac_in_clusters'] + delta
                return res
            obs, out = self.read(fx, FakeObs(fn), c=False)
            with self.subTest(side=side):
                self.assertEqual(out['arms']['U']['status'], 'TECH')
                self.assertIn('range_order', out['arms']['U']['codes'])

    def test_14_result_module_digests_must_equal_pins(self):
        fx = self.fixture()
        other = dict(FAKE_PINS, make_mixer_resume='1' * 64)

        def fn(case_id, run_dir, ref):
            return fake_result(case_id, run_dir, ref, digests=other)
        obs, out = self.read(fx, FakeObs(fn), c=False)
        self.assertEqual(out['arms']['U']['status'], 'TECH')
        self.assertIn('module_digest', out['arms']['U']['codes'])

    def test_15_observer_object_pins_checked_before_call(self):
        fx = self.fixture()
        for obs in (FakeObs(boot='synthetic'), FakeObs(digests=dict(FAKE_PINS, mixer_deck_diff='2' * 64))):
            out = M().read_pair(obs, 'R1_B3', fx.dirs['U'], fx.dirs['C'], fx.e0, pins=fx.pins)
            with self.subTest(boot=obs._BOOT_ERROR):
                self.assertEqual(out['status'], 'REFUSED')
                self.assertEqual(obs.calls, [])

    def test_16_binding_mismatch_is_tech(self):
        fx = self.fixture()
        for field, value in (('case_id', 'PRECAL_R1_B2_U'), ('seed', 49979687), ('role', 'C'), ('revolutions', 8)):
            def fn(case_id, run_dir, ref, field=field, value=value):
                res = fake_result(case_id, run_dir, ref)
                res['provenance']['binding'][field] = value
                return res
            obs, out = self.read(fx, FakeObs(fn), c=False)
            with self.subTest(field=field):
                self.assertEqual(out['arms']['U']['status'], 'TECH')
                self.assertIn('binding', out['arms']['U']['codes'])

    def test_17_input_digests_must_match_files_read(self):
        fx = self.fixture()

        def fn(case_id, run_dir, ref):
            res = fake_result(case_id, run_dir, ref)
            key = str(Path(run_dir).absolute() / 'in.mixer')
            res['provenance']['input_sha256'][key] = '3' * 64
            return res
        obs, out = self.read(fx, FakeObs(fn), c=False)
        self.assertEqual(out['arms']['U']['status'], 'TECH')
        self.assertIn('input_digest', out['arms']['U']['codes'])

    def test_18_reference_frame_must_be_e0_t0(self):
        fx = self.fixture()
        for mutate in (lambda f: f.update(step=1121184), lambda f: f.update(sha256='4' * 64)):
            def fn(case_id, run_dir, ref, mutate=mutate):
                res = fake_result(case_id, run_dir, ref)
                mutate(res['provenance']['reference_frames'][0])
                return res
            obs, out = self.read(fx, FakeObs(fn), c=False)
            self.assertEqual(out['arms']['U']['status'], 'TECH')
            self.assertIn('reference_frame', out['arms']['U']['codes'])

    def test_19_frame_plan_must_equal_n0_window(self):
        fx = self.fixture()
        cases = (lambda res: res['contact']['t0'].update(step=1121000),
                 lambda res: res['contact']['bin'].update(steps=BIN[:-1], n=99),
                 lambda res: res['contact']['bin'].update(steps=[s + 1 for s in BIN]))
        for i, mutate in enumerate(cases):
            def fn(case_id, run_dir, ref, mutate=mutate):
                res = fake_result(case_id, run_dir, ref)
                mutate(res)
                return res
            obs, out = self.read(fx, FakeObs(fn), c=False)
            with self.subTest(case=i):
                self.assertEqual(out['arms']['U']['status'], 'TECH')
                self.assertIn('frame_plan', out['arms']['U']['codes'])

    def test_20_grid_set_must_be_the_three_existing_grids(self):
        fx = self.fixture()

        def fn(case_id, run_dir, ref):
            res = fake_result(case_id, run_dir, ref)
            res['mixing']['grids'] = res['mixing']['grids'][:2]
            return res
        obs, out = self.read(fx, FakeObs(fn), c=False)
        self.assertEqual(out['arms']['U']['status'], 'TECH')
        self.assertIn('observer_output', out['arms']['U']['codes'])

    def test_21_e0_reference_pins_checked_before_call(self):
        fx = self.fixture()
        (fx.e0 / 'log.liggghts').write_bytes(b'changed\n')
        obs, out = self.read(fx)
        self.assertEqual(out['status'], 'REFUSED')
        self.assertIn('e0_pin', out['codes'])
        self.assertEqual(obs.calls, [])

    def test_22_n0_receipt_pin_and_shape(self):
        fx = self.fixture()
        fx.n0_path.write_bytes(fx.n0_path.read_bytes() + b' ')
        obs, out = self.read(fx)
        self.assertEqual(out['status'], 'REFUSED')
        self.assertIn('n0_pin', out['codes'])
        self.assertEqual(obs.calls, [])
        for mutate in (lambda d: d.update(job_id='368139'), lambda d: d['contact'].pop('largest_frac'),
                       lambda d: d['contact']['largest_frac'].update(bin1_mean=None),
                       lambda d: d['bin1_steps'].update(count=99), lambda d: d.update(n0_t0_step=1121000),
                       lambda d: d['grids'].pop()):
            fx2 = Fixture(tempfile.mkdtemp(dir=self.td))
            fx2.rewrite_n0(mutate)
            obs, out = self.read(fx2)
            with self.subTest(mutate=mutate):
                self.assertEqual(out['status'], 'REFUSED')
                self.assertIn('n0_shape', out['codes'])
                self.assertEqual(obs.calls, [])

    def test_23_run_assets_pinned_and_1106_meta_named(self):
        fx = self.fixture()
        shutil.copyfile(PLANNED_1106 / 'PRECAL_R1_B3_U' / 'deck_meta.json', fx.dirs['U'] / 'deck_meta.json')
        obs, out = self.read(fx)
        self.assertEqual(out['arms']['U']['status'], 'REFUSED')
        self.assertIn('asset_1106_meta', out['arms']['U']['codes'])
        self.assertEqual([c[0] for c in obs.calls], ['PRECAL_R1_B3_C'])
        fx2 = Fixture(tempfile.mkdtemp(dir=self.td))
        meta = json.loads((fx2.dirs['C'] / 'deck_meta.json').read_text(encoding='utf-8'))
        (fx2.dirs['C'] / 'deck_meta.json').write_text(json.dumps(meta, indent=1), encoding='utf-8')
        obs, out = self.read(fx2)
        self.assertEqual(out['arms']['C']['status'], 'REFUSED')
        self.assertIn('asset_pin', out['arms']['C']['codes'])

    def test_24_swapped_arm_folders_refused(self):
        fx = self.fixture()
        obs = FakeObs()
        out = M().read_pair(obs, 'R1_B3', fx.dirs['C'], fx.dirs['U'], fx.e0, pins=fx.pins)
        self.assertEqual(out['arms']['U']['status'], 'REFUSED')
        self.assertEqual(out['arms']['C']['status'], 'REFUSED')
        self.assertEqual(obs.calls, [])

    def test_25_run_folder_must_be_plain(self):
        fx = self.fixture()
        link = self.td / 'link_U'
        os.symlink(fx.dirs['U'], link)
        obs = FakeObs()
        out = M().read_pair(obs, 'R1_B3', link, None, fx.e0, pins=fx.pins)
        self.assertEqual(out['arms']['U']['status'], 'REFUSED')
        self.assertIn('run_dir', out['arms']['U']['codes'])
        out = M().read_pair(obs, 'R1_B3', self.td / 'missing', None, fx.e0, pins=fx.pins)
        self.assertIn('run_dir', out['arms']['U']['codes'])
        self.assertEqual(obs.calls, [])

    def test_26_seed_checked_before_call(self):
        fx = self.fixture()
        p = fx.dirs['U'] / 'deck_meta.json'
        meta = json.loads(p.read_text(encoding='utf-8'))
        meta['seed'] = 49979687
        p.write_text(json.dumps(meta), encoding='utf-8')
        obs, out = self.read(fx, c=False)
        self.assertEqual(out['arms']['U']['status'], 'REFUSED')
        self.assertTrue({'seed_meta', 'seed_b2'} & set(out['arms']['U']['codes']))
        self.assertEqual(obs.calls, [])

    def test_27_pointer_pairs_and_no_recompute(self):
        m = M()
        for pair, path, jobs in (('R1_B1', 'docs/reviews/mixer_b1_pair_return_20261122/readback.json',
                                  {'U': '368139', 'C': '368316'}),
                                 ('R1_B2', 'docs/reviews/mixer_b2_pair_return_20261124/b2_u_c_contacts.json',
                                  {'U': '368758', 'C': '369734'})):
            got = m.pointer(pair)
            with self.subTest(pair=pair):
                self.assertEqual(got['header'], ['DEVELOPMENT_DATA_ONLY', 'PRECAL_MAP', 'NOT_A_VERDICT'])
                self.assertEqual(got['status'], 'POINTER')
                self.assertEqual(got['readout']['path'], path)
                self.assertEqual(got['readout']['sha256'], sha_file(REPO / path))
                self.assertEqual(got['readout']['jobs'], jobs)
                self.assertNotIn('indicators', got)
        fx = self.fixture()
        obs = FakeObs()
        out = m.read_pair(obs, 'R1_B1', fx.dirs['U'], fx.dirs['C'], fx.e0, pins=fx.pins)
        self.assertEqual(out['status'], 'REFUSED')
        self.assertIn('cell_pointer', out['codes'])
        self.assertEqual(out['pointer']['readout']['path'], 'docs/reviews/mixer_b1_pair_return_20261122/readback.json')
        self.assertEqual(obs.calls, [])

    def test_28_pointer_file_change_detected(self):
        m = M()
        pins = m.default_pins()
        bad = self.td / 'readback.json'
        bad.write_bytes((REPO / pins['readouts']['R1_B1']['path']).read_bytes() + b'\n')
        pins['readouts']['R1_B1'] = dict(pins['readouts']['R1_B1'], path=str(bad))
        got = m.pointer('R1_B1', pins=pins)
        self.assertEqual(got['status'], 'TECH')
        self.assertIn('pointer_pin', got['codes'])
        self.assertNotIn(str(self.td), json.dumps(got))

    def test_29_rows_two_and_three_refused(self):
        fx = self.fixture()
        for pair in ('R2_B1', 'R3_B3'):
            obs = FakeObs()
            out = M().read_pair(obs, pair, fx.dirs['U'], fx.dirs['C'], fx.e0, pins=fx.pins)
            with self.subTest(pair=pair):
                self.assertEqual(out['status'], 'REFUSED')
                self.assertIn('cell_no_recipe', out['codes'])
                self.assertEqual(obs.calls, [])

    def test_30_observer_exception_is_tech_not_crash(self):
        fx = self.fixture()

        def fn(case_id, run_dir, ref):
            raise KeyError('synthetic')
        obs, out = self.read(fx, FakeObs(fn), c=False)
        self.assertEqual(out['arms']['U']['status'], 'TECH')
        self.assertIn('observer_output', out['arms']['U']['codes'])

    def test_31_b2_named_run_folder_refused(self):
        """A B2 return folder name is refused even if its deck bytes were swapped for map bytes."""
        fx = self.fixture()
        for folder in ('MIXER_B2_15485863_U', 'B2S2U', 'b2'):
            d = self.td / folder
            shutil.copytree(fx.dirs['U'], d)
            obs = FakeObs()
            out = M().read_pair(obs, 'R1_B3', d, None, fx.e0, pins=fx.pins)
            with self.subTest(folder=folder):
                self.assertEqual(out['arms']['U']['status'], 'REFUSED')
                self.assertIn('name_b2', out['arms']['U']['codes'])
                self.assertEqual(obs.calls, [])
            shutil.rmtree(d)

    def test_32_reasons_carry_no_absolute_path(self):
        """(green 단계에서 더함 · 돌연변이 생존 메움) observer reasons with absolute paths are scrubbed."""
        fx = self.fixture()

        def fn(case_id, run_dir, ref):
            res = fake_result(case_id, run_dir, ref)
            res.update(status='TECH', contact=None, mixing=None,
                       reasons=['input changed: %s' % (Path(run_dir).absolute() / 'in.mixer'),
                                'reference: %s' % (Path(ref).absolute() / 'log.liggghts'),
                                'bound source changed: /opt/elsewhere/observer/make_mixer_deck.py'])
            return res
        obs, out = self.read(fx, FakeObs(fn), c=False)
        reasons = out['arms']['U']['reasons']
        self.assertEqual(out['arms']['U']['status'], 'TECH')
        blob = json.dumps(out, ensure_ascii=False)
        self.assertNotIn(str(self.td), blob)
        self.assertNotIn('/opt/elsewhere', blob)
        self.assertTrue(any('<U>/in.mixer' in r for r in reasons), reasons)
        self.assertTrue(any('<E0>/log.liggghts' in r for r in reasons), reasons)


# ═════════════════════════════════ G7 — seeds ═════════════════════════════════
def deck_text(pair='R1_B3', arm='U'):
    return (CAND / ('PRECAL_%s_%s' % (pair, arm)) / 'in.mixer').read_text(encoding='utf-8')


def meta_dict(pair='R1_B3', arm='U'):
    return json.loads((CAND / ('PRECAL_%s_%s' % (pair, arm)) / 'deck_meta.json').read_text(encoding='utf-8'))


class Seeds(Base):
    def test_01_seed_sets(self):
        m = M()
        self.assertEqual(m.MAP_SEED, 32452843)
        self.assertEqual(m.B2_FAMILY_SEEDS, (49979687, 67867967, 15485863, 86028121, 104395301))
        self.assertEqual(m.FORBIDDEN_CONFIRMATION_SEEDS,
                         frozenset({32452843, 49979687, 67867967, 15485863, 86028121, 104395301}))
        sys.path.insert(0, str(HERE))
        import make_mixer_deck
        import mixer_deck_diff
        self.assertEqual(tuple(m.SEPTEMBER_DEV_SEEDS), tuple(make_mixer_deck.CAMPAIGN_SEEDS))
        self.assertTrue(set(mixer_deck_diff.HOLDOUT_SEEDS) <= m.FORBIDDEN_CONFIRMATION_SEEDS)
        self.assertTrue(set(m.SEPTEMBER_DEV_SEEDS) <= m.FORBIDDEN_CONFIRMATION_SEEDS)

    def test_02_prepared_map_decks_pass(self):
        m = M()
        for pair in ('R1_B1', 'R1_B2', 'R1_B3'):
            for arm in ('U', 'C'):
                got = m.check_map_seed(deck_text(pair, arm), meta_dict(pair, arm))
                with self.subTest(pair=pair, arm=arm):
                    self.assertEqual(got['status'], 'OK')
                    self.assertEqual(got['insert_seeds'], [32452843, 32452867])

    def test_03_other_seed_refused(self):
        m = M()
        t = deck_text()
        for old, new, code in (('insert/pack seed 32452843', 'insert/pack seed 49979687', 'seed_b2'),
                               ('insert/pack seed 32452843', 'insert/pack seed 1299709', 'seed_deck'),
                               ('insert/pack seed 32452867', 'insert/pack seed 32452883', 'seed_deck'),
                               ('insert/pack seed 32452843', 'insert/pack seed ${s}', 'seed_deck')):
            with self.subTest(new=new), self.assertRaises(m.MapRefused) as cm:
                m.check_map_seed(t.replace(old, new), meta_dict())
            self.assertEqual(cm.exception.code, code)

    def test_04_commented_seed_does_not_hide_the_real_one(self):
        m = M()
        t = '# fix insA all insert/pack seed 32452843 distributiontemplate pddA\n' + \
            deck_text().replace('insert/pack seed 32452843', 'insert/pack seed 15485863')
        with self.assertRaises(m.MapRefused) as cm:
            m.check_map_seed(t, meta_dict())
        self.assertEqual(cm.exception.code, 'seed_b2')

    def test_05_insert_fix_count(self):
        m = M()
        t = deck_text()
        extra = t + '\nfix insC all insert/pack seed 32452843 distributiontemplate pddA\n'
        with self.assertRaises(m.MapRefused) as cm:
            m.check_map_seed(extra, meta_dict())
        self.assertEqual(cm.exception.code, 'seed_deck')
        none = '\n'.join(l for l in t.splitlines() if 'insert/pack' not in l)
        with self.assertRaises(m.MapRefused) as cm:
            m.check_map_seed(none, meta_dict())
        self.assertEqual(cm.exception.code, 'seed_deck')

    def test_06_meta_seed_type_and_value(self):
        m = M()
        for bad in (49979687, True, '32452843', 32452843.0, None):
            meta = meta_dict()
            meta['seed'] = bad
            with self.subTest(bad=bad), self.assertRaises(m.MapRefused) as cm:
                m.check_map_seed(deck_text(), meta)
            self.assertIn(cm.exception.code, ('seed_meta', 'seed_b2'))
        meta = meta_dict()
        del meta['seed']
        with self.assertRaises(m.MapRefused):
            m.check_map_seed(deck_text(), meta)

    def test_07_manifest(self):
        m = M()
        names = ['PRECAL_R%d_B%d_%s' % (r, b, a) for r in (1, 2, 3) for b in (1, 2, 3) for a in 'UC']
        entries = [dict(name=n, seed=32452843) for n in names + ['PRECAL_N0', 'PRECAL_E0']]
        got = m.check_map_manifest(entries)
        self.assertEqual(got['status'], 'OK')
        self.assertEqual(got['seed_set'], [32452843])
        self.assertEqual(got['entries'], 20)
        cases = ((lambda e: e[3].update(seed=15485863), 'manifest_seed'),
                 (lambda e: e[3].update(seed=True), 'manifest_seed'),
                 (lambda e: e.append(dict(name='B2S2U', seed=32452843)), 'manifest_name'),
                 (lambda e: e.append(dict(name='PRECAL_R1_B1_U', seed=32452843)), 'manifest_duplicate'),
                 (lambda e: e.clear(), 'manifest_empty'))
        for mutate, code in cases:
            e = copy.deepcopy(entries)
            mutate(e)
            with self.subTest(code=code), self.assertRaises(m.MapRefused) as cm:
                m.check_map_manifest(e)
            self.assertEqual(cm.exception.code, code)
        e = copy.deepcopy(entries)
        e[0]['seed'] = 86028121
        with self.assertRaises(m.MapRefused) as cm:
            m.check_map_manifest(e)
        self.assertIn('B2', str(cm.exception))

    def test_08_confirmation_intersection(self):
        m = M()
        for s in (32452843, 49979687, 67867967, 15485863, 86028121, 104395301):
            with self.subTest(s=s), self.assertRaises(m.MapRefused) as cm:
                m.check_confirmation_seeds([1299709, s])
            self.assertEqual(cm.exception.code, 'confirm_forbidden')
            self.assertIn(str(s), str(cm.exception))

    def test_09_confirmation_derived_insert_stream(self):
        """A new seed whose layered insert stream equals a forbidden seed's stream is refused."""
        m = M()
        sys.path.insert(0, str(HERE))
        import make_mixer_deck as g
        prev = 15485862
        while not g._is_prime(prev):
            prev -= 1
        for s in (32452867, 15485867, prev):
            with self.subTest(s=s), self.assertRaises(m.MapRefused) as cm:
                m.check_confirmation_seeds([s])
            self.assertEqual(cm.exception.code, 'confirm_derived')

    def test_10_confirmation_ok_and_internal_overlap(self):
        m = M()
        got = m.check_confirmation_seeds([1299709, 179424673])
        self.assertEqual(got['status'], 'OK')
        self.assertEqual(got['seeds'], [1299709, 179424673])
        with self.assertRaises(m.MapRefused) as cm:
            m.check_confirmation_seeds([1299709, 1299721])
        self.assertEqual(cm.exception.code, 'confirm_derived')

    def test_11_confirmation_list_shape(self):
        m = M()
        for bad, code in (([], 'confirm_empty'), ([1299709, 1299709], 'confirm_duplicate'),
                          ([True], 'confirm_type'), (['1299709'], 'confirm_type'), ([1299709.0], 'confirm_type'),
                          ([0], 'confirm_type'), ([-7], 'confirm_type'), (1299709, 'confirm_type'),
                          ('1299709', 'confirm_type'), (None, 'confirm_type')):
            with self.subTest(bad=bad), self.assertRaises(m.MapRefused) as cm:
                m.check_confirmation_seeds(bad)
            self.assertEqual(cm.exception.code, code)

    def test_13_pinned_cell_table_is_a_valid_manifest(self):
        """(green 단계에서 더함) the pinned 20-row cell table passes the manifest check (seed set {32452843})."""
        m = M()
        got = m.check_map_manifest([dict(name=n, seed=c['seed']) for n, c in m.load_cells().items()])
        self.assertEqual((got['status'], got['entries'], got['seed_set'], got['missing']), ('OK', 20, [32452843], []))

    def test_12_confirmation_seed_must_be_prime(self):
        """(green 단계에서 더함 · 돌연변이 생존 메움) 57204983 = the composite seed that killed two arms on 09-19."""
        m = M()
        sys.path.insert(0, str(HERE))
        import make_mixer_deck as g
        self.assertFalse(g._is_prime(57204983))
        with self.assertRaises(m.MapRefused) as cm:
            m.check_confirmation_seeds([1299709, 57204983])
        self.assertEqual(cm.exception.code, 'confirm_prime')


# ═════════════════════════════════ real observer (nine pinned files) ═════════════════════════════════
def _approved_resume_bytes():
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    try:
        p = subprocess.run(['git', '-C', str(REPO), 'show', APPROVED_RESUME_COMMIT + ':scripts/make_mixer_resume.py'],
                           capture_output=True, env=env, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.stdout if p.returncode == 0 else None


class RealObserver(Base):
    """The nine approved files: 8 from scripts/ + make_mixer_resume.py from the approved commit."""

    @classmethod
    def setUpClass(cls):
        cls._otd = tempfile.TemporaryDirectory(prefix='mapread_obs_')
        cls.obs_dir = Path(cls._otd.name) / 'observer'
        cls.obs_dir.mkdir()
        raw = _approved_resume_bytes()
        cls.available = raw is not None
        if not cls.available:
            return
        for n in OBS_NAMES[:-1]:
            shutil.copyfile(HERE / (n + '.py'), cls.obs_dir / (n + '.py'))
        (cls.obs_dir / 'make_mixer_resume.py').write_bytes(raw)
        cls.obs = M().load_observer(cls.obs_dir)

    @classmethod
    def tearDownClass(cls):
        cls._otd.cleanup()

    def setUp(self):
        super().setUp()
        if not self.available:
            self.skipTest('approved make_mixer_resume.py bytes not in this checkout')

    def test_01_approved_set_loads(self):
        self.assertEqual(self.obs._BOUND_DIGESTS, M().APPROVED_OBSERVER_SHA256)
        self.assertIsNone(self.obs._BOOT_ERROR)

    def test_02_pinned_recipe_accepts_candidate_and_refuses_1106_meta(self):
        """G2 evidence with the pinned observer: 11-06 metas fail only on the recipe metadata."""
        for arm in ('U', 'C'):
            case = 'PRECAL_R1_B3_' + arm
            deck = (CAND / case / 'in.mixer').read_bytes()
            self.assertEqual(deck, (PLANNED_1106 / case / 'in.mixer').read_bytes())
            b = self.obs.validate_case(case, deck, json.loads((CAND / case / 'deck_meta.json').read_bytes()))
            self.assertEqual((b['case_id'], b['seed'], b['revolutions']), (case, 32452843, 2))
            with self.assertRaises(ValueError) as cm:
                self.obs.validate_case(case, deck, json.loads((PLANNED_1106 / case / 'deck_meta.json').read_bytes()))
            self.assertIn('metadata differs from the fixed case recipe', str(cm.exception))

    def test_03_run_folder_without_frames_stays_tech(self):
        fx = self.fixture()
        fx.pins['observer'] = dict(M().APPROVED_OBSERVER_SHA256)
        out = M().read_pair(self.obs, 'R1_B3', fx.dirs['U'], None, fx.e0, pins=fx.pins)
        arm = out['arms']['U']
        self.assertEqual(arm['status'], 'TECH')
        self.assertIn('observer_status', arm['codes'])
        self.assertTrue(any('post' in r for r in arm['reasons']), msg=arm['reasons'])
        self.assertIsNone(out['indicators']['main']['se_frac_in_clusters']['U'])
        self.assertNotIn(str(self.td), json.dumps(out, ensure_ascii=False))


# ═════════════════════════════════ CLI ═════════════════════════════════
class Cli(Base):
    def run_cli(self, *args):
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        return subprocess.run([sys.executable, '-B', str(TOOL)] + list(args), capture_output=True, text=True,
                              env=env, timeout=300)

    def test_01_help(self):
        p = self.run_cli('--help')
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_02_confirmation_seeds(self):
        p = self.run_cli('check-confirmation-seeds', '1299709,15485863')
        self.assertEqual(p.returncode, 2)
        self.assertIn('confirm_forbidden', p.stdout + p.stderr)
        p = self.run_cli('check-confirmation-seeds', '1299709,179424673')
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)

    def test_03_pointer_prints_header_first(self):
        p = self.run_cli('pointer', '--pair', 'R1_B2')
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(p.stdout.splitlines()[0], 'DEVELOPMENT_DATA_ONLY PRECAL_MAP NOT_A_VERDICT')

    def test_04_map_seed_on_candidate_folder(self):
        p = self.run_cli('check-map-seed', '--run', str(CAND / 'PRECAL_R1_B3_C'))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        d = self.td / 'bad'
        shutil.copytree(CAND / 'PRECAL_R1_B3_C', d)
        (d / 'in.mixer').write_text(deck_text('R1_B3', 'C').replace('insert/pack seed 32452843',
                                                                       'insert/pack seed 67867967'), encoding='utf-8')
        p = self.run_cli('check-map-seed', '--run', str(d))
        self.assertEqual(p.returncode, 2)
        self.assertIn('seed_b2', p.stdout + p.stderr)


if __name__ == '__main__':
    unittest.main(verbosity=2)
