#!/usr/bin/env bash
# =============================================================================
# test_stage0_machine_blocks.sh — Li₂S 양극 도핑 0 단계 · 매니페스트 기계 칸 블록 가짜 HOME 시험
#
#   블록 = kb/projects/li2s_stage0_machine_fields_blocks_2026_12_15.md 의 '## 블록 A — gabia' · '## 블록 B — kgy' ·
#          '## L1 — 여기' · '## L2 — 여기' · '### 푸시만 다시' 아래 bash 묶음 (노트에서 그대로 꺼낸다 · 고쳐 쓰지 않는다)
#
#   bash tools/doping/test_stage0_machine_blocks.sh           # 구조 + 양성 + 음성
#   bash tools/doping/test_stage0_machine_blocks.sh --mutate  # 블록의 지킴 줄을 하나씩 깨서 짝 시험이 빨강이 되는지
#   ONLY="pA1 nA03" (일부만)  MUT_ONLY="mA03_pp_dir" (변이 일부만)  VERBOSE=1 (블록 출력 보기)  KEEP=1 (임시 폴더 남김)
#
# 대역 (가짜): mp_api (요청이 진짜 requests 세션을 지나가고 브라우저 UA 가 아니면 403 · Cloudflare 꼴) · pymatgen ·
#   fairchem (조화 E(V) 계산기 · hf_hub_download 로 체크포인트를 연다) · huggingface_hub · torch · nvidia-smi · ldd ·
#   mpirun · pw.x · curl (가짜 GBRV 묶음).
#   ⚠ 12-16 kgy 실측 (블록 B ⑤ 에서 mpirun 자체가 코어 덤프): 가짜 ldd 에 이름순으로 진짜 MPI 폴더보다 앞서는 hpcx 미끼 폴더
#   (자기 libmpi · libopen-rte · scalapack) 를 넣고, 가짜 mpirun 은 libopen-rte 를 LD_LIBRARY_PATH 순서로 찾아 자기 빌드 폴더가 아니면 죽는다.
#   가짜 ldd 는 LD_LIBRARY_PATH 가 있으면 그 순서로 푼다 (진짜 RUNPATH 꼴 — 없으면 기본 폴더).
# 진짜: li2s_screen.py · dissolution_energy.py · ASE · numpy · scipy · requests · git (가짜 원격 · 슬림 트리 · 실제 commit / push).
# 바꾸는 것: gabia 경로 (/data/work → 임시 폴더) · gabia uma python 경로 · 블록 B 의 CK (가짜 체크포인트 해시 ·
#   시험 원격의 원장도 같은 값으로 바꾼다). 나머지 글자는 노트 그대로 돈다.
#
# 이 도구가 못 하는 것:
#   · 진짜 MP 응답 · mp_api 의 실제 요청 경로 · GBRV 묶음 주소와 안의 파일 이름 · 진짜 UMA 수치 · pw.x 런타임 · GPU 를
#     확인하지 못한다 (전부 대역) — 블록의 배관 · 지킴 줄 · 멈춤 자리와, 도구가 그 원자료로 '봉인 가능' 까지 가는지만 본다.
#   · 진짜 저장소에는 아무것도 쓰지 않는다 (객체는 alternates 로 읽기만 · 시험 원격 · worktree 는 전부 임시 폴더 안).
# =============================================================================
set -u
REPO=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
DOC=$REPO/kb/projects/li2s_stage0_machine_fields_blocks_2026_12_15.md
MODE=${1:-test}
BR=claude/friendly-meitner-lldvar
CK_REAL=07068e9c76702ca173d13155095f2117c1b327ec228557e64cd2709c777b824a
CARD=db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json
CARD_SHA=5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777
MAN=db/inputs/li2s_cathode_doping_stage0_2026_12_08/manifest.json
MAN_SHA=814bde23006bb5dd56df81a7e0a108d30bb3fffd753ef012369b1f441cf0a39b
LEDGER=db/properties/uma_checkpoint_provenance_2026_09_13.json
HOSTOUT=db/inputs/li2s_neb_cellconv_2026_10_09/relaxed/li2s_mp-1153/01_vcrelax.out
PP1009=db/inputs/li2s_neb_cellconv_2026_10_09/pseudo
RAW=db/raw/li2s_cathode_doping_stage0_2026_12_15
PPD=db/inputs/li2s_cathode_doping_stage0_2026_12_08/pseudo
SECRET=fake-mp-key-0123456789abcdef0123456789abcdef

PY_BIN=""
for cand in "${PY_TEST:-}" "$(command -v python3 2>/dev/null || true)"; do
  [ -n "$cand" ] && [ -x "$cand" ] && "$cand" -c "import numpy, scipy, ase, requests" >/dev/null 2>&1 && { PY_BIN=$cand; break; }
done
[ -n "$PY_BIN" ] || { echo "⛔ numpy · scipy · ase · requests 가 있는 python 을 못 찾았다"; exit 2; }

blk() {  # blk '<제목 앞부분>' [n 번째 bash 묶음]
  awk -v h="$1" -v n="${2:-1}" 'index($0, h) == 1 {f=1; next} f && /^## / {exit}
       f && /^```bash$/ {k++; if (k == n) {b=1}; next} b && /^```$/ {exit} b {print}' "$DOC"
}
BA0=$(blk '## 블록 A — gabia'); BB0=$(blk '## 블록 B — kgy')
BL10=$(blk '## L1 — 여기'); BL20=$(blk '## L2 — 여기')
PUSHG=$(blk '### 푸시만 다시' 1); PUSHK=$(blk '### 푸시만 다시' 2)
for v in BA0 BB0 BL10 BL20 PUSHG PUSHK; do
  [ -n "${!v}" ] || { echo "⛔ 노트에서 블록을 못 꺼냈다: $v ($DOC)"; exit 2; }
done

T=$(mktemp -d "${TMPDIR:-/tmp}/s0blk.XXXXXX")
cleanup() { if [ "${KEEP:-0}" = 1 ]; then echo "  (임시 폴더 남김: $T)"; else rm -rf "$T"; fi; }
trap cleanup EXIT
mkdir -p "$T/bin" "$T/tmp" "$T/fixture" "$T/stub/common" "$T/stub/mp" "$T/stub/fc" "$T/py"

# ---------------------------------------------------------------- 가짜 체크포인트
printf 'fake uma-s-1p1 checkpoint bytes (stage0 block test)\n' > "$T/fixture/uma_good.pt"
printf 'some other uma checkpoint bytes\n' > "$T/fixture/uma_other.pt"
FAKE_CK=$(sha256sum < "$T/fixture/uma_good.pt" | cut -c1-64)
SNAP=be2896459a03fcde05e20d2fcefd11f450601fce
SNAP_ALT=ffff0000ffff0000ffff0000ffff0000ffff0000

# ---------------------------------------------------------------- 파이썬 대역
cat > "$T/stub/common/torch.py" <<'EOF'
import os
__version__ = "2.8.0+cu128"
class _Cuda:
    @staticmethod
    def is_available():
        return os.environ.get("FAKE_NO_CUDA") != "1"
    @staticmethod
    def get_device_name(i=0):
        return "NVIDIA GeForce RTX 3090"
cuda = _Cuda()
EOF
mkdir -p "$T/stub/common/huggingface_hub"
echo 'from .file_download import hf_hub_download' > "$T/stub/common/huggingface_hub/__init__.py"
cat > "$T/stub/common/huggingface_hub/file_download.py" <<'EOF'
import glob, os
def hf_hub_download(repo_id, filename, subfolder=None, repo_type=None, revision=None, cache_dir=None, **kw):
    if os.environ.get("HF_HUB_OFFLINE") != "1":
        raise RuntimeError("fake hub: HF_HUB_OFFLINE=1 이 아니면 받으러 나간다 (시험에서는 막는다)")
    base = os.path.join(cache_dir, "models--" + repo_id.replace("/", "--"), "snapshots")
    snaps = sorted(glob.glob(os.path.join(base, "*")))
    if not snaps:
        raise FileNotFoundError(base)
    snap = snaps[-1] if os.environ.get("FAKE_HF_ALT") == "1" else snaps[0]
    p = os.path.join(snap, subfolder, filename) if subfolder else os.path.join(snap, filename)
    if not os.path.exists(p):
        raise FileNotFoundError(p)
    return p
EOF
mkdir -p "$T/stub/common/pymatgen/core" "$T/stub/common/pymatgen/io" "$T/stub/common/pymatgen-2025.10.7.dist-info"
: > "$T/stub/common/pymatgen/__init__.py"; : > "$T/stub/common/pymatgen/io/__init__.py"
printf 'Metadata-Version: 2.1\nName: pymatgen\nVersion: 2025.10.7\n' > "$T/stub/common/pymatgen-2025.10.7.dist-info/METADATA"
cat > "$T/stub/common/pymatgen/core/__init__.py" <<'EOF'
class Structure:
    def __init__(self, cell, symbols, scaled):
        self.cell, self.symbols, self.scaled = cell, symbols, scaled
    def atoms(self):
        from ase import Atoms
        return Atoms(symbols=self.symbols, cell=self.cell, scaled_positions=self.scaled, pbc=True)
    def to(self, filename=None, fmt=None, **kw):
        from ase.io import write
        write(filename, self.atoms(), format="cif")
EOF
cat > "$T/stub/common/pymatgen/io/ase.py" <<'EOF'
class AseAtomsAdaptor:
    @staticmethod
    def get_atoms(structure, **kw):
        return structure.atoms()
