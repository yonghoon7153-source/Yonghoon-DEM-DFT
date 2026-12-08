# suyoung_2d_k02ul_frames.py — 수영 2D K02 탈압 한 팔 다시 돌리기 + 입자 위치 프레임 (기본 끔) · 개발 자료 · 영상 그림용
"""Re-run one Suyoung 2D K02 unload arm (12-07 registration, code pin 7b311b1e5) and, opt-in, save particle
positions every N steps for a video figure.  DEVELOPMENT_DATA_ONLY · VIDEO_FIGURE_ONLY · never used for a verdict.

What it calls: the byte-pinned driver run_3b_arm (scripts/suyoung_planA_step2_driver.py) with exactly the K02
runner's driver_call_kwargs (scripts/run_stepA2d_k02ul.py: kappa 0.2, mu 0.5, 64 disks, do_unload True,
max_steps_override None, kind RUN, limit_s 43200).  No pinned byte changes; the ten code files are checked against
the pin before the driver is imported.

Frames (opt-in, --every N > 0): while run_3b_arm runs, the module attribute CoupledMPMDEMState is replaced by a
subclass whose __init__ and step call the original first and then only READ the state (copies) — the trajectory,
trace.csv, result.json and receipt.json are bit-identical with frames off (tests: scripts/test_suyoung_2d_k02ul_frames.py).
Frames: step 0 (INITIAL), every N steps, the last LOAD step, the last step.  Each frame f_<k>.npz holds
  k (int64) · phase (int8: 0 INITIAL, 1 LOAD, 2 UNLOAD) · height (lid height above the floor, float64)
  se_x (SE material point positions, float32, n x 2) · se_J (det of the SE elastic deformation gradient, float32)
  am_x (rigid AM centres, float64, n_am x 2) · am_theta (AM rotation angle, float64)
static.npz: se_ids (SE disk of each point) · se_volume (point area) · am_radius · lo (floor y = side wall x) ·
width · h0 · grid · dt.  frames_manifest.json lists every frame with its sha256.

Commands
  run          --code ROOT --arm ARM --out DIR --receipt FILE [--frames DIR --every N] [--max-steps N] [--orig TRACE]
               writes the driver's three files in DIR, frames in --frames, a receipt JSON and FILE minus .json plus
               .verdict (one line).  Verdict = the recomputed trace.csv against the 12-07 trace (sha256 always;
               column by column with --orig): EXACT_MATCH (rc 0) · DIFFERENT (rc 4, first difference) ·
               NO_REFERENCE (rc 5) · DRIVER_ERROR (rc 3).  Stop (pins, folders, threads) = rc 2.
               --max-steps N = short smoke only (the driver then skips unloading); its trace must equal the first
               N + 2 lines of the 12-07 trace (embedded sha256 for N = 100, or --orig).
  compare      --new TRACE --orig TRACE [--rows N]   exact match or first difference (row, step, column, values)
  verify-code  --code ROOT                           the ten files = code pin 7b311b1e5 (rc 0) or not (rc 2)
  copy-code    --from SRC --to DST                   verify SRC, copy the ten files to DST (new), verify DST
  expected     --arm ARM                             the 12-07 trace sha256, rows, steps, 100-step prefix sha256
"""
from __future__ import annotations

import os

THREAD_ENV_KEYS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")
for _key in THREAD_ENV_KEYS:          # numpy 를 부르기 전에 (K02 러너와 같음)
    os.environ.setdefault(_key, "1")

import argparse  # noqa: E402
import contextlib  # noqa: E402
import datetime  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import platform  # noqa: E402
import shutil  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

TOOL = "suyoung_2d_k02ul_frames/1 (2026-12-08)"
LABEL = "DEVELOPMENT_DATA_ONLY"
PURPOSE = "VIDEO_FIGURE_ONLY"
HEADER = {"label": LABEL, "physics_result": False, "slim_3b_n64": True, "full_memo32_stage3_complete": False,
          "stage3_go": False, "three_dimensional_go": False}
SCOPE_NOTE = ("개발 자료 · 영상 그림용 · 판정에 쓰지 않는다 · A/F 상대 비교 전용 · 탈압 값 아님 · "
              "2D 숫자 · 부호를 3D 로 옮기지 않는다 (결정안 r1 §5)")