EOF
mkdir -p "$T/stub/mp/mp_api" "$T/stub/mp/mp_api-0.45.9.dist-info"
: > "$T/stub/mp/mp_api/__init__.py"
printf 'Metadata-Version: 2.1\nName: mp-api\nVersion: 0.45.9\n' > "$T/stub/mp/mp_api-0.45.9.dist-info/METADATA"
cat > "$T/stub/mp/mp_api/client.py" <<'EOF'
"""가짜 mp_api — 요청은 진짜 requests.Session 을 지나가고 (어댑터만 가짜) 브라우저 UA 가 아니면 403 (Cloudflare 1010 꼴)."""
import json, os, re, subprocess
from urllib.parse import parse_qs, urlparse
import requests
from requests.adapters import BaseAdapter
from requests.models import Response

DBV = "2025.09.25"
_POOL = json.load(open(os.environ["FAKE_MP_POOL"], encoding="utf-8"))
_BUMPED = [False]


def _cur(mid):
    new = os.environ.get("FAKE_MP_LI2S_ID")
    return new if (new and mid == "mp-1153") else mid


def _els(f):
    return set(re.findall(r"[A-Z][a-z]?", f))


def _query(q):
    out = []
    if "chemsys" in q:
        want = set(q["chemsys"].split("-"))
        for d in _POOL:
            if _els(d["formula_pretty"]) == want:
                out.append(dict(d, material_id=_cur(d["material_id"])))
    elif "material_ids" in q:
        ask = q["material_ids"].split(",")
        for d in _POOL:
            if d["material_id"] in ask and not d.get("deprecated"):
                out.append({"material_id": _cur(d["material_id"]), "formula_pretty": d["formula_pretty"]})
    return out


class _Adapter(BaseAdapter):
    def send(self, request, stream=False, timeout=None, verify=True, cert=None, proxies=None):
        r = Response()
        r.request, r.url, r.encoding, r._content_consumed = request, request.url, "utf-8", True
        if not str(request.headers.get("User-Agent", "")).startswith("Mozilla/5.0"):
            r.status_code, r.reason, r._content = 403, "Forbidden", b"error code: 1010"
            return r
        u = urlparse(request.url)
        q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path.rstrip("/").endswith("heartbeat"):
            body = {"db_version": DBV}
        elif "materials/summary" in u.path:
            body = {"data": _query(q)}
        else:
            r.status_code, r.reason, r._content = 404, "Not Found", b"not found"
            return r
        r.status_code, r.reason, r._content = 200, "OK", json.dumps(body).encode()
        r.headers["Content-Type"] = "application/json"
        return r

    def close(self):
        pass


class _Sym:
    def __init__(self, s):
        self.symbol = s


class _Doc:
    def __init__(self, d):
        self.material_id = d["material_id"]
        self.formula_pretty = d["formula_pretty"]
        for k in ("energy_above_hull", "theoretical", "nsites", "deprecated"):
            if k in d:
                setattr(self, k, d[k])
        if "spacegroup" in d:
            self.symmetry = _Sym(d["spacegroup"])
        if "cell" in d:
            from pymatgen.core import Structure
            self.structure = Structure(d["cell"], d["symbols"], d["scaled"])


class _Summary:
    def __init__(self, r):
        self.r = r

    def search(self, chemsys=None, material_ids=None, fields=None, **kw):
        if chemsys is not None:
            if chemsys in os.environ.get("FAKE_MP_FAIL", "").split(","):
                raise RuntimeError(f"fake MP timeout ({chemsys})")
            q = {"chemsys": chemsys}
        else:
            q = {"material_ids": ",".join(material_ids or [])}
        return [_Doc(d) for d in self.r._get("/materials/summary/", q)["data"]]


class _Materials:
    def __init__(self, r):
        self.summary = _Summary(r)


class MPRester:
    def __init__(self, api_key=None, **kw):
        if not api_key:
            raise ValueError("fake MPRester: 키가 없다")
        self.session = requests.Session()
        self.session.mount("https://", _Adapter())
        self.session.headers.update({"x-api-key": api_key, "user-agent": "mp-api/0.45.9 (Linux) Python/3.11"})
        self.materials = _Materials(self)

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.session.close()

    def _get(self, path, params):
        if os.environ.get("FAKE_MP_NOREQ") == "1":          # requests 를 안 지나가는 클라이언트 흉내 (UA 를 못 건다)
            if path.endswith("heartbeat"):
                return {"db_version": DBV}
            return {"data": _query(params)}
        r = self.session.get("https://api.materialsproject.org" + path, params=params)
        if r.status_code != 200:
            raise RuntimeError(f"REST query returned with error status code {r.status_code} on URL {r.url} with message:\n{r.text}")
        return r.json()

    def get_database_version(self):
        s = os.environ.get("FAKE_BUMP")
        if s and not _BUMPED[0]:
            _BUMPED[0] = True
            subprocess.run(["bash", "-c", s], check=True)
        if os.environ.get("FAKE_MP_DBV_FAIL") == "1":
            raise RuntimeError("fake heartbeat failure")
        return self._get("/heartbeat", {})["db_version"]
EOF
mkdir -p "$T/stub/fc/fairchem/core" "$T/stub/fc/fairchem_core-2.19.0.dist-info"
: > "$T/stub/fc/fairchem/__init__.py"
printf 'Metadata-Version: 2.1\nName: fairchem-core\nVersion: 2.19.0\n' > "$T/stub/fc/fairchem_core-2.19.0.dist-info/METADATA"
cat > "$T/stub/fc/fairchem/core/__init__.py" <<'EOF'
"""가짜 fairchem — 진짜처럼 hf_hub_download 로 체크포인트 · 기준 yaml 을 열고 · E(V) 조화 꼴 계산기를 준다."""
import os, subprocess
import numpy as np
from ase.calculators.calculator import Calculator, all_changes
from huggingface_hub import hf_hub_download

_BUMPED = [False]


class _Pred:
    def __init__(self, path, device):
        self.path, self.device = path, device


class _Pretrained:
    @staticmethod
    def get_predict_unit(name, inference_settings="default", overrides=None, device=None,
                         cache_dir=os.path.join(os.path.expanduser("~"), ".cache", "fairchem")):
        assert name == "uma-s-1p1", name
        assert device == "cuda", device
        p = hf_hub_download(repo_id="facebook/UMA", filename="uma-s-1p1.pt", subfolder="checkpoints", cache_dir=cache_dir)
        hf_hub_download(repo_id="facebook/UMA", filename="iso_atom_elem_refs.yaml", subfolder="references", cache_dir=cache_dir)
        open(p, "rb").read(16)
        s = os.environ.get("FAKE_BUMP")
        if s and not _BUMPED[0]:
            _BUMPED[0] = True
            subprocess.run(["bash", "-c", s], check=True)
        return _Pred(p, device)


pretrained_mlip = _Pretrained()


class FAIRChemCalculator(Calculator):
    implemented_properties = ["energy", "forces", "stress"]

    def __init__(self, predictor, task_name=None, **kw):
        assert task_name == "omat", task_name
        super().__init__()
        self.v0 = float(os.environ.get("FAKE_UMA_V0", "48.6"))

    def calculate(self, atoms=None, properties=("energy",), system_changes=all_changes):
        super().calculate(atoms, properties, system_changes)
        nfu = len(self.atoms) / 3.0
        v = self.atoms.get_volume() / nfu
        k = 45.0 / 160.21766208
        e = nfu * (-12.345 + 0.5 * k * (v - self.v0) ** 2 / self.v0)
        dedv = k * (v - self.v0) / self.v0
        self.results = {"energy": e, "forces": np.zeros((len(self.atoms), 3)),
                        "stress": np.array([dedv, dedv, dedv, 0.0, 0.0, 0.0])}
EOF

mkpy() {  # mkpy <경로> <대역 폴더...>
  local p=$1; shift
  local pp; pp=$(IFS=:; echo "$*")
  mkdir -p "$(dirname "$p")"
  printf '#!/usr/bin/env bash\nexport PYTHONPATH=%s\nexec %s "$@"\n' "$pp" "$PY_BIN" > "$p"
  chmod +x "$p"
}
mkpy "$T/py/full" "$T/stub/common" "$T/stub/mp" "$T/stub/fc"
mkpy "$T/py/nomp" "$T/stub/common" "$T/stub/fc"
mkpy "$T/py/nofc" "$T/stub/common" "$T/stub/mp"
ln -s "$PY_BIN" "$T/bin/python3"

# ---------------------------------------------------------------- 가짜 명령 (nvidia-smi · ldd · mpirun · curl)
mkdir -p "$T/fakempi/bin" "$T/fakempi/lib" "$T/fakenv/lib" "$T/fakehpcx/ompi/lib"
: > "$T/fakempi/lib/libmpi.so.40"; : > "$T/fakenv/lib/libnvomp.so"
# kgy 꼴: pw.x 는 자기 MPI (fakempi) 로 빌드 · scalapack 만 hpcx 폴더에서 — 그 폴더에도 libmpi · libopen-rte 가 있고 이름순으로 앞 (fakehpcx < fakempi)
for f in libopen-rte.so.40 libopen-pal.so.40; do : > "$T/fakempi/lib/$f"; done
for f in libmpi.so.40 libopen-rte.so.40 libopen-pal.so.40 libscalapack.so; do : > "$T/fakehpcx/ompi/lib/$f"; done
cat > "$T/bin/nvidia-smi" <<'EOF'
#!/usr/bin/env bash
case "$*" in
  *query-gpu=memory.used,memory.total*)
    u=${FAKE_GPU_USED:-3800}
    if [ -n "${FAKE_GPU_STATE:-}" ]; then
      n=$(cat "$FAKE_GPU_STATE" 2>/dev/null || echo 0); echo $((n + 1)) > "$FAKE_GPU_STATE"
      [ "$n" -ge 1 ] && u=${FAKE_GPU_USED_LATER:-12000}
    fi
    echo "$u, 24576" ;;
  *query-compute-apps*) [ -n "${FAKE_GPU_APPS:-}" ] && printf '%s\n' "$FAKE_GPU_APPS" | tr ';' '\n'; true ;;
  *) echo "fake nvidia-smi" ;;
esac
EOF
cat > "$T/bin/ldd" <<EOF
#!/usr/bin/env bash
f=\${@: -1}
[ -e "\$f" ] || { echo "ldd: \$f: No such file or directory" >&2; exit 1; }
res() { local d; IFS=: read -ra P <<< "\${LD_LIBRARY_PATH:-}"; for d in "\${P[@]}"; do [ -n "\$d" ] && [ -e "\$d/\$1" ] && { echo "\$d/\$1"; return; }; done; echo "\$2/\$1"; }
printf '\tlinux-vdso.so.1 (0x00007ffc00000000)\n'
[ "\${FAKE_LDD_NOMPI:-0}" = 1 ] || printf '\tlibmpi.so.40 => %s (0x00007f0000000001)\n' "\$(res libmpi.so.40 $T/fakempi/lib)"
printf '\tlibscalapack.so => %s (0x00007f0000000006)\n' "\$(res libscalapack.so $T/fakehpcx/ompi/lib)"
printf '\tlibopen-rte.so.40 => %s (0x00007f0000000007)\n' "\$(res libopen-rte.so.40 $T/fakempi/lib)"
printf '\tlibnvomp.so => $T/fakenv/lib/libnvomp.so (0x00007f0000000002)\n'
printf '\tlibgomp.so.1 => /lib/x86_64-linux-gnu/libgomp.so.1 (0x00007f0000000003)\n'
printf '\tlibc.so.6 => /lib/x86_64-linux-gnu/libc.so.6 (0x00007f0000000004)\n'
printf '\t/lib64/ld-linux-x86-64.so.2 (0x00007f0000000005)\n'
EOF
cat > "$T/fakempi/bin/mpirun" <<'EOF'
#!/usr/bin/env bash
[ -n "${OPAL_PREFIX:-}" ] || { echo "fake mpirun: OPAL_PREFIX 없음" >&2; exit 3; }
# 동적 링커 흉내 — libopen-rte.so.40 을 LD_LIBRARY_PATH 순서로 찾는다 (없으면 자기 RUNPATH = ../lib). 자기 빌드 폴더가 아니면
# kgy 12-16 처럼 mpirun 자체가 죽는다 (다른 빌드의 libopen-rte · libopen-pal → NULL 함수 포인터)
own=$(cd "$(dirname "$0")/../lib" && pwd); got=""
IFS=: read -ra P <<< "${LD_LIBRARY_PATH:-}"
for d in "${P[@]}"; do [ -n "$d" ] && [ -e "$d/libopen-rte.so.40" ] && { got=$(cd "$d" && pwd); break; }; done
if [ -n "$got" ] && [ "$got" != "$own" ]; then
  printf '[fake:%s] *** Process received signal ***\n[fake:%s] Signal: Segmentation fault (11)\n[fake:%s] Signal code: Address not mapped (1)\n[fake:%s] Failing at address: (nil)\n[fake:%s] *** End of error message ***\n' $$ $$ $$ $$ $$
  exit 139
fi
a=("$@"); i=0
while [ $i -lt ${#a[@]} ]; do case "${a[$i]}" in --oversubscribe) i=$((i + 1));; -np) i=$((i + 2));; *) break;; esac; done
exec "${a[@]:$i}"
EOF
cat > "$T/bin/curl" <<'EOF'
#!/usr/bin/env bash
[ "${FAKE_CURL_FAIL:-0}" = 1 ] && { echo "curl: (6) Could not resolve host" >&2; exit 6; }
out=""; ua=""; prev=""
for x in "$@"; do [ "$prev" = "-o" ] && out=$x; [ "$prev" = "-A" ] && ua=$x; prev=$x; done
case "$ua" in Mozilla/5.0*) ;; *) echo "curl: (22) The requested URL returned error: 403" >&2; exit 22;; esac
cp "${FAKE_TGZ:?}" "$out"
EOF
cat > "$T/fixture/pwx" <<'EOF'
#!/usr/bin/env bash
[ "${OMP_NUM_THREADS:-}" = 1 ] || { echo "libgomp: TODO"; exit 1; }
cat <<'OUT'

     Program PWSCF v.7.4.1 starts on 15Dec2026 at 12: 0: 0

     This program is part of the open-source Quantum ESPRESSO suite
     GPU acceleration is ACTIVE.  1 visible GPUs per MPI rank

 %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
     Error in routine read_namelists (1):
     bad line in namelist &control: "" (error could be in the previous line)
 %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
OUT
exit 1
EOF
cat > "$T/fixture/bump.sh" <<'EOF'
#!/usr/bin/env bash
# 다른 기계 (또는 다른 세션) 가 블록이 도는 사이에 같은 가지에 푸시한 것을 흉내 낸다 — 블록의 받기 → 얹기 → 푸시를 시험한다
set -e
d=$(mktemp -d "${TMPDIR:-/tmp}/bump.XXXXXX")
git clone -q --shared "$1" "$d/w"
cd "$d/w" && git checkout -q claude/friendly-meitner-lldvar
mkdir -p docs/bump && echo "$2" > "docs/bump/$2.txt" && git add docs/bump
git -c user.name=other -c user.email=o@o commit -q -m "other agent: $2"
git push -q origin HEAD:claude/friendly-meitner-lldvar
EOF
chmod +x "$T/bin/nvidia-smi" "$T/bin/ldd" "$T/fakempi/bin/mpirun" "$T/bin/curl" "$T/fixture/pwx" "$T/fixture/bump.sh"

# ---------------------------------------------------------------- PP · GBRV 묶음 · MP 풀
git -C "$REPO" show "HEAD:$PP1009/li_pbe_v1.4.uspp.F.UPF" > "$T/fixture/li.UPF"
git -C "$REPO" show "HEAD:$PP1009/s_pbe_v1.4.uspp.F.UPF" > "$T/fixture/s.UPF"
fake_upf() { printf '<UPF version="2.0.1">\n<PP_INFO>fake %s for block test</PP_INFO>\n<PP_HEADER element="%s"/>\n</UPF>\n' "$2" "$1"; }
mk_tgz() {  # mk_tgz <out.tar.gz> <li 를 바꿀까 0|1>
  local d; d=$(mktemp -d "$T/tgz.XXXXXX")
  mkdir -p "$d/all_pbe_UPF_v1.5"
  cp "$T/fixture/li.UPF" "$d/all_pbe_UPF_v1.5/li_pbe_v1.4.uspp.F.UPF"
  [ "$2" = 1 ] && echo "<!-- changed -->" >> "$d/all_pbe_UPF_v1.5/li_pbe_v1.4.uspp.F.UPF"
  cp "$T/fixture/s.UPF" "$d/all_pbe_UPF_v1.5/s_pbe_v1.4.uspp.F.UPF"
  fake_upf Cu "GBRV cu v1.2" > "$d/all_pbe_UPF_v1.5/cu_pbe_v1.2.uspp.F.UPF"
  fake_upf I "GBRV i v1" > "$d/all_pbe_UPF_v1.5/i_pbe_v1.uspp.F.UPF"
  fake_upf In "GBRV in v1.4" > "$d/all_pbe_UPF_v1.5/in_pbe_v1.4.uspp.F.UPF"
  fake_upf Se "GBRV se v1" > "$d/all_pbe_UPF_v1.5/se_pbe_v1.uspp.F.UPF"
  fake_upf Zr "GBRV zr v1 (tar)" > "$d/all_pbe_UPF_v1.5/zr_pbe_v1.uspp.F.UPF"
  fake_upf Cl "GBRV cl v1.2" > "$d/all_pbe_UPF_v1.5/cl_pbe_v1.2.uspp.F.UPF"
  tar -czf "$1" -C "$d" all_pbe_UPF_v1.5 && rm -rf "$d"
}
mk_tgz "$T/fixture/gbrv_good.tar.gz" 0
mk_tgz "$T/fixture/gbrv_badli.tar.gz" 1
mk_pp() {  # mk_pp <변형 all|nocui|zr2> <폴더>
  rm -rf "$2"; mkdir -p "$2"
  cp "$T/fixture/li.UPF" "$2/li_pbe_v1.4.uspp.F.UPF"; cp "$T/fixture/s.UPF" "$2/s_pbe_v1.4.uspp.F.UPF"
  fake_upf Zr "gabia Zr v1 ([혁주] 11-16)" > "$2/Zr_pbe_v1.uspp.F.UPF"
  fake_upf Se "gabia se v1" > "$2/se_pbe_v1.uspp.F.UPF"
  fake_upf Cl "gabia cl v1.2" > "$2/cl_pbe_v1.2.uspp.F.UPF"
  fake_upf Ag "ONCV" > "$2/Ag_ONCV_PBE-1.0.upf"
  fake_upf Nd "psl" > "$2/Nd.pbe-spdn-kjpaw_psl.1.0.0.UPF"
  case "$1" in
    all|zr2) fake_upf Cu "gabia cu v1.2" > "$2/cu_pbe_v1.2.uspp.F.UPF"; fake_upf I "gabia i v1" > "$2/i_pbe_v1.uspp.F.UPF" ;;
    nocui) fake_upf Cu "psl" > "$2/Cu.pbe-dn-kjpaw_psl.1.0.0.UPF"; fake_upf I "psl" > "$2/I.pbe-n-kjpaw_psl.0.2.UPF" ;;
  esac
  [ "$1" = zr2 ] && fake_upf Zr "gabia zr other" > "$2/zr_pbe_v1.uspp.F.UPF"
  return 0
}
git -C "$REPO" show "HEAD:$MAN" > "$T/fixture/manifest.json"
git -C "$REPO" show "HEAD:$HOSTOUT" > "$T/fixture/host.out"
"$PY_BIN" - "$T/fixture/manifest.json" "$T/fixture/host.out" "$T/fixture/mp_pool.json" <<'PY' || { echo "⛔ MP 풀 만들기 실패"; exit 2; }
import json, sys
from ase.io import read
man = json.load(open(sys.argv[1], encoding="utf-8"))
host = read(sys.argv[2], format="espresso-out", index=-1)
els = sorted({e for cs in man["mp_snapshot"]["chemsys"] for e in cs.split("-")})
fcc = [[0.0, 2.0, 2.0], [2.0, 0.0, 2.0], [2.0, 2.0, 0.0]]
pool = []
for n, e in enumerate(els, start=1001):
    pool.append({"material_id": "mp-aaaseaaa" if e == "Se" else f"mp-{n}", "formula_pretty": e, "energy_above_hull": 0.0,
                 "theoretical": False, "nsites": 1, "deprecated": False, "spacegroup": "Fm-3m",
                 "cell": fcc, "symbols": [e], "scaled": [[0.0, 0.0, 0.0]]})