CODE_PIN = "7b311b1e5e78c0724596007b0f14291233a6ffcd"
CODE_FILES = {      # 코드 핀 7b311b1e5 의 내용 (드라이버 둘 · 엔진 원천 7 · step1 드라이버)
    "scripts/dem_suyoung_sf2d_dev.py": "6e8073230f14142f3f802e1fed316bea22610502a98292e2ef794a123ea7e5f4",
    "scripts/suyoung_u6_first_dev.py": "5db0f1bda90c824a23479401b7744cf8d31fc64f373441abca692dce6717bda5",
    "scripts/suyoung_multicontact_dev.py": "acf5c061032672adb8301fc6b45750c188f8fdc2892350cb7956b64c433f2645",
    "scripts/suyoung_u6b_dev.py": "50f1a3aec71b750105852dfec281fc7ca9b84f5d4a594ee8fcc10073d4dba762",
    "docs/reviews/suyoung_floor_contact_20261123/material_floor.py":
        "4b64bcfe6d0975e3bb18d450cfab77c8c3db750dc06f17965c21c5057f3dd72b",
    "docs/reviews/suyoung_u6a_gates_20261123/gap_kernel.py":
        "95036c52c76fd468ec6f72f586f86fa7a4b4b1bdf2f5c49d55faa56d8c3a4297",
    "docs/reviews/suyoung_u6b_setting2_20261123/setting2_u6b.py":
        "8b25718d07a8e3dd676cee286a14fac4312ab74e1514ea29f73ea853f7268e08",
    "docs/reviews/suyoung_next_registrations_20261125/driver/driver.py":
        "d45c53f5d8dd43e629fa97eb322cb97446ba894d96c900c4e8976514217d3179",
    "scripts/suyoung_planA_step1_driver.py": "9fee86bf17b1f8a743369a868bda7a42237ff81fa93fc5545fb010b16dc612d5",
    "scripts/suyoung_planA_step2_driver.py": "c2c33832797305891499e252922c643c16e083717adeb5906d96860e456cb9f8",
}

# K02 러너 (scripts/run_stepA2d_k02ul.py) 의 등록 상수 · 팔 12
KAPPA, MU, N_DISKS, LIMIT_S = 0.2, 0.5, 64, 43200.0
ARMS = {f"K02UL_{c}05_g{g}_s{s}": (c, g, s) for g in (16, 12) for s in (101, 202, 303) for c in ("A", "F")}