li2s = {"formula_pretty": "Li2S", "nsites": 3, "spacegroup": "Fm-3m", "cell": host.cell.array.tolist(),
        "symbols": host.get_chemical_symbols(), "scaled": host.get_scaled_positions().tolist()}
pool.append(dict(li2s, material_id="mp-1153", energy_above_hull=0.0, theoretical=False, deprecated=False))
pool.append(dict(li2s, material_id="mp-99999", energy_above_hull=0.05, theoretical=True, deprecated=True))
pool.append({"material_id": "mp-995393", "formula_pretty": "LiS4", "energy_above_hull": 0.25, "theoretical": True, "nsites": 5,
             "deprecated": False, "spacegroup": "P1", "cell": [[6.0, 0, 0], [0, 6.0, 0], [0, 0, 6.0]],
             "symbols": ["Li", "S", "S", "S", "S"], "scaled": [[0, 0, 0], [0.3, 0, 0], [0, 0.3, 0], [0, 0, 0.3], [0.3, 0.3, 0.3]]})
pool.append({"material_id": "mp-1186", "formula_pretty": "ZrS2", "energy_above_hull": 0.0, "theoretical": False, "nsites": 3,
             "deprecated": False, "spacegroup": "P-3m1", "cell": [[3.66, 0, 0], [-1.83, 3.17, 0], [0, 0, 5.83]],
             "symbols": ["Zr", "S", "S"], "scaled": [[0, 0, 0], [1 / 3, 2 / 3, 0.25], [2 / 3, 1 / 3, 0.75]]})
# 12-16 gabia 실측: MP formula_pretty 는 괄호 배수를 준다 (Li(ZrS2)2 등 여섯) — 블록 A → L1 mp-fill 이 그 꼴을 지나가는지 (가짜 id)
pool.append({"material_id": "mp-77701", "formula_pretty": "Li(ZrS2)2", "energy_above_hull": 0.02, "theoretical": True, "nsites": 7,
             "deprecated": False, "spacegroup": "P1", "cell": [[6.0, 0, 0], [0, 6.0, 0], [0, 0, 6.0]],
             "symbols": ["Li", "Zr", "Zr", "S", "S", "S", "S"],
             "scaled": [[0, 0, 0], [0.5, 0, 0], [0, 0.5, 0], [0.25, 0.25, 0.25], [0.75, 0.25, 0.25], [0.25, 0.75, 0.25], [0.25, 0.25, 0.75]]})
json.dump(pool, open(sys.argv[3], "w", encoding="utf-8"), indent=1)
PY

# ---------------------------------------------------------------- 시험 원격 (슬림 트리 · 진짜 저장소 객체는 읽기만)
GCD=$(git -C "$REPO" rev-parse --path-format=absolute --git-common-dir)
HEAD_SHA=$(git -C "$REPO" rev-parse HEAD)
mk_base() {  # mk_base <bare 경로> [카드 바꿈 0|1]
  local O=$1 touch=${2:-0} idx bl tree c
  idx=$(mktemp "$T/idx.XXXXXX"); rm -f "$idx"
  git init -q --bare "$O" || return 1
  echo "$GCD/objects" > "$O/objects/info/alternates"
  GIT_INDEX_FILE=$idx git --git-dir="$O" read-tree --empty || return 1
  git -C "$REPO" ls-tree -r "$HEAD_SHA" -- tools/doping tools/cascade tools/sei tools/lib/qe_gpu_runtime.sh "$CARD" "$LEDGER" db/governance/decisions.json \
      db/inputs/li2s_cathode_doping_stage0_2026_12_08 db/inputs/li2s_neb_cellconv_2026_10_09 kb/reviews/claude_FE_evidence_2026_12_08 \
    | GIT_INDEX_FILE=$idx git --git-dir="$O" update-index --index-info || return 1
  git -C "$REPO" show "$HEAD_SHA:$LEDGER" | "$PY_BIN" -c 'import json,sys; d=json.load(sys.stdin); d["기준_체크포인트"]["sha256"]=sys.argv[1]; print(json.dumps(d, ensure_ascii=False, indent=2))' "$FAKE_CK" > "$T/ledger_fake.json" || return 1
  bl=$(git --git-dir="$O" hash-object -w "$T/ledger_fake.json") || return 1
  printf '100644 %s\t%s\n' "$bl" "$LEDGER" | GIT_INDEX_FILE=$idx git --git-dir="$O" update-index --index-info || return 1
  if [ "$touch" = 1 ]; then
    { git -C "$REPO" show "$HEAD_SHA:$CARD"; echo; } > "$T/card_touched.json"
    bl=$(git --git-dir="$O" hash-object -w "$T/card_touched.json") || return 1
    printf '100644 %s\t%s\n' "$bl" "$CARD" | GIT_INDEX_FILE=$idx git --git-dir="$O" update-index --index-info || return 1
  fi
  tree=$(GIT_INDEX_FILE=$idx git --git-dir="$O" write-tree) || return 1
  c=$(GIT_AUTHOR_NAME=t GIT_AUTHOR_EMAIL=t@t GIT_COMMITTER_NAME=t GIT_COMMITTER_EMAIL=t@t \
      GIT_AUTHOR_DATE='2026-12-15T00:00:00+0900' GIT_COMMITTER_DATE='2026-12-15T00:00:00+0900' \
      git --git-dir="$O" commit-tree "$tree" -m "stage0 block test base") || return 1
  git --git-dir="$O" update-ref "refs/heads/$BR" "$c" && git --git-dir="$O" symbolic-ref HEAD "refs/heads/$BR"
  rm -f "$idx"
}
mk_base "$T/base.git" 0 || { echo "⛔ 시험 원격 만들기 실패"; exit 2; }
mk_base "$T/base_card.git" 1 || { echo "⛔ 시험 원격 (카드 바뀜) 만들기 실패"; exit 2; }

tip() { git --git-dir="$1" rev-parse -q --verify "refs/heads/$BR" 2>/dev/null; }
last_mark() { grep -a '^== ' "$1" | tail -n 1; }
newout() { local n; n=$(find "$1" -maxdepth 1 -name 'out*.txt' 2>/dev/null | wc -l); echo "$1/out$((n + 1)).txt"; }
ENV_BASE=(LANG=C.UTF-8 LC_ALL=C.UTF-8 GIT_CONFIG_NOSYSTEM=1 TMPDIR="$T/tmp"
          FAKE_MP_POOL="$T/fixture/mp_pool.json" FAKE_TGZ="$T/fixture/gbrv_good.tar.gz")

# ---------------------------------------------------------------- 블록 돌리기
run_A() {  # run_A <블록> <case> <원격> <python 대역 full|nomp> <PP 변형 all|nocui|zr2|none> [ENV=값 ...]
  local blk=$1 cid=$2 origin=$3 pyw=$4 ppv=$5; shift 5
  local C=$T/$cid; local G=$C/g
  mkdir -p "$G/data/work" "$G/root"
  [ -e "$C/origin.git" ] || git clone -q --bare --shared "$origin" "$C/origin.git" || return 9
  [ -d "$G/data/work/repo" ] || git clone -q --shared --no-checkout "$C/origin.git" "$G/data/work/repo" || return 9
  if [ "$ppv" = none ]; then rm -rf "$G/data/work/pseudo"; else mk_pp "$ppv" "$G/data/work/pseudo"; fi
  printf '[user]\n\tname = gabia test\n\temail = g@t\n' > "$G/root/.gitconfig"
  blk=${blk//"PY=/data/apps/miniforge3/envs/uma/bin/python"/"PY=$T/py/$pyw"}
  blk=${blk//"/data/work"/"$G/data/work"}
  LAST_OUT=$(newout "$C"); LAST_C=$C; LAST_ORIGIN=$C/origin.git; LAST_HOME=$G/root
  ( cd "$G/root" && env -i HOME="$G/root" PATH="$T/bin:/usr/local/bin:/usr/bin:/bin" "${ENV_BASE[@]}" \
      MP_API_KEY="$SECRET" "$@" bash -c "$blk" ) > "$LAST_OUT" 2>&1
  LAST_RC=$?
  if [ "${VERBOSE:-0}" = 1 ]; then echo "--- $cid A (rc=$LAST_RC) ---"; cat "$LAST_OUT"; fi
  return 0
}
mk_kgy_home() {  # mk_kgy_home <HOME> <origin> <python 대역 full|nofc>
  local H=$1
  mkdir -p "$H/apps/qe-7.4.1-gpu/bin" "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/checkpoints" \
           "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/references"
  if [ ! -d "$H/lldvar" ]; then  # kgy 실제 꼴 — ~/lldvar 는 메인 체크아웃의 linked worktree (.git 이 파일 · FETCH_HEAD 는 worktree 마다)
    git clone -q --shared --no-checkout "$2" "$H/Yonghoon-DEM-DFT" || return 9
    git -C "$H/Yonghoon-DEM-DFT" worktree add -q --detach --no-checkout "$H/lldvar" HEAD || return 9
    [ -f "$H/lldvar/.git" ] || return 9
  fi
  mkpy "$H/apps/miniforge3/envs/uma/bin/python" "$T/stub/common" "$T/stub/mp" $([ "$3" = full ] && echo "$T/stub/fc")
  cp "$T/fixture/pwx" "$H/apps/qe-7.4.1-gpu/bin/pw.x"
  cp "$T/fixture/uma_good.pt" "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/checkpoints/uma-s-1p1.pt"
  echo "fake refs" > "$H/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/references/iso_atom_elem_refs.yaml"
  printf '[user]\n\tname = kgy test\n\temail = k@t\n' > "$H/.gitconfig"
}
run_B() {  # run_B <블록> <case> <원격> <python 대역 full|nofc> <준비 함수> [ENV=값 ...]
  local blk=$1 cid=$2 origin=$3 pyw=$4 prep=$5; shift 5
  local C=$T/$cid; local H=$C/k/home
  [ -e "$C/origin.git" ] || git clone -q --bare --shared "$origin" "$C/origin.git" || return 9
  [ -d "$H" ] || mk_kgy_home "$H" "$C/origin.git" "$pyw" || return 9
  $prep "$H" "$C"
  blk=${blk//"CK=$CK_REAL"/"CK=$FAKE_CK"}
  LAST_OUT=$(newout "$C"); LAST_C=$C; LAST_ORIGIN=$C/origin.git; LAST_HOME=$H
  ( cd "$H" && env -i HOME="$H" PATH="$T/bin:/usr/local/bin:/usr/bin:/bin" "${ENV_BASE[@]}" "$@" bash -c "$blk" ) > "$LAST_OUT" 2>&1
  LAST_RC=$?
  if [ "${VERBOSE:-0}" = 1 ]; then echo "--- $cid B (rc=$LAST_RC) ---"; cat "$LAST_OUT"; fi
  return 0
}
run_L() {  # run_L <블록> <case> <준비 함수>
  local blk=$1 cid=$2 prep=$3
  local C=$T/$cid
  mkdir -p "$C/home"
  [ -d "$C/local" ] || git clone -q --shared "$CHAIN_DIR/origin.git" "$C/local" || return 9
  $prep "$C/local"
  LAST_OUT=$(newout "$C"); LAST_C=$C
  ( cd "$C/local" && env -i HOME="$C/home" PATH="$T/bin:/usr/local/bin:/usr/bin:/bin" "${ENV_BASE[@]}" bash -c "$blk" ) > "$LAST_OUT" 2>&1
  LAST_RC=$?
  if [ "${VERBOSE:-0}" = 1 ]; then echo "--- $cid L (rc=$LAST_RC) ---"; cat "$LAST_OUT"; fi
  return 0
}

# ---------------------------------------------------------------- 판정
OK=0; FAIL=0
want() { [ -z "${ONLY:-}" ] && return 0; case " $ONLY " in *" $1 "*) return 0;; *) return 1;; esac; }
say() { if [ "$2" = 0 ]; then OK=$((OK + 1)); [ "$MODE" = test ] && echo "  ✓ $1"; else FAIL=$((FAIL + 1)); [ "$MODE" = test ] && echo "  ✗ $1"; fi; }
gfile() { git --git-dir="$1" cat-file -e "$2:$3" 2>/dev/null; }

pos_A() {  # pos_A <원격> <푸시 전 끝> — 올라간 원자료 · 키 값 없음 · 홈 경로 없음 · UA 고정 요청 > 0
  local O=$1 before=$2 after f
  after=$(tip "$O")
  [ -n "$after" ] && [ "$after" != "$before" ] || return 1
  grep -aq '^== 끝' "$LAST_OUT" && ! grep -aq '⛔' "$LAST_OUT" || return 1
  for f in mp/manifest_shell.json mp/structures_summary_shell.json pp_pick.json mp_id_check.json software_gabia.json SHA256SUMS; do
    gfile "$O" "$after" "$RAW/gabia/$f" || return 1
  done
  gfile "$O" "$after" "$PPD/SHA256SUMS" || return 1
  [ "$(git --git-dir="$O" ls-tree --name-only "$after" "$PPD/" | grep -ci '\.upf$')" = 6 ] || return 1
  ! git --git-dir="$O" grep -q -e "$SECRET" "$after" -- db docs >/dev/null 2>&1 || return 1
  ! git --git-dir="$O" grep -q -F -e "$LAST_HOME" "$after" -- db >/dev/null 2>&1 || return 1
  ! grep -aq "$SECRET" "$LAST_OUT" || return 1
  grep -aqE 'UA 고정 요청 [1-9][0-9]* 건' "$LAST_OUT" || return 1
}
pos_B() {  # pos_B <원격> <푸시 전 끝> — 올라간 원자료 · 체크포인트 상대경로 · 홈 경로 없음
  local O=$1 before=$2 after f
  after=$(tip "$O")
  [ -n "$after" ] && [ "$after" != "$before" ] || return 1
  grep -aq '^== 끝' "$LAST_OUT" && ! grep -aq '⛔' "$LAST_OUT" && ! grep -aq '⚠' "$LAST_OUT" || return 1
  grep -aq 'Program PWSCF v.7.4.1' "$LAST_OUT" || return 1
  for f in prim_cell_uma.json ev7_uma.json uma_host_relax.json software_kgy.json SHA256SUMS; do
    gfile "$O" "$after" "$RAW/kgy/$f" || return 1
  done
  ! git --git-dir="$O" grep -q -F -e "$LAST_HOME" "$after" -- db >/dev/null 2>&1 || return 1
  [ -f "$LAST_HOME/lldvar/.git" ] && [ -f "$LAST_HOME/work/wt_li2s_s0/.git" ] || return 1   # linked worktree 경로를 탔나
  git -C "$LAST_HOME/Yonghoon-DEM-DFT" worktree list --porcelain | grep -qx "worktree $LAST_HOME/work/wt_li2s_s0" || return 1
  git --git-dir="$O" show "$after:$RAW/kgy/software_kgy.json" | "$PY_BIN" -c '
import json, sys
d = json.load(sys.stdin); ck = d["uma_checkpoint"]
assert ck["sha256"] == sys.argv[1], ck
assert ck["file"] == ".cache/fairchem/models--facebook--UMA/snapshots/" + sys.argv[2] + "/checkpoints/uma-s-1p1.pt", ck
assert d["qe"] == "7.4.1" and d["fairchem"] == "2.19.0" and d["ase"], d' "$FAKE_CK" "$SNAP" 2>/dev/null || return 1
}
neg() {  # neg <기대 마지막 '==' 줄 앞부분> <기대 무늬 (grep -E)> <원격> <푸시 전 끝>
  [ "$(tip "$3")" = "$4" ] || return 1
  grep -aq '⛔' "$LAST_OUT" || return 1
  grep -aqE "$2" "$LAST_OUT" || return 1
  case "$(last_mark "$LAST_OUT")" in "$1"*) ;; *) return 1;; esac
  ! grep -aq '^== 끝' "$LAST_OUT" || return 1
  ! grep -aq "$SECRET" "$LAST_OUT"
}

# ---------------------------------------------------------------- 사슬 (원격 하나에 B → A → L1 → L2)
declare -A CHAIN_ST
CHAIN_DIR=""
ensure_chain() {  # ensure_chain <A> <B> — 블록 쌍마다 한 번 만든다 (L 시험의 밑 · 둘 다 도는 중에 남의 푸시가 끼어든다)
  local key b0 b1
  key=$(printf '%s\n%s' "$1" "$2" | sha256sum | cut -c1-12)
  CHAIN_DIR=$T/chain_$key
  case "${CHAIN_ST[$key]:-}" in ok) return 0;; bad) return 1;; esac
  CHAIN_ST[$key]=bad
  mkdir -p "$CHAIN_DIR"
  git clone -q --bare --shared "$T/base.git" "$CHAIN_DIR/origin.git" || return 1
  b0=$(tip "$CHAIN_DIR/origin.git")
  run_B "$2" "chain_$key" "$CHAIN_DIR/origin.git" full prep_none FAKE_BUMP="bash $T/fixture/bump.sh $CHAIN_DIR/origin.git kgy-mid"
  pos_B "$CHAIN_DIR/origin.git" "$b0" || return 1
  b1=$(tip "$CHAIN_DIR/origin.git")
  run_A "$1" "chain_$key" "$CHAIN_DIR/origin.git" full nocui FAKE_MP_LI2S_ID=mp-aaali2sa \
        FAKE_BUMP="bash $T/fixture/bump.sh $CHAIN_DIR/origin.git gabia-mid"
  pos_A "$CHAIN_DIR/origin.git" "$b1" || return 1
  CHAIN_ST[$key]=ok
}