# 12-07 hit2 런의 trace.csv (docs/data/suyoung_2d_k02ul_20261207/<팔>/result.json 의 trace_sha256 · receipt rows) +
# 앞 102 줄 (머리 + INITIAL + 100 걸음) 의 sha256 (12-07 회수 full 묶음에서 잼)
EXPECTED = {
    "K02UL_A05_g12_s101": dict(trace_sha256="58c5c6e87b056e95c58579f98dba36f2dbb0c1b3ae56f95b75a5c13bd52212a2",
        rows=27812, steps=27811, prefix100_sha256="72787007b0c2e44195be5afa3dcf87cce2b228e899ce46ee52505386e4a65ae3"),
    "K02UL_A05_g12_s202": dict(trace_sha256="51f289522da0734936dae99817bb4b53e9457f1e5695c94b61960ac578cfabc9",
        rows=27198, steps=27197, prefix100_sha256="f00fde66a457768e756077c8b3e6e2f838c78af96b4484401128ac9361e31364"),
    "K02UL_A05_g12_s303": dict(trace_sha256="9ec77748a4398530fb2e02d234b8fdaf83c0366079fc113796db7838b24a5c26",
        rows=27478, steps=27477, prefix100_sha256="c065cb539b14237396e1264cb15933528050f69eb4ed466333156eefa506cbd8"),
    "K02UL_A05_g16_s101": dict(trace_sha256="32522e44639abdfd80f4d6621ebff5016f848af03e84550b0636db7f9714c9dc",
        rows=36594, steps=36593, prefix100_sha256="7eaecf93b8cf83718f82fea8a5b221a0faae9a349dcbf7868523b06a2a5119bd"),
    "K02UL_A05_g16_s202": dict(trace_sha256="f0e78e333fad1447881162303eeff751e2f2fa2372789bec5167577f1616dbd2",
        rows=36169, steps=36168, prefix100_sha256="bf1f37383a8dfb5fb495e646aec49b3081b2fff0f3a5dbbcd669b957562a9467"),
    "K02UL_A05_g16_s303": dict(trace_sha256="9c4f78a5dc21a2de59eadd3db2ba693c74586c2fcdc404dfb5d81f42b3572caf",
        rows=36249, steps=36248, prefix100_sha256="b8916070afa576e397fff108e84c74aeec8c8daaf99a126d2cb3498aec3f2fa0"),
    "K02UL_F05_g12_s101": dict(trace_sha256="f289ab570fda6afe8cf959c319e3fa8a721884c0ac4fbf6e9d273c92a853f486",
        rows=28977, steps=28976, prefix100_sha256="c2bd8d88e253f0376ab85a410ad9fe5c32f522141f5d3dedf4a5768c30d95964"),
    "K02UL_F05_g12_s202": dict(trace_sha256="d66c50f177995a87a01e7ccd928fb60862035a109304ca1b17a9818439e84b53",
        rows=27300, steps=27299, prefix100_sha256="9ce92fe345e2fae2fe1bb5459197c8c2dfebfb352836880da463ee8532e640a2"),
    "K02UL_F05_g12_s303": dict(trace_sha256="f919d99795c9dbd1b329059dc67026445b5a7231ee0f5734139bd3db6b81d865",
        rows=27387, steps=27386, prefix100_sha256="089a04bd9eb5bb0f00bccc78e7d45dba6f8d4794c73f8a615910f26fd4423b6d"),
    "K02UL_F05_g16_s101": dict(trace_sha256="4cbf91217922cc3deac22e8987443f59db254af91925c331a237717443ae348b",
        rows=38864, steps=38863, prefix100_sha256="90adf93a9be9e0a92e2e608362bb36e694a9bec646046b9928fe30c55b58e7b6"),
    "K02UL_F05_g16_s202": dict(trace_sha256="b9d9ca006fce952b036373f043ee908a6ecf557e730c15f9e05535ac60b30a34",
        rows=36377, steps=36376, prefix100_sha256="ddadf73b4ce55111adabb509d3dcdde04e66f855cb84fff64e2e43a2bae8ccd3"),
    "K02UL_F05_g16_s303": dict(trace_sha256="5673abd4755a027039a90931c888a4c653c50e5b584bb6ca9facbc4f489f29cf",
        rows=35513, steps=35512, prefix100_sha256="3dc7ad83846e6038bbc7bb15f12f013b84529eed2d282a4dbc16b1cbc5a87aec"),
}
SMOKE_PREFIX_STEPS = 100
TRACE_COLUMNS = (     # 핀 드라이버 S3B_COLUMNS (18 열)
    "step", "time_code", "phase", "height", "phi_m", "phi_d",
    "p_bot_over_E", "p_bot_SE_over_E", "p_bot_AM_over_E", "am_load_share",
    "p_top_over_E", "p_top_SE_over_E", "p_top_AM_over_E",
    "o10_nonaff_over_d0", "mean_abs_theta_AM_rad",
    "kinetic_energy", "momentum_y_residual", "floor_max_penetration",
)
PHASE_CODE = {"INITIAL": 0, "LOAD": 1, "UNLOAD": 2}
FRAME_FORMAT = ("f_<k>.npz: k int64 · phase int8 (0 INITIAL 1 LOAD 2 UNLOAD) · height float64 (lid above floor) · "
                "se_x float32 (n,2) · se_J float32 (n,) det(elastic F) · am_x float64 (n_am,2) · am_theta float64 (n_am,) | "
                "static.npz: se_ids int32 · se_volume float64 · am_radius float64 · lo · width · h0 · grid · dt")
RC = {"EXACT_MATCH": 0, "STOP": 2, "DRIVER_ERROR": 3, "DIFFERENT": 4, "NO_REFERENCE": 5}


class Stop(RuntimeError):
    """핀 · 폴더 · 스레드 · 원본이 어긋나면 멈춘다 (사유를 단다) — 드라이버를 부르기 전에."""


class TraceFormat(ValueError):
    """trace.csv 꼴 결함 (ASCII · CRLF)."""


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _now_utc() -> str:
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")


def _mask(text: str) -> str:
    for path, tag in ((Path.home(), "~"), (Path(tempfile.gettempdir()), "<임시>")):
        s = str(path)
        if len(s) > 1:
            text = text.replace(s, tag)
    return text


# ---------------------------------------------------------------------------
# 코드 핀 · 드라이버 · 인자
# ---------------------------------------------------------------------------