prep_none() { :; }
prep_badck() { cp "$T/fixture/uma_other.pt" "$1/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP/checkpoints/uma-s-1p1.pt"; }
prep_altsnap() {
  mkdir -p "$1/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP_ALT/checkpoints" "$1/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP_ALT/references"
  cp "$T/fixture/uma_other.pt" "$1/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP_ALT/checkpoints/uma-s-1p1.pt"
  echo "fake refs" > "$1/.cache/fairchem/models--facebook--UMA/snapshots/$SNAP_ALT/references/iso_atom_elem_refs.yaml"
}
prep_nopwx() { rm -f "$1/apps/qe-7.4.1-gpu/bin/pw.x"; }
prep_gpustate() { rm -f "$2/gpu_state"; }
prepL_card() { echo >> "$1/$CARD"; }
prepL_ev7() {
  "$PY_BIN" - "$1/$RAW/kgy/ev7_uma.json" <<'PY'
import json, sys
p = sys.argv[1]; d = json.load(open(p, encoding="utf-8")); d["energies_eV"][3] += 1e-4
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
PY
}
prepL_noconv() {
  "$PY_BIN" - "$1/$RAW/kgy/uma_host_relax.json" <<'PY'
import json, sys
p = sys.argv[1]; d = json.load(open(p, encoding="utf-8")); d["relax"]["converged"] = False
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
PY
  ( cd "$1/$RAW/kgy" && sha256sum $(ls | grep -v '^SHA256SUMS$') > SHA256SUMS )
}
prepL_nocu() { rm -f "$1/$PPD/cu_pbe_v1.2.uspp.F.UPF"; ( cd "$1/$PPD" && sha256sum $(ls | grep -v '^SHA256SUMS$') > SHA256SUMS ); }
negL() {  # negL <기대 마지막 '== L1' 줄 앞부분> <기대 무늬> — rc ≠ 0 · 원본 매니페스트 그대로
  [ "$LAST_RC" != 0 ] || return 1
  grep -aqE "$2" "$LAST_OUT" || return 1
  case "$(last_mark "$LAST_OUT")" in "$1"*) ;; *) return 1;; esac
  ! grep -aq '^== L1 끝' "$LAST_OUT" || return 1
  [ "$(sha256sum < "$LAST_C/local/$MAN" | cut -c1-64)" = "$MAN_SHA" ]
}

run_suite() {  # run_suite <A> <B> <L1> <L2>
  local BA=$1 BB=$2 BL1=$3 BL2=$4 b0
  OK=0; FAIL=0

  if want s01; then
    local l1a l1b; l1a=$(head -n 1 <<< "$BA"); l1b=$(head -n 1 <<< "$BB")
    [[ $l1a == "set +H; "* ]] && [[ $l1a == *검사용* ]] && [[ $l1a == *"run 아님"* ]] && [[ $l1a == *"자동 종료"* ]] \
      && [[ $l1b == "set +H; "* ]] && [[ $l1b == *검사용* ]] && [[ $l1b == *"run 아님"* ]] && [[ $l1b == *"자동 종료"* ]] \
      && [ "$(head -n 1 <<< "$BL1")" = "set +H" ] && [ "$(head -n 1 <<< "$BL2")" = "set +H" ]
    say "[구조 s01] 블록 넷 첫 줄 set +H · A · B 첫 줄 '검사용 … run 아님 … 자동 종료'" $?
  fi
  if want s02; then
    ! grep -nE '/home/|root@|kgy@|[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}' "$DOC" \
      && ! grep -qE 'pkill|killall|pgrep' <<< "$BA$BB$BL1$BL2" \
      && [ "$(grep -oE '\$\{?MP_API_KEY[^ "]*' <<< "$BA" | sort -u)" = '${MP_API_KEY:-}${PMG_MAPI_KEY:-}' ]
    say "[구조 s02] 노트에 주소 · 계정 · 홈 경로 없음 · 이름으로 죽이기 없음 · 키 값은 빈칸 검사로만 (찍지 않는다)" $?
  fi
  if want s03; then
    [ "$(grep -c 'git push' <<< "$BA")" = 1 ] && [ "$(grep -c 'git push' <<< "$BB")" = 1 ] \
      && [[ $(tail -n 1 <<< "$BA") == *'git push origin HEAD:$B || echo "⛔ 멈췄다'* ]] \
      && [[ $(tail -n 1 <<< "$BB") == *'git push origin HEAD:$B || echo "⛔ 멈췄다'* ]] \
      && [ "$(wc -l <<< "$PUSHG")" = 1 ] && [ "$(wc -l <<< "$PUSHK")" = 1 ] \
      && [[ $PUSHG == *"git push origin HEAD:$BR" ]] && [[ $PUSHK == *"git push origin HEAD:$BR" ]] \
      && ! grep -q 'git push' <<< "$BL1$BL2"
    say "[구조 s03] 푸시는 A · B 마지막 줄의 마지막 명령 (뒤에 줄 없음) · '푸시만 다시' 둘은 한 줄 · L 에는 푸시 없음" $?
  fi
  if want s04; then
    local okp=0 s
    for s in 49cc63fa8e8fe3d447fd7eb934569b6469ef1ffb994837aba27d900433273914 9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095 \
             59d0cad60e9631230d028297e053dbb3f43f704decbe13e83fe3c8511d6006fa 0369973016775f06511149da2778d2c6ffb85878a0ff239799dc60f540af6580 \
             40306eaea0ed76d733d9fd46c8c9cff920bdc71f79de9d1107385433e1200163 fbf62b7ec9744fed9309d9684901e1ee2e4bb40904cb91c3ec4994fc3cf7a464 \
             "$CARD_SHA" "$MAN_SHA" 02cc4b3810e28a43b570277840d9631ca24f634d922928200c047b72c0a86bf5 84ad731864187f416f714e961c3ad2f04dcbf811618e724d277885c18cb470df; do
      grep -q "$s  " <<< "$BA" || okp=1
    done
    for s in 49cc63fa8e8fe3d447fd7eb934569b6469ef1ffb994837aba27d900433273914 9a574b8114f185fd217be6aaf574318379cb0ea220f527d54e580a129a536095 \
             7f6d083256aeff1c20549a2a926b9ac3d93eea68fe938d4295098d0c2de2a78a f7ccf0edf3572e62b318e8b6166cec2365337e23fef10eeecb1940bd0fbb9e05 \
             "$CARD_SHA" "$MAN_SHA" 0bcb294b19b23c240c1b1a881277cee52d50d843493ac92b0b20388a1ff1f18e \
             de3a046e8955264404b1c1056a46b08d1850a88d0e175f512962f7b2d0559b53; do
      grep -q "$s  " <<< "$BB" || okp=1
    done
    for s in "$MAN_SHA" "$CARD_SHA" 49cc63fa8e8fe3d447fd7eb934569b6469ef1ffb994837aba27d900433273914; do grep -q "$s  " <<< "$BL1" || okp=1; done
    grep -q "CK=$CK_REAL;" <<< "$BB" || okp=1
    [ "$(git -C "$REPO" show "HEAD:$LEDGER" | "$PY_BIN" -c 'import json,sys; print(json.load(sys.stdin)["기준_체크포인트"]["sha256"])')" = "$CK_REAL" ] || okp=1
    [ "$(git -C "$REPO" show "HEAD:$CARD" | sha256sum | cut -c1-64)" = "$CARD_SHA" ] || okp=1
    [ "$(git -C "$REPO" show "HEAD:$MAN" | sha256sum | cut -c1-64)" = "$MAN_SHA" ] || okp=1
    [ "$okp" = 0 ]
    say "[구조 s04] 지문 A 열 · B 여덟 (QE 런타임 함수 포함) · L1 셋 · CK = 원장 기준 해시 · 저장소 HEAD 의 카드 · 매니페스트 = 지문" $?
  fi
  if want s05; then
    grep -q -- '--window 0.10' <<< "$BA" && ! grep -qE 'nvidia-smi|pw\.x|s0_kgy' <<< "$BA" \
      && grep -q 'HF_HUB_OFFLINE=1 timeout 900' <<< "$BB" && grep -q 'OMP_NUM_THREADS=1 timeout 60' <<< "$BB" \
      && grep -q '^ && gpu_free && ( cd $HOME && HF_HUB_OFFLINE=1' <<< "$BB" \
      && grep -q 'git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD' <<< "$BA" \
      && grep -q 'git -C $W fetch -q origin $B && git -C $W checkout -q --detach FETCH_HEAD; else git -C $MAIN fetch -q origin $B && git -C $MAIN worktree add -q --detach $W FETCH_HEAD' <<< "$BB"
    say "[구조 s05] A = 창 0.10 · GPU · pw.x 없음 / B = UMA 직전 GPU 다시 · HF 끔 · OMP 1 / worktree 받기 꼴 (FETCH_HEAD 를 받은 곳에서 쓴다)" $?
  fi
  if want s06; then  # 12-16 kgy ⑤ 멈춤 — QE 런타임은 공용 함수 하나로만 (블록이 LD_LIBRARY_PATH 를 직접 짓지 않는다)
    grep -q "^ && ( cd \$R && \. \$W/tools/lib/qe_gpu_runtime.sh '' && { qe_gpu_setup \$PWX > qe_runtime.log 2>&1" <<< "$BB" \
      && grep -q 'timeout 60 $QE_GPU_MPIRUN --oversubscribe -np 1 $PWX -nk 1 -in empty.in' <<< "$BB" \
      && ! grep -qE 'LD_LIBRARY_PATH=|OPAL_PREFIX=|sort -u \| tr' <<< "$BB"
    say "[구조 s06] B ⑤ = 공용 함수 qe_gpu_setup (libmpi 폴더 먼저) · 블록이 LD_LIBRARY_PATH · OPAL_PREFIX 를 직접 짓지 않음" $?
  fi

  if want pA1; then
    rm -rf "$T/c_pA1"; b0=$(tip "$T/base.git")
    run_A "$BA" c_pA1 "$T/base.git" full all
    pos_A "$LAST_ORIGIN" "$b0" && grep -aq 'mp-1153 → mp-1153' "$LAST_OUT" && ! grep -aq 'GBRV 배포 묶음 받기' "$LAST_OUT" \
      && grep -aq 'mp-fill 시험 (사본) 통과' "$LAST_OUT"
    say "[양성 pA1] A — gabia 폴더에 넷 다 · MP 32 계 · mp-fill 시험 통과 · 키 값 · 홈 경로 안 남김 · 푸시" $?
  fi
  if want pA2; then
    rm -rf "$T/c_pA2"; b0=$(tip "$T/base.git")
    run_A "$BA" c_pA2 "$T/base.git" full nocui
    pos_A "$LAST_ORIGIN" "$b0" && grep -aq 'GBRV 배포 묶음 받기' "$LAST_OUT" \
      && git --git-dir="$LAST_ORIGIN" show "$(tip "$LAST_ORIGIN"):$RAW/gabia/pp_pick.json" | grep -q '"source": "GBRV https://'
    say "[양성 pA2] A — Cu · I 가 GBRV 꼴이 아님 → GBRV 묶음 (Li · S 대조 통과) 에서 둘만" $?
  fi
  if want pB1; then
    rm -rf "$T/c_pB1"; b0=$(tip "$T/base.git")
    run_B "$BB" c_pB1 "$T/base.git" full prep_none FAKE_GPU_APPS="2468, 300"
    pos_B "$LAST_ORIGIN" "$b0" && grep -aq '이완 수렴 True' "$LAST_OUT" && grep -aq "B₀ 미리 보기 {'status': 'ok'" "$LAST_OUT"
    say "[양성 pB1] B — 작은 계산 프로세스 (300 MiB) 는 지나감 · 이완 수렴 · 7 점 · B₀ 미리 보기 ok · 체크포인트 상대경로 · 푸시" $?
  fi
  if want pC; then
    local okc=1
    if ensure_chain "$BA" "$BB"; then
      rm -rf "$T/pC"; run_L "$BL1" pC prep_none; local l1rc=$LAST_RC l1out=$LAST_OUT
      run_L "$BL2" pC prep_none
      [ "$l1rc" = 0 ] && grep -aqx '봉인 가능' "$l1out" && grep -aq '^== L1 끝' "$l1out" && grep -aq 'UMA Li₂S B₀' "$l1out" \
        && [ "$LAST_RC" = 0 ] && grep -aq '^봉인 [0-9a-f]\{64\}$' "$LAST_OUT" && grep -aq '봉인 검증 통과' "$LAST_OUT" \
        && [ "$(sha256sum < "$T/pC/local/$CARD" | cut -c1-64)" = "$CARD_SHA" ] \
        && [ "$(git --git-dir="$CHAIN_DIR/origin.git" log --format=%s "refs/heads/$BR" | grep -c 'other agent')" = 2 ] \
        && "$PY_BIN" - "$T/pC/local/$MAN" "$FAKE_CK" <<'PY' && okc=0
import json, re, sys
m = json.load(open(sys.argv[1], encoding="utf-8"))
assert re.fullmatch(r"[0-9a-f]{64}", m["seal"]["sha256"])
s = m["software"]; ck = s["uma_checkpoint"]
assert ck["sha256"] == sys.argv[2] and ck["file"].startswith("~/.cache/fairchem/models--facebook--UMA/snapshots/"), ck
assert s["pymatgen"] == "2025.10.7" and s["fairchem"] == "2.19.0" and s["qe"] == "7.4.1" and s["ase"], s
assert m["mp_snapshot"]["legacy_ids"] == {"mp-aaali2sa": "mp-1153"}, m["mp_snapshot"]["legacy_ids"]
assert "mp-aaaseaaa" in m["mp_snapshot"]["id_migration_note"] and "mp-aaali2sa" in m["mp_snapshot"]["id_migration_note"]
assert m["pseudopotentials"]["files"]["Cu"]["file"] == "cu_pbe_v1.2.uspp.F.UPF"
assert len(m["uma_li2s_B0"]["volumes_A3"]) == 7 and m["uma_li2s_B0"]["B0_GPa"] > 0
PY
    fi
    say "[양성 pC] 사슬 — B (도는 중 남의 푸시 → 얹기) → A (같음 · id 옮김) → L1 '봉인 가능' → L2 봉인 · 검증 · 카드 그대로" $okc
  fi

  # ---- 음성 A (멈춘 단계 · 무늬 · 원격 그대로)
  negA() {  # negA <id> <설명> <단계> <무늬> <원격> <python> <PP> [ENV=값 ...]
    local id=$1 label=$2 step=$3 pat=$4 origin=$5 py=$6 ppv=$7; shift 7
    want "$id" || return 0
    rm -rf "$T/c_$id"; local before; before=$(tip "$origin")
    run_A "$BA" "c_$id" "$origin" "$py" "$ppv" "$@"
    neg "$step" "$pat" "$LAST_ORIGIN" "$before"
    say "[음성 $id] $label" $?
  }
  negA nA01 "A — MP 키 없음 → ③ (키 값은 묻지 않는다)" "== ③" "MP_API_KEY 가 이 셸에 없다" "$T/base.git" full all MP_API_KEY=
  negA nA02 "A — uma env 에 mp_api 없음 → ③" "== ③" "No module named 'mp_api'" "$T/base.git" nomp all
  negA nA03 "A — gabia pseudo 폴더 없음 → ④" "== ④" "gabia pseudo 폴더를 못 찾는다" "$T/base.git" full none
  negA nA04 "A — Zr 후보 둘 (내용 다름) → ④ 고르지 않음" "== ④" "Zr: gabia 폴더에 내용이 다른 GBRV 꼴 후보 2 개" "$T/base.git" full zr2
  negA nA05 "A — GBRV 묶음의 Li 가 10-09 와 다름 → ④ 묶음 안 씀" "== ④" "GBRV 묶음의 Li 가 10-09 파일과 다르다" "$T/base.git" full nocui FAKE_TGZ="$T/fixture/gbrv_badli.tar.gz"
  negA nA06 "A — GBRV 묶음 받기 실패 → ④" "== ④" "GBRV 묶음 받기 실패" "$T/base.git" full nocui FAKE_CURL_FAIL=1
  negA nA07 "A — 원격의 카드가 바뀜 → ② 지문" "== ②" "FAILED" "$T/base_card.git" full all
  negA nA09 "A — MP 부분계 조회 실패 → ⑤ (빠진 부분계)" "== ⑤" "missing \['Cu-I-Li-S:Cu-I'\]" "$T/base.git" full all FAKE_MP_FAIL=Cu-I
  negA nA10 "A — MP DB 판 못 받음 → ⑤" "== ⑤" "MP DB 판이 없다" "$T/base.git" full all FAKE_MP_DBV_FAIL=1
  negA nA11 "A — requests 를 안 지나가는 클라이언트 (UA 못 검) → ⑤" "== ⑤" "UA 고정 요청 0 건" "$T/base.git" full all FAKE_MP_NOREQ=1
  if want nA08; then
    rm -rf "$T/c_nA08"; b0=$(tip "$T/base.git")
    run_A "$BA" c_nA08 "$T/base.git" full all
    local mid; mid=$(tip "$LAST_ORIGIN")
    run_A "$BA" c_nA08 "$T/base.git" full all
    [ "$mid" != "$b0" ] && neg "== ③" "이미 있다 — 덮어쓰지 않는다" "$LAST_ORIGIN" "$mid"
    say "[음성 nA08] A — 올린 뒤 다시 붙임 (있는 worktree 로 받기) → ③ 덮어쓰지 않음" $?
  fi

  # ---- 음성 B
  negB() {  # negB <id> <설명> <단계> <무늬> <원격> <python> <준비> [ENV=값 ...]
    local id=$1 label=$2 step=$3 pat=$4 origin=$5 py=$6 prep=$7; shift 7
    want "$id" || return 0
    rm -rf "$T/c_$id"; local before; before=$(tip "$origin")
    run_B "$BB" "c_$id" "$origin" "$py" "$prep" "$@"
    neg "$step" "$pat" "$LAST_ORIGIN" "$before"
    say "[음성 $id] $label" $?
  }
  negB nB01 "B — 1 GB 넘는 계산 프로세스 (합계는 8 GB 안) → ①" "== ①" "다른 잡이 이 GPU 를 쓰고 있다" "$T/base.git" full prep_none FAKE_GPU_USED=7000 FAKE_GPU_APPS="4242, 3000"
  negB nB02 "B — GPU 합계 12 GB → ①" "== ①" "다른 잡이 이 GPU 를 쓰고 있다" "$T/base.git" full prep_none FAKE_GPU_USED=12000
  negB nB03 "B — uma env 에 fairchem 없음 → ④" "== ④" "No module named 'fairchem'" "$T/base.git" nofc prep_none
  negB nB04 "B — CUDA 안 보임 → ④" "== ④" "CUDA 가 안 보인다" "$T/base.git" full prep_none FAKE_NO_CUDA=1
  negB nB05 "B — 캐시의 체크포인트가 원장 해시와 다름 → ④" "== ④" "원장 해시와 같은 uma-s-1p1.pt 가" "$T/base.git" full prep_badck
  negB nB06 "B — pw.x 없음 → ⑤" "== ⑤" "pw\.x 가 없다" "$T/base.git" full prep_nopwx
  negB nB07 "B — 원격의 카드가 바뀜 → ③ 지문" "== ③" "FAILED" "$T/base_card.git" full prep_none
  negB nB08 "B — fairchem 이 다른 스냅숏의 체크포인트를 엶 → ⑥" "== ⑥" "fairchem 이 연 체크포인트 해시가 원장과 다르다" "$T/base.git" full prep_altsnap FAKE_HF_ALT=1
  negB nB10 "B — ldd 에 libmpi 없음 → ⑤ (공용 함수가 거부)" "== ⑤" "링크된 libmpi 가 없다" "$T/base.git" full prep_none FAKE_LDD_NOMPI=1
  negB nB11 "B — ① 뒤 UMA 직전에 GPU 가 바빠짐 → ⑥" "== ⑥" "다른 잡이 이 GPU 를 쓰고 있다" "$T/base.git" full prep_gpustate FAKE_GPU_STATE="$T/c_nB11/gpu_state"
  if want nB09; then
    rm -rf "$T/c_nB09"; b0=$(tip "$T/base.git")
    run_B "$BB" c_nB09 "$T/base.git" full prep_none
    local midb; midb=$(tip "$LAST_ORIGIN")
    run_B "$BB" c_nB09 "$T/base.git" full prep_none
    [ "$midb" != "$b0" ] && neg "== ④" "이미 있다 — 덮어쓰지 않는다" "$LAST_ORIGIN" "$midb"
    say "[음성 nB09] B — 올린 뒤 다시 붙임 (있는 worktree 로 받기) → ④ 덮어쓰지 않음" $?
  fi

  # ---- 음성 L1 (사슬 원격의 A + B 결과 위에서 · 원본 매니페스트가 그대로인지)
  negLc() {  # negLc <id> <설명> <단계> <무늬> <준비>
    local id=$1 label=$2 step=$3 pat=$4 prep=$5
    want "$id" || return 0
    local r=1
    if ensure_chain "$BA" "$BB"; then rm -rf "$T/c_$id"; run_L "$BL1" "c_$id" "$prep"; negL "$step" "$pat" && r=0; fi
    say "[음성 $id] $label" $r
  }
  negLc nL01 "L1 — 카드 바뀜 → ① 지문 · 매니페스트 그대로" "== L1 ①" "FAILED" prepL_card
  negLc nL02 "L1 — 받은 ev7 이 SHA256SUMS 와 다름 → ① · 매니페스트 그대로" "== L1 ①" "FAILED" prepL_ev7
  negLc nL03 "L1 — 이완 미수렴 기록 (지문은 맞춤) → ② · 매니페스트 그대로" "== L1 ②" "UMA 호스트 이완 미수렴" prepL_noconv
  negLc nL04 "L1 — PP 하나 빠짐 (지문은 맞춤) → ③ pp-fill · 매니페스트 그대로" "== L1 ③" "Cu PP 가 .* 에 없다" prepL_nocu
}