def verify_code(root) -> dict:
    """ROOT 아래 열 파일이 코드 핀 7b311b1e5 의 내용과 같아야 한다 (없거나 다르면 Stop)."""
    root = Path(root)
    out = {}
    for rel, pin in CODE_FILES.items():
        path = root / rel
        if not path.is_file():
            raise Stop(f"코드 파일 없음: {rel}")
        got = _sha(path.read_bytes())
        if not got == pin:
            raise Stop(f"코드 sha256 다름: {rel} (지금 {got[:12]} · 핀 {pin[:12]})")
        out[rel] = got
    return out


def copy_code(src, dst) -> dict:
    src, dst = Path(src), Path(dst)
    verify_code(src)
    if dst.exists():
        raise Stop(f"복사할 자리가 이미 있다: {dst.name} (덮지 않는다)")
    for rel in CODE_FILES:
        (dst / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src / rel, dst / rel)
    return verify_code(dst)


def load_driver(root):
    """코드를 대조한 뒤에만 핀 드라이버를 올린다 (다른 자리의 같은 이름 모듈이 이미 있으면 멈춤)."""
    root = Path(root).resolve()
    verify_code(root)
    scripts = str(root / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    import suyoung_planA_step2_driver as s2
    if not Path(s2.__file__).resolve() == (root / "scripts" / "suyoung_planA_step2_driver.py").resolve():
        raise Stop("다른 자리의 suyoung_planA_step2_driver 가 이미 올라와 있다")
    return s2


def driver_kwargs(arm: str, out, max_steps=None) -> dict:
    """K02 러너 driver_call_kwargs 와 같은 인자 (max_steps 는 짧은 시험에만 · 그러면 드라이버가 탈압을 건너뛴다)."""
    if arm not in ARMS:
        raise Stop(f"등록 밖 팔: {arm}")
    contact, cells, seed = ARMS[arm]
    return dict(kappa_target=KAPPA, contact=contact, mu=MU, cells_min_d=cells, n_disks=N_DISKS, seed=seed, out=out,
                do_unload=True, max_steps_override=None if max_steps is None else int(max_steps), kind="RUN",
                limit_s=LIMIT_S)


def env_snapshot() -> dict:
    env = {"python": platform.python_version(), "numpy": str(np.__version__)}
    for key in THREAD_ENV_KEYS:
        env[key] = os.environ.get(key)
    return env


# ---------------------------------------------------------------------------
# 프레임 기록기 (읽기만)
# ---------------------------------------------------------------------------

class FrameRecorder:
    """상태를 읽어 프레임을 쓴다 — 상태 배열은 복사만 하고 바꾸지 않는다."""

    def __init__(self, folder, every: int, *, arm=None, log=None):
        self.folder = Path(folder)
        self.every = int(every)
        if self.every < 1:
            raise Stop("--every 는 1 이상")
        self.arm = arm
        self.log = log
        self.state = None
        self.k = 0
        self.phase = "INITIAL"
        self.height = None
        self.last_load_step = None
        self.frames = []
        self.written = set()
        self.static = None

    def attach(self, state):
        if self.state is not None:
            raise Stop("한 팔에 상태가 둘 — 기록기는 하나에만 붙는다")
        if self.folder.exists():
            raise Stop(f"프레임 폴더가 이미 있다: {self.folder.name} (덮지 않는다)")
        self.folder.mkdir()
        self.state = state
        self.height = float(state.width)          # run_3b_arm: h0 = width (INITIAL 행 height)
        n_am = int(state.n_am)
        static = dict(
            se_ids=np.array(state.se_ids, dtype=np.int32),
            se_volume=np.array(state.volume, dtype=np.float64),
            am_radius=np.array(state.rigid.radius, dtype=np.float64) if n_am > 0 else np.zeros(0),
            lo=np.float64(state.lo), width=np.float64(state.width), h0=np.float64(state.width),
            grid=np.int64(state.grid), dt=np.float64(state.dt))
        sha, size = self._savez("static.npz", static)
        self.static = dict(file="static.npz", sha256=sha, bytes=size, n_se_points=int(len(static["se_ids"])),
                           n_am=n_am)
        self._write(0, "INITIAL", self.height)

    def before_step(self, state, height, wall_speed):
        if wall_speed < 0 and self.phase == "LOAD":       # 첫 탈압 걸음 직전 = 마지막 가압 걸음 끝 상태
            self.last_load_step = self.k
            if self.k not in self.written:
                self._write(self.k, "LOAD", self.height)

    def after_step(self, state, height, wall_speed):
        self.k += 1
        self.phase = "LOAD" if wall_speed > 0 else "UNLOAD"
        self.height = float(height)
        if self.k % self.every == 0:
            self._write(self.k, self.phase, self.height)

    def finish(self, *, ok: bool, exception=None) -> dict:
        if self.state is None:
            return dict(count=0, status="NO_STATE", exception=exception)
        if ok:
            if self.phase == "LOAD" and self.last_load_step is None:
                self.last_load_step = self.k
            if self.k not in self.written:
                self._write(self.k, self.phase, self.height)
        man = dict(HEADER, purpose=PURPOSE, used_for_verdict=False, scope_note=SCOPE_NOTE, tool=TOOL, arm=self.arm,
                   every=self.every, status="COMPLETE" if ok else "DRIVER_EXCEPTION", exception=exception,
                   count=len(self.frames), last_load_step=self.last_load_step, last_step=self.k, static=self.static,
                   frames=list(self.frames), format=FRAME_FORMAT)
        write_json(self.folder / "frames_manifest.json", man)
        return man

    def _write(self, k, phase, height):
        st = self.state
        n_am = int(st.n_am)
        arrays = dict(
            k=np.int64(k), phase=np.int8(PHASE_CODE[phase]), height=np.float64(height),
            se_x=np.array(st.x, dtype=np.float32),
            se_J=np.linalg.det(st.elastic).astype(np.float32),
            am_x=np.array(st.rigid.x, dtype=np.float64) if n_am > 0 else np.zeros((0, 2)),
            am_theta=np.array(st.rigid.theta, dtype=np.float64) if n_am > 0 else np.zeros(0))
        name = f"f_{int(k):06d}.npz"
        sha, size = self._savez(name, arrays)
        self.frames.append(dict(k=int(k), phase=phase, file=name, sha256=sha, bytes=size))
        self.written.add(k)
        if self.log is not None and (len(self.frames) % 20 == 1 or phase == "INITIAL"):
            self.log(f"[K02F] {self.arm} 프레임 {len(self.frames)} · k={k} {phase}")

    def _savez(self, name, arrays):
        path = self.folder / name
        tmp = self.folder / f".{name}.tmp"
        with open(tmp, "xb") as fh:
            np.savez(fh, **arrays)
        os.replace(tmp, path)
        raw = path.read_bytes()
        return _sha(raw), len(raw)


def recording_class(base, recorder):
    """base (핀 CoupledMPMDEMState) 를 그대로 부르고, 그 뒤에만 기록기가 읽는 하위 클래스."""
    class Recording(base):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            recorder.attach(self)

        def step(self, height, wall_speed, *args, **kwargs):
            recorder.before_step(self, height, wall_speed)
            out = super().step(height, wall_speed, *args, **kwargs)
            recorder.after_step(self, height, wall_speed)
            return out
    Recording.__name__ = Recording.__qualname__ = "Recording" + base.__name__
    return Recording


@contextlib.contextmanager
def recording(s2, recorder):
    base = s2.CoupledMPMDEMState
    s2.CoupledMPMDEMState = recording_class(base, recorder)
    try:
        yield
    finally:
        s2.CoupledMPMDEMState = base


def run_arm(s2, engine, arm, out, *, every=0, frames=None, max_steps=None, log=None):
    """한 팔.  every 0 (기본) = 핀 run_3b_arm 을 K02 인자로 한 번 부를 뿐 · every > 0 = 같은 호출 + 기록기."""
    out = Path(out)
    kwargs = driver_kwargs(arm, out, max_steps)
    every = int(every)
    if every < 0:
        raise Stop("--every 는 0 이상")
    if out.exists():
        raise Stop(f"출력 폴더가 이미 있다: {out.name} (덮지 않는다)")
    if every == 0:
        if frames is not None:
            raise Stop("프레임을 끈 채 프레임 폴더를 주었다")
        return s2.run_3b_arm(engine, **kwargs), None
    if frames is None:
        raise Stop("프레임을 켰는데 프레임 폴더가 없다")
    frames = Path(frames)
    if frames.exists():
        raise Stop(f"프레임 폴더가 이미 있다: {frames.name} (덮지 않는다)")
    rec = FrameRecorder(frames, every, arm=arm, log=log)
    try:
        with recording(s2, rec):
            res = s2.run_3b_arm(engine, **kwargs)
    except BaseException as exc:
        rec.finish(ok=False, exception=_mask(f"{type(exc).__name__}: {exc}")[:400])
        raise
    return res, rec.finish(ok=True)


# ---------------------------------------------------------------------------
# trace 대조 (비트 같음 또는 첫 차이)
# ---------------------------------------------------------------------------

def parse_trace(raw: bytes):
    try:
        text = raw.decode("ascii")
    except UnicodeDecodeError:
        raise TraceFormat("ASCII 아님") from None
    if not text.endswith("\r\n"):
        raise TraceFormat("끝이 CRLF 아님")
    lines = text[:-2].split("\r\n")
    if any(("\r" in ln) or ("\n" in ln) for ln in lines):
        raise TraceFormat("줄바꿈 섞임 (CRLF 만)")
    rows = [ln.split(",") for ln in lines]
    return rows[0], rows[1:]


def compare_traces(new: bytes, orig: bytes, *, rows=None) -> dict:
    """두 trace.csv (핀 드라이버 꼴) 를 칸마다 글자 그대로 견준다 — 비트 같음 또는 첫 차이.
    rows = 앞 몇 행 (INITIAL 포함) 만 (짧은 시험 접두)."""
    res = dict(match=False, rows_new=None, rows_orig=None, rows_compared=None, columns=len(TRACE_COLUMNS),
               first_difference=None)
    try:
        hn, dn = parse_trace(new)
        ho, do = parse_trace(orig)
    except TraceFormat as exc:
        res["first_difference"] = dict(kind="format", detail=str(exc))
        return res
    res["rows_new"], res["rows_orig"] = len(dn), len(do)
    want = list(TRACE_COLUMNS)
    if not (hn == want and ho == want):
        res["first_difference"] = dict(kind="header", new=",".join(hn), orig=",".join(ho))
        return res
    n = min(len(dn), len(do)) if rows is None else min(int(rows), len(dn), len(do))
    for i in range(n):
        a, b = dn[i], do[i]
        if a == b:
            continue
        if not len(a) == len(b):
            res["first_difference"] = dict(kind="cell_count", row=i, step=b[0], new=len(a), orig=len(b))
            res["rows_compared"] = i
            return res
        for j, (x, y) in enumerate(zip(a, b)):
            if x == y:
                continue
            fd = dict(kind="cell", row=i, step=b[0], column=TRACE_COLUMNS[j], new=x, orig=y)
            try:
                fx, fy = float(x), float(y)
                fd["abs_diff"] = abs(fx - fy)
                fd["rel_diff"] = abs(fx - fy) / max(abs(fy), 1e-300)
            except ValueError:
                pass
            res["first_difference"] = fd
            res["rows_compared"] = i
            return res
    short = (not len(dn) == len(do)) if rows is None else (n < int(rows))
    if short:
        res["first_difference"] = dict(kind="row_count", row=n, new=len(dn), orig=len(do))
        res["rows_compared"] = n
        return res
    res["match"] = True
    res["rows_compared"] = n
    return res


def describe(cmp: dict) -> str:
    fd = cmp.get("first_difference")
    if cmp.get("match"):
        return f"EXACT_MATCH (행 {cmp['rows_compared']} · 열 {cmp['columns']} 모두 글자 그대로 같음)"
    if fd is None:
        return "DIFFERENT"
    if fd["kind"] == "cell":
        extra = "" if "abs_diff" not in fd else f" · 차 {fd['abs_diff']:.3e} (상대 {fd['rel_diff']:.3e})"
        return (f"DIFFERENT 첫 차이: 행 {fd['row']} (step {fd['step']}) 열 {fd['column']} · 새 {fd['new']} · "
                f"원본 {fd['orig']}{extra}")
    if fd["kind"] == "row_count":
        return f"DIFFERENT 첫 차이: 행 수 (새 {fd['new']} · 원본 {fd['orig']} · 앞 {fd['row']} 행은 같음)"
    if fd["kind"] == "cell_count":
        return f"DIFFERENT 첫 차이: 행 {fd['row']} (step {fd['step']}) 칸 수 (새 {fd['new']} · 원본 {fd['orig']})"
    if fd["kind"] == "header":
        return "DIFFERENT 첫 차이: 머리 줄"
    return f"DIFFERENT 첫 차이: 꼴 ({fd.get('detail')})"


# ---------------------------------------------------------------------------
# 쓰기 · 명령
# ---------------------------------------------------------------------------

def write_json(path, obj) -> None:
    path = Path(path)
    data = (json.dumps(obj, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    tmp = path.parent / f".{path.name}.tmp.{os.getpid()}"
    with tmp.open("xb") as fh:
        fh.write(data)
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)


def _check_threads() -> None:
    bad = [f"{k}={os.environ.get(k)}" for k in THREAD_ENV_KEYS if not os.environ.get(k) == "1"]
    if bad:
        raise Stop("스레드 변수가 1 이 아니다 (12-07 런과 다르다): " + " ".join(bad))


def _verdict_path(receipt: Path) -> Path:
    return receipt.with_name(receipt.name[:-5] + ".verdict") if receipt.name.endswith(".json") else \
        receipt.with_name(receipt.name + ".verdict")


def cmd_run(a) -> int:
    receipt = Path(a.receipt)
    if receipt.exists() or _verdict_path(receipt).exists():
        raise Stop(f"영수증이 이미 있다: {receipt.name} (덮지 않는다)")
    _check_threads()
    code = Path(a.code)
    code_files = verify_code(code)
    exp = EXPECTED[a.arm] if a.arm in EXPECTED else None
    orig_bytes = None
    if a.orig:
        orig_bytes = Path(a.orig).read_bytes()
        if exp is None or not _sha(orig_bytes) == exp["trace_sha256"]:
            raise Stop("--orig 가 12-07 기록의 trace 와 다르다 (sha256) — 그 원본으로 대조하지 않는다")
    every = int(a.every or 0)
    s2 = load_driver(code)
    engine = s2.load_engine(Path(code).resolve())
    kwargs = driver_kwargs(a.arm, Path(a.out), a.max_steps)
    print(f"[K02F] {a.arm} 시작 · 프레임 {'매 ' + str(every) + ' 걸음' if every else '끔'}"
          + (f" · 짧은 시험 {a.max_steps} 걸음" if a.max_steps is not None else ""), flush=True)
    started, t0 = _now_utc(), time.monotonic()
    exc_txt, res, man = None, None, None
    try:
        res, man = run_arm(s2, engine, a.arm, a.out, every=every, frames=a.frames, max_steps=a.max_steps,
                           log=lambda s: print(s, flush=True))
    except Stop:
        raise
    except Exception as exc:  # noqa: BLE001 — 드라이버 예외 = DRIVER_ERROR (사유 기록)
        exc_txt = _mask(f"{type(exc).__name__}: {exc}")[:400]
    wall = round(time.monotonic() - t0, 3)
    tpath = Path(a.out) / "trace.csv"
    new = tpath.read_bytes() if tpath.is_file() else None
    trace = dict(sha256=None if new is None else _sha(new), rows=None, expected=None, compare=None)
    if new is not None:
        trace["rows"] = new.count(b"\r\n") - 1
    if a.max_steps is None:
        if exp is not None:
            trace["expected"] = dict(kind="full_trace_1207", sha256=exp["trace_sha256"], rows=exp["rows"])
        cmp_rows = None
    else:
        cmp_rows = int(a.max_steps) + 1
        if exp is not None and int(a.max_steps) == SMOKE_PREFIX_STEPS:
            trace["expected"] = dict(kind="prefix_1207", sha256=exp["prefix100_sha256"], rows=cmp_rows)
    if exc_txt is not None or new is None:
        verdict, line = "DRIVER_ERROR", f"DRIVER_ERROR {exc_txt or 'trace.csv 없음'}"
    else:
        sha_ok = None if trace["expected"] is None else (trace["sha256"] == trace["expected"]["sha256"])
        if orig_bytes is not None:
            trace["compare"] = compare_traces(new, orig_bytes, rows=cmp_rows)
        cmp_ok = None if trace["compare"] is None else bool(trace["compare"]["match"])
        if sha_ok is None and cmp_ok is None:
            verdict, line = "NO_REFERENCE", "NO_REFERENCE (12-07 기준 sha256 · 원본 trace 둘 다 없음)"
        elif sha_ok is False or cmp_ok is False:
            verdict = "DIFFERENT"
            line = describe(trace["compare"]) if cmp_ok is False else "DIFFERENT (sha256 다름 · 원본 trace 없음)"
        else:
            verdict = "EXACT_MATCH"
            rows_txt = trace["rows"] if trace["compare"] is None else trace["compare"]["rows_compared"]
            line = f"EXACT_MATCH (행 {rows_txt} · 18 열 = 12-07 trace 와 비트 같음)"
    trace["verdict"] = verdict
    result = None
    if res is not None:
        result = {k: res.get(k) for k in ("status", "steps_done", "grid", "dt", "v_wall", "n_se_points", "n_se_disks",
                                          "n_am_disks", "h_u", "h_sep", "e_springback", "u4_pass", "hit_cap",
                                          "phi_m_at_target", "trace_sha256")}
    frames = None
    if man is not None:
        frames = {k: man.get(k) for k in ("count", "every", "last_load_step", "last_step", "status")}
        frames["manifest_sha256"] = _sha((Path(a.frames) / "frames_manifest.json").read_bytes())
    rc_obj = dict(HEADER, purpose=PURPOSE, used_for_verdict=False, scope_note=SCOPE_NOTE, tool=TOOL,
                  tool_sha256=_sha(Path(__file__).read_bytes()), arm=a.arm, mode="frames" if every else "plain",
                  every=every, max_steps=a.max_steps,
                  driver_kwargs={k: v for k, v in kwargs.items() if not k == "out"},
                  code_pin=CODE_PIN, code_files=code_files, env=env_snapshot(), started_utc=started,
                  finished_utc=_now_utc(), wall_s=wall, driver_exception=exc_txt, original_given=orig_bytes is not None,
                  result=result, trace=trace, frames=frames, verdict_line=line)
    write_json(receipt, rc_obj)
    _verdict_path(receipt).write_text(line + "\n", encoding="utf-8")
    print(f"[K02F] {a.arm} 끝 · {wall:.1f} s · {line}", flush=True)
    return RC[verdict]


def cmd_compare(a) -> int:
    cmp = compare_traces(Path(a.new).read_bytes(), Path(a.orig).read_bytes(), rows=a.rows)
    print(describe(cmp))
    return 0 if cmp["match"] else 4


def cmd_verify_code(a) -> int:
    verify_code(a.code)
    print(f"CODE_OK {len(CODE_FILES)}/{len(CODE_FILES)} (코드 핀 {CODE_PIN[:9]})")
    return 0


def cmd_copy_code(a) -> int:
    copy_code(a.src, a.dst)
    print(f"CODE_OK {len(CODE_FILES)}/{len(CODE_FILES)} 복사 (코드 핀 {CODE_PIN[:9]})")
    return 0


def cmd_expected(a) -> int:
    e = EXPECTED[a.arm]
    print(f"{e['trace_sha256']} {e['rows']} {e['steps']} {e['prefix100_sha256']}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Suyoung 2D K02 unload arm re-run with opt-in particle frames "
                                             "(development data, video figure only)")
    sub = ap.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run", help="run one arm through the pinned driver")
    r.add_argument("--code", required=True, help="folder holding the ten pinned files (scripts/, docs/reviews/)")
    r.add_argument("--arm", required=True, choices=sorted(ARMS))
    r.add_argument("--out", required=True, help="driver output folder (must not exist)")
    r.add_argument("--receipt", required=True, help="receipt JSON path (a .verdict line is written next to it)")
    r.add_argument("--frames", default=None, help="frame folder (must not exist; needed with --every > 0)")
    r.add_argument("--every", type=int, default=0, help="frame every N steps (0 = off, the default)")
    r.add_argument("--max-steps", type=int, default=None, help="short smoke only (driver skips unloading)")
    r.add_argument("--orig", default=None, help="the 12-07 trace.csv of this arm (sha256 checked)")
    c = sub.add_parser("compare", help="exact match or first difference of two trace.csv")
    c.add_argument("--new", required=True)
    c.add_argument("--orig", required=True)
    c.add_argument("--rows", type=int, default=None, help="compare only the first N data rows")
    v = sub.add_parser("verify-code", help="the ten files equal the code pin")
    v.add_argument("--code", required=True)
    k = sub.add_parser("copy-code", help="verify, copy the ten files to a new folder, verify again")
    k.add_argument("--from", dest="src", required=True)
    k.add_argument("--to", dest="dst", required=True)
    e = sub.add_parser("expected", help="the 12-07 trace sha256, rows, steps and 100-step prefix sha256 of an arm")
    e.add_argument("--arm", required=True, choices=sorted(ARMS))
    a = ap.parse_args(argv)
    try:
        if a.command == "run":
            return cmd_run(a)
        if a.command == "compare":
            return cmd_compare(a)
        if a.command == "verify-code":
            return cmd_verify_code(a)
        if a.command == "expected":
            return cmd_expected(a)
        return cmd_copy_code(a)
    except Stop as exc:
        print(f"[K02F] STOP {_mask(str(exc))}", flush=True)
        return RC["STOP"]


if __name__ == "__main__":
    sys.exit(main())