if [ "$MODE" = "--mutate" ]; then
  MUT_RED=0; MUT_SURV=()
  mut() {  # mut <이름> <A|B|L1> <원문> <바꿀 글> <짝 시험...>
    local name=$1 which=$2 from=$3 to=$4; shift 4
    [ -z "${MUT_ONLY:-}" ] || case " $MUT_ONLY " in *" $name "*) ;; *) return 0;; esac
    local A=$BA0 B=$BB0 L1=$BL10 src
    case "$which" in A) src=$A;; B) src=$B;; L1) src=$L1;; esac
    local mb=${src/"$from"/"$to"}
    [ "$mb" != "$src" ] || { echo "  ⛔ 변이 치환 안 됨: $name"; MUT_SURV+=("$name(치환 안 됨)"); return; }
    case "$which" in A) A=$mb;; B) B=$mb;; L1) L1=$mb;; esac
    ONLY="$*" run_suite "$A" "$B" "$L1" "$BL20"
    if [ "$FAIL" -gt 0 ]; then MUT_RED=$((MUT_RED + 1)); echo "  ✓ 변이 빨강: $name ($*)"
    else MUT_SURV+=("$name"); echo "  ✗ 변이 살아남음: $name ($*)"; fi
  }
  mut mA01_key_guard   A '[ -n "${MP_API_KEY:-}${PMG_MAPI_KEY:-}" ]' 'true' nA01
  mut mA02_env_import  A 'import mp_api.client, pymatgen.core, requests;' 'import requests;' nA02
  mut mA03_pp_dir      A '[ -d $PPSRC ]' 'true' nA03
  mut mA04_pp_ambig    A 'if len(by) > 1:' 'if False:' nA04
  mut mA05_tar_li_s    A 'if list(cands(e)) != [h]:' 'if False:' nA05
  mut mA06_out_guard   A '[ ! -e $W/$O ] && [ ! -e $W/$P ]' 'true' nA08
  mut mA07_ua_header   A "h['User-Agent'] = UA" 'pass' pA1
  mut mA08_ua_zero     A "    if N[0] == 0:
        stop('브라우저 UA" "    if False:
        stop('브라우저 UA" nA11
  mut mA09_dbv         A "if not (isinstance(dbv, str) and dbv.strip()):" 'if False:' nA10
  mut mA11_pins        A 'sha256sum -c --quiet - ) && echo "  ✓ 열"' 'cat > /dev/null ) && echo "  ✓ 열"' nA07
  mut mA12_rebase      A 'git fetch -q origin $B && git rebase -q FETCH_HEAD && git push origin HEAD:$B' 'git push origin HEAD:$B' pC
  mut mB01_gpu_mem     B '[ "$GU" -le 8000 ]' 'true' nB02
  mut mB02_gpu_app     B "! printf '%s\n' \"\$GA\" | awk -F', *' '\$2+0 >= 1024 {f=1} END {exit !f}'" 'true' nB01
  mut mB03_gpu_again   B ' && gpu_free && ( cd $HOME && HF_HUB_OFFLINE=1' ' && ( cd $HOME && HF_HUB_OFFLINE=1' nB11
  mut mB04_fc_import   B 'import torch, fairchem.core;' 'import torch;' nB03
  mut mB05_cuda        B "assert torch.cuda.is_available(), 'CUDA 가 안 보인다'; " '' nB04
  mut mB06_ckpt_cache  B '    if not ok:' '    if False:' nB05
  mut mB07_ckpt_loaded B "if sha(pts[0]) != CK:" 'if False:' nB08
  mut mB08_hf_offline  B 'HF_HUB_OFFLINE=1 timeout 900' 'timeout 900' pB1
  # mB09 (명시 OMP_NUM_THREADS=1 지움) 는 12-16 에 뺐다 — ⑤ 가 공용 함수 qe_gpu_setup 을 쓰고, 그 함수가 libnvomp + libgomp 동시 링크면
  #   OMP=1 을 건다 (자체 selftest ⓑ). 블록의 명시 OMP=1 은 덧댐이라 지워도 이 가짜 링크 목록에선 빨강이 안 된다 (자리는 s05 가 본다).
  mut mB10_pwx         B '[ -x $PWX ]' 'true' nB06
  mut mB11_out_guard   B '[ ! -e $W/$O ]' 'true' nB09
  mut mB12_rt_setup    B '{ qe_gpu_setup $PWX > qe_runtime.log 2>&1 || { cat qe_runtime.log; false; }; }' 'true' nB10
  mut mB13_pins        B 'sha256sum -c --quiet - ) && echo "  ✓ 여덟"' 'cat > /dev/null ) && echo "  ✓ 여덟"' nB07
  mut mB15_ld_sorted   B 'qe_gpu_setup $PWX > qe_runtime.log 2>&1 ||' 'qe_gpu_setup $PWX > qe_runtime.log 2>&1 && export LD_LIBRARY_PATH=$(printf %s "$LD_LIBRARY_PATH" | tr : "\n" | sort -u | tr "\n" :) ||' pB1
  mut mB14_rebase      B 'git fetch -q origin $B && git rebase -q FETCH_HEAD && git push origin HEAD:$B' 'git push origin HEAD:$B' pC
  mut mL01_kgy_sums    L1 '( cd $S/kgy && sha256sum -c --quiet SHA256SUMS )' 'true' nL02
  mut mL02_card_pin    L1 '  "5d3209d3351a581f10f6c2277b599b0c3d23bc106bc8309cf35dd9ab120f9777  db/properties/li2s_cathode_doping_screen_estimand_2026_12_08.json" \
' '' nL01
  mut mL03_relax       L1 "if not (hr.get('relax') or {}).get('converged'):" 'if False:' nL03
  TOTAL=$((MUT_RED + ${#MUT_SURV[@]}))
  echo "변이 ${MUT_RED}/${TOTAL} 빨강"
  [ "${#MUT_SURV[@]}" = 0 ] || { echo "살아남음: ${MUT_SURV[*]}"; exit 1; }
  exit 0
fi

run_suite "$BA0" "$BB0" "$BL10" "$BL20"
echo "합계: ${OK} 통과 · ${FAIL} 실패"
[ "$(sha256sum < "$REPO/$MAN" | cut -c1-64)" = "$MAN_SHA" ] && [ "$(sha256sum < "$REPO/$CARD" | cut -c1-64)" = "$CARD_SHA" ] \
  || { echo "⛔ 진짜 저장소의 매니페스트 · 카드가 바뀌었다"; exit 1; }
[ "$FAIL" = 0 ]
