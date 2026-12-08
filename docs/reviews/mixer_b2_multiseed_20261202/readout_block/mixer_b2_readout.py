# mixer_b2_readout.py — 믹서 B2 다중 시드 확인 연구 n = 3 판독 (ibb · partition cpu · qos cpu-60 · 개발 자료)
#   bash ~/mixer_b2_readout_20261208/mb2read.sh check        읽기만 — 여섯 팔 · 영수증 · 관측기 아홉 파일 · 환경 · 큐 · 공간
#   bash ~/mixer_b2_readout_20261208/mb2read.sh start --b2s3c na --resumed-log rlc1 --count-rule observer
#   bash ~/mixer_b2_readout_20261208/mb2read.sh status       잡 상태 · 끝난 팔 수 (값 없음)
#   bash ~/mixer_b2_readout_20261208/mb2read.sh show         끝난 뒤 — 완료 줄 · 출력 sha256 · out.tgz (값 없음)
#   bash ~/mixer_b2_readout_20261208/mb2read.sh selfcheck    데이터 없이 — 관측기 아홉 파일 · PRECAL_R1_B2 기준 결속 · 프레임 계획
"""Registered n = 3 readout of the mixer B2 multi-seed confirmation study (DEVELOPMENT_DATA_ONLY).

Six arms (seeds 15485863, 86028121, 104395301; U = AM input ratio 0.1, C = 1.0).  For every arm the tool
  1. finds the arm on ibb under $HOME (release pin, arm list, original job id) — no hard-coded path,
  2. checks the return pointer (fresh arms: arms/<arm>/return.json; resumed arms: arms/<arm>/resume_20261208/return.json)
     against the committed receipt, and the collection SHA256SUMS,
  3. inside the Slurm job: hashes b2_report.tar.gz and streams b2_full_result.tar.gz once while hashing it — the
     archive must equal the committed receipt, post/ must hold exactly the 234 registered frame names, every frame is
     hashed (manifest), only the t0 frame (34) and the window (134-233) plus the control files are staged,
  4. runs the REGISTERED observer scripts/mixer_precal_observe.py (sha256 named by the registration) with its eight
     bound dependencies (the approved B set), unchanged: its own qualification (_load: deck plan, frame lattice, log
     contract, dump parsing, D13 ids/types/radii) and its contact functions (frame_quantities, bin_summary).  Only the
     case binding is replaced for the MIXER_B2_* names (PRECAL_R1_B2_<U|C> geometry with the arm seed; the arm deck and
     metadata must equal the release assets), as the 11-24 seed-pair and ladder designs did.  For resumed arms with
     --resumed-log rlc1 the fresh-run log contract is replaced by RLC-1 (README); without it the registered contract
     refuses them.  The mixing index (E0 reference) is not part of this estimand and is not computed.
  5. writes per-frame integer numerators of the two registered fractions (SE in SE clusters of size >= 2; SE in an
     instantaneous contact with any AM) and the per-seed C-U, the n = 3 mean, sd (ddof 1) and two-sided 95 % paired t
     interval (t 4.30265, registration section 3) with the two-direction rule (cluster upper <= -2.0 %p and AM-contact
     lower >= +2.0 %p).
Screens only show completion lines, status codes and sha256 — never a value.  Outputs carry no server path.
No automatic retry, no job cancel, b2_report.tar.gz is hashed and never opened.
"""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import io
import json
import math
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import types
import zlib
from fractions import Fraction

TOOL = "mixer_b2_readout/1 (2026-12-08)"
HERE = Path(__file__).resolve().parent
TOOL_PATH = Path(__file__).resolve()
OBS_DIR = HERE / "observer"
RUNS_DIR = HERE / "runs"
JOB_NAME = "mxb2read"
CPUS = 6
WALL = "0-06:00:00"
ARM_TIMEOUT_S = 5 * 3600 + 15 * 60
QOS = "cpu-60"
PARTITION = "cpu"
CAP = 60
MAXDEPTH = 6
T_REGISTERED = 4.30265
T_EXACT = 4.302652729696142
THRESH_PP = 2.0
ORDER = ("B2S2U", "B2S2C", "B2S3U", "B2S3C", "B2S4U", "B2S4C")
FAMILIES = ("B2S2", "B2S3", "B2S4")
RULES = {"b2s3c": ("ga", "na"), "resumed_log": ("none", "rlc1"), "count_rule": ("observer", "registered3")}
METRICS = (("s1_se_clusters", "se_frac_in_clusters", -1), ("s2_am_se_attach", "se_attached_any_frac", 1))
CONTROL = ("in.mixer", "deck_meta.json", "log.liggghts", "n_expected", "job_start.json", "job_end.json", "Drum.stl",
           "Front.stl", "Back.stl")
RESUME_CONTROL = ("in.resume", "resume_receipt.json", "log.resume.liggghts", "job_start.resume.json",
                  "job_end.resume.json")
FRAME_RE = re.compile(r"post/mix_([0-9]+)\.liggghts")
MEMBER_LIMIT = 512 * 1024 ** 2
TERMINAL = {"COMPLETED", "FAILED", "CANCELLED", "TIMEOUT", "OUT_OF_MEMORY", "NODE_FAIL", "PREEMPTED", "BOOT_FAIL",
            "DEADLINE"}
PRUNE = {"arms", "post", "restart", "logs", "lib", "assets", "control", "evidence", "observer", "runs", "stage",
         "conda-meta", "node_modules", "site-packages", "__pycache__"}
LIMITATIONS = [
    "development data only; n = 3 seeds; frames are not added to the sample size",
    "registered observer functions unchanged; case binding replaced for MIXER_B2_* names (PRECAL_R1_B2 geometry, "
    "arm seed, deck/meta = release assets)",
    "resumed arms (B2S3U, B2S4U, B2S4C): the trajectory after the checkpoint comes from the resume job; it is not the "
    "same realization as an uninterrupted run (amendment section 3); RLC-1 replaces the fresh-run log contract",
    "B2S3C read under the amendment section 5 choice given on the command line (recorded in receipt.json)",
    "observed phase counts can differ from planned at NP 20 (insert/pack template distribution); recorded per arm",
    "precision intervals are coordinate/radius rounding ranges of the observer, not seed uncertainty",
    "mixing index M (E0 reference) not computed: not an estimand of this readout",
]
NOT_IN_THIS_READOUT = [
    "auxiliary n = 4 analysis with the development seed 32452843 (registration section 3.3) — separate report",
    "flight-state classification (fr.md section 1, registration section 3.4) — separate reader",
    "mixing index M on the three grids",
]

EMBEDDED = json.loads(r"""
{
 "label": "embedded-20261208",
 "release_pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
 "dump_every": 32976,
 "n_frames": 234,
 "t0_ordinal": 34,
 "window": [
  134,
  233
 ],
 "runs": [
  1,
  560606,
  560606,
  6595382
 ],
 "registered_counts": {
  "SE": 99158,
  "AM_P": 134,
  "AM_S": 708
 },
 "observer": {
  "mixer_precal_observe": "bb2f322987fa6eb2e49159e6cc1447f5264036fc9cd84b3f4d59a60ffbc63710",
  "mixer_precal_prepare": "6e2eb695b702f71c4bfb1bc32c6bf8643e7f0b0a93df59ec6f4310aeca5514c6",
  "mixer_contact_reader": "6cba281e6c72ca8317117542a0e706d75ce8eea63ed9094e7e7292c2c1f6b6de",
  "measure_mixing_index": "4375ec56c39ac997b9eca4d0bf30feb8ded06456a722329550230c1e0867c31a",
  "measure_bed_aspect": "b3ab8d59561f0a28d920f0e81cb590ca98391a3b81410ca619bf97f0e63d7880",
  "make_mixer_deck": "dc253bc8319077bc1e41635ae30ec588eb4a14c899db075e064192c4ef9cf6f7",
  "mixer_deck_readback": "791f72e96bd72d1ad118d347e5dbfdc5fd67e8b30e2ee602c6fbf7109f37091a",
  "mixer_deck_diff": "3642fd8bec56c6d55fbb602950338be248792bb4ea5d25ab95b981bc2fe335b3",
  "make_mixer_resume": "b0930cd7704fa2298578c147ccdb5f4e38780c867193a221783affc2cd82279e"
 },
 "registered_observer": "mixer_precal_observe",
 "reference": "PRECAL_R1_B2",
 "reference_bindings": null,
 "waves": {
  "1": {
   "B2_ref_source_sha256": "708b3a688d5a75d8cb65bd987342e7d35c06bc817d853d5386a6e5dae4f7a9bc",
   "NP": 20,
   "account_cap": 60,
   "arms": {
    "B2S2C": 1.0,
    "B2S2U": 0.1
   },
   "dump_every": 32976,
   "eval_rev2_frames_1based": [
    134,
    233
   ],
   "expected_frames": 234,
   "files": {
    "assets/B2S2C/Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "assets/B2S2C/Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "assets/B2S2C/Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "assets/B2S2C/deck_meta.json": "e0309e3f540b466914f6e18e3c96bdd5d0fbdb190a40758da3361324ee0ba9ec",
    "assets/B2S2C/in.mixer": "facb6cc3c16aeed94bf5b74d46597f404b97a583009419e0e4216f626315c5f2",
    "assets/B2S2U/Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "assets/B2S2U/Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "assets/B2S2U/Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "assets/B2S2U/deck_meta.json": "db0adb43f62757db3f9cb96c6f74344d2a0a507854307d334de4957d3d4a6e05",
    "assets/B2S2U/in.mixer": "58252e32878ecf97d4b5a8aacaf5e82792cee9e72acdc9207e1d5537094af108",
    "control/runtime_reference.json": "c30eeb8b6b52a7276e292421f37ce213a950f273f67ea14e2fba802e8efd82da",
    "fr_pair.py": "de7ae9ffd21f0f9ee811e9ce07f602e31c6eb0dea12b08b339b2edd86ef95b51",
    "lib/job_start.py.txt": "5e140635336be247ee3a776be58b2b3eb8679562c02bfc9cb593e27c24276b91",
    "lib/mixer_b1_pair_ibb.py": "02b61efb9fdd6c6296cd6669e3885e665befad3e9bad47b8a54e0aa42eb72458",
    "lib/mixer_e0_pilot_ibb.py": "dc31f871701cab595905d99fad1cd9377f02e24989b48c1175732e92ec82107e",
    "lib/mixer_rotation_n0_ibb.py": "db75434568338845bcdfd357d9608d0788ded31b4c90fae36cf68f5668b4cfff",
    "worker.sh": "8fb5a78d6cc35d1bb6122c3d54c0d86eb4517eede74b4c916d6e3a1f7d85e452"
   },
   "fr": 0.0827,
   "hours": 48,
   "max_pair_cpus": 40,
   "pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
   "prereg": "docs/reviews/mixer_b2_multiseed_20261202/preregistration.md",
   "rpm": 76.67653377936789,
   "seed": 15485863,
   "t0_ordinal": 34,
   "wave": 1
  },
  "2": {
   "B2_ref_source_sha256": "708b3a688d5a75d8cb65bd987342e7d35c06bc817d853d5386a6e5dae4f7a9bc",
   "NP": 20,
   "account_cap": 60,
   "arms": {
    "B2S3C": 1.0,
    "B2S3U": 0.1
   },
   "dump_every": 32976,
   "eval_rev2_frames_1based": [
    134,
    233
   ],
   "expected_frames": 234,
   "files": {
    "assets/B2S3C/Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "assets/B2S3C/Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "assets/B2S3C/Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "assets/B2S3C/deck_meta.json": "22d55eb8745ed15550b0509e98adb32c739d02d56ebbded7abf0af860f08a778",
    "assets/B2S3C/in.mixer": "fd662c8614c7123e0ed420acd8e3d289b08073d10f0defe2960e5b15b6e09971",
    "assets/B2S3U/Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "assets/B2S3U/Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "assets/B2S3U/Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "assets/B2S3U/deck_meta.json": "ea42b62e1f6c64c1df5148e70db61f3656ac3832c2f272f81dbafec3d64227dd",
    "assets/B2S3U/in.mixer": "9e559b1067bcf5a926237416fed22967dfc7c8b641cb69559bdd6a57c77c6d30",
    "control/runtime_reference.json": "c30eeb8b6b52a7276e292421f37ce213a950f273f67ea14e2fba802e8efd82da",
    "fr_pair.py": "58a96f0f58c0d27613caf0e0d2e384c1aa547de896366c0fa0fa3869dcbb6625",
    "lib/job_start.py.txt": "5e140635336be247ee3a776be58b2b3eb8679562c02bfc9cb593e27c24276b91",
    "lib/mixer_b1_pair_ibb.py": "02b61efb9fdd6c6296cd6669e3885e665befad3e9bad47b8a54e0aa42eb72458",
    "lib/mixer_e0_pilot_ibb.py": "dc31f871701cab595905d99fad1cd9377f02e24989b48c1175732e92ec82107e",
    "lib/mixer_rotation_n0_ibb.py": "db75434568338845bcdfd357d9608d0788ded31b4c90fae36cf68f5668b4cfff",
    "worker.sh": "25d39d2945f9ecf2680c95f39c3222a544476b0d1519f8ae249d77f8e126967c"
   },
   "fr": 0.0827,
   "hours": 48,
   "max_pair_cpus": 40,
   "pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
   "prereg": "docs/reviews/mixer_b2_multiseed_20261202/preregistration.md",
   "rpm": 76.67653377936789,
   "seed": 86028121,
   "t0_ordinal": 34,
   "wave": 2
  },
  "3": {
   "B2_ref_source_sha256": "708b3a688d5a75d8cb65bd987342e7d35c06bc817d853d5386a6e5dae4f7a9bc",
   "NP": 20,
   "account_cap": 60,
   "arms": {
    "B2S4C": 1.0,
    "B2S4U": 0.1
   },
   "dump_every": 32976,
   "eval_rev2_frames_1based": [
    134,
    233
   ],
   "expected_frames": 234,
   "files": {
    "assets/B2S4C/Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "assets/B2S4C/Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "assets/B2S4C/Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "assets/B2S4C/deck_meta.json": "7bdd5ceafc91f268d0e814de6683124bc62d889f0ba775a4187fdb9bc08e9a02",
    "assets/B2S4C/in.mixer": "13c4764614f10a8c405e3ff2ce57b39b381937ea02d2707f55890e083f856a3a",
    "assets/B2S4U/Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "assets/B2S4U/Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "assets/B2S4U/Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "assets/B2S4U/deck_meta.json": "5473c03bfbfe6ec286d2244105ee23a76f3231e6edd85edad7a8b76a62f68b53",
    "assets/B2S4U/in.mixer": "286d58e7618e9fb1d23313eda63c7d105ec8224a8ce734f03d82f1b4d2d63014",
    "control/runtime_reference.json": "c30eeb8b6b52a7276e292421f37ce213a950f273f67ea14e2fba802e8efd82da",
    "fr_pair.py": "f74713a302702ed9b7f28a3e881a191dc54f8f8baf8cc9d3f5427fd91db9ed6b",
    "lib/job_start.py.txt": "5e140635336be247ee3a776be58b2b3eb8679562c02bfc9cb593e27c24276b91",
    "lib/mixer_b1_pair_ibb.py": "02b61efb9fdd6c6296cd6669e3885e665befad3e9bad47b8a54e0aa42eb72458",
    "lib/mixer_e0_pilot_ibb.py": "dc31f871701cab595905d99fad1cd9377f02e24989b48c1175732e92ec82107e",
    "lib/mixer_rotation_n0_ibb.py": "db75434568338845bcdfd357d9608d0788ded31b4c90fae36cf68f5668b4cfff",
    "worker.sh": "5b6cee567104a2fb948ab680af663b93f756825bec6111df8134c592dff4dac8"
   },
   "fr": 0.0827,
   "hours": 48,
   "max_pair_cpus": 40,
   "pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
   "prereg": "docs/reviews/mixer_b2_multiseed_20261202/preregistration.md",
   "rpm": 76.67653377936789,
   "seed": 104395301,
   "t0_ordinal": 34,
   "wave": 3
  }
 },
 "arms": {
  "B2S2U": {
   "wave": 1,
   "role": "U",
   "seed": 15485863,
   "ratio": 0.1,
   "kind": "fresh",
   "original_job": "381062",
   "job": "381062",
   "pointer": "return.json",
   "directory": "collection_zf1oqi6k",
   "archives": {
    "b2_report.tar.gz": "ead6ef3fead4ff7f9ef7170b6891b658eade60c774e3c46f6ec01a3101163dc1",
    "b2_full_result.tar.gz": "84c391199804241658d659dc52530e6ba32e2cd4165a999ec2206ed5d24b27bf"
   },
   "record": {
    "case": "MIXER_B2_B2S2U",
    "role": "B2S2U",
    "ratio": 0.1,
    "fr": 0.0827,
    "seed": 15485863,
    "release_pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
    "job_id": "381062",
    "job_end_id": "381062",
    "label": "DEVELOPMENT_DATA_ONLY",
    "scheduler": {
     "job_id": "381062",
     "state": "COMPLETED",
     "exit_code": "0:0",
     "raw": [
      "381062",
      "COMPLETED",
      "0:0",
      "1-03:44:53",
      "2026-12-02T15:15:42",
      "2026-12-03T19:00:35"
     ]
    },
    "runner_rc": 0,
    "frame_count": 234,
    "exact_frame_names": true,
    "post_runtime_matches": true,
    "w9": "LIVE_TERMINAL_MATCH",
    "post_runtime_error": null,
    "post_start_unix": 1796292065.371595,
    "post_finished_unix": 1796292081.0841043,
    "job_end_unix": 1796292035.6792119,
    "disposition": "COMPLETE",
    "return_ready": true
   }
  },
  "B2S2C": {
   "wave": 1,
   "role": "C",
   "seed": 15485863,
   "ratio": 1.0,
   "kind": "fresh",
   "original_job": "381063",
   "job": "381063",
   "pointer": "return.json",
   "directory": "collection_gnwjnrf1",
   "archives": {
    "b2_report.tar.gz": "327ba6f5c2b7e1f664034e99d209292410d169e3c968a2ce5d8aff00cc8fa990",
    "b2_full_result.tar.gz": "6460e73c11e337e77de04c4b94158fc8f1b9e86e728062e7b16561b60aa96001"
   },
   "record": {
    "case": "MIXER_B2_B2S2C",
    "role": "B2S2C",
    "ratio": 1.0,
    "fr": 0.0827,
    "seed": 15485863,
    "release_pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
    "job_id": "381063",
    "job_end_id": "381063",
    "label": "DEVELOPMENT_DATA_ONLY",
    "scheduler": {
     "job_id": "381063",
     "state": "COMPLETED",
     "exit_code": "0:0",
     "raw": [
      "381063",
      "COMPLETED",
      "0:0",
      "1-02:02:27",
      "2026-12-02T15:15:42",
      "2026-12-03T17:18:09"
     ]
    },
    "runner_rc": 0,
    "frame_count": 234,
    "exact_frame_names": true,
    "post_runtime_matches": true,
    "w9": "LIVE_TERMINAL_MATCH",
    "post_runtime_error": null,
    "post_start_unix": 1796285892.6706214,
    "post_finished_unix": 1796285904.2872748,
    "job_end_unix": 1796285889.4571767,
    "disposition": "COMPLETE",
    "return_ready": true
   }
  },
  "B2S3U": {
   "wave": 2,
   "role": "U",
   "seed": 86028121,
   "ratio": 0.1,
   "kind": "resumed",
   "original_job": "384761",
   "job": "400131",
   "pointer": "resume_20261208/return.json",
   "directory": "collection_resume_kkt33_ut",
   "archives": {
    "b2_report.tar.gz": "b4274f3c6393048a5d510fdf48d3c46115186dc9285dea48fea0158459d2f471",
    "b2_full_result.tar.gz": "4bd487d9d3d3ef775a976630d523ef6aeb2247ebd00d2e002648cbe8e6d93e35"
   },
   "record": {
    "case": "MIXER_B2_B2S3U",
    "role": "B2S3U",
    "ratio": 0.1,
    "fr": 0.0827,
    "seed": 86028121,
    "release_pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
    "job_id": "400131",
    "job_end_id": "400131",
    "label": "DEVELOPMENT_DATA_ONLY",
    "scheduler": {
     "job_id": "400131",
     "state": "COMPLETED",
     "exit_code": "0:0",
     "raw": [
      "400131",
      "COMPLETED",
      "0:0",
      "04:48:48",
      "2026-12-08T16:24:06",
      "2026-12-08T21:12:54"
     ]
    },
    "runner_rc": 0,
    "frame_count": 234,
    "exact_frame_names": true,
    "post_runtime_matches": true,
    "w9": "LIVE_TERMINAL_MATCH",
    "post_runtime_error": null,
    "post_start_unix": 1796731999.508522,
    "post_finished_unix": 1796732033.8049197,
    "job_end_unix": 1796731974.063662,
    "disposition": "COMPLETE",
    "return_ready": true,
    "resume": {
     "label": "RESUMED_FROM_CHECKPOINT",
     "tool": "mixer_b2_resume/2 (2026-12-08)",
     "tool_sha256": "3908a4c9d6321ebc476766694e7d65fc5293c15ab28a174416fa8818307a727d",
     "make_mixer_resume_sha256": "0505c5035f080b438bfc912a7853a23735304cdb9d36368125f3a6bcd67022bf",
     "original_job_id": "384761",
     "original_return": {
      "directory": "collection_57dsc2ir",
      "archive_hashes": {
       "b2_report.tar.gz": "b45dc48a514816abd6370e74bc77da45172d0c1b6e6541ca04db18d1377a7eb0",
       "b2_full_result.tar.gz": "09fe5ea513621d80aa5b88ba3b1f4d9ba4d11b4cbd989d1392527d182c86f0bf"
      },
      "disposition": "TECH_MISSING_TIMEOUT",
      "frame_count": 214
     },
     "checkpoint_step": 7000000,
     "checkpoint_file": "restart/a.bin",
     "checkpoint_choice": "newest",
     "progress": {
      "log_step": 6830000,
      "dump_step": 7056864,
      "dump_file": "mix_7056864.liggghts",
      "dump_incomplete": [],
      "step": 7056864,
      "source": "dump"
     },
     "checkpoint_sha256": "3fde6299883a7a431391d12beabea27cd9c3f6947200150e2d2a2886ea472939",
     "resume_receipt_sha256": "f3c051877980ff911b7f97a9e7b7480ead3b3da96c2b1b90869f3cb35e0d257e",
     "in_resume_sha256": "512616bf8344373846d7967edd1fce57c64256229561e4d7d96de6c6c38d664b",
     "frames_from_original": 212,
     "frames_from_resume": 22,
     "smoke": {
      "attempt": 1,
      "job_id": "400123",
      "result": "PASS"
     },
     "walltime": "0-20:00:00",
     "live_monitor": true,
     "overlap": {
      "frames": 2,
      "identical": 0,
      "differs": 2,
      "missing": 0,
      "error": 0,
      "max_abs": {
       "position": 0.002638760609388476,
       "velocity": 0.42202532509404794,
       "force_total": 0.004407952217650086
      },
      "tangential_force": "not in dump",
      "torque": "not in dump",
      "items": [
       {
        "frame": "mix_7023888.liggghts",
        "step": 7023888,
        "cmp": "differs",
        "first_difference": {
         "byte": 203,
         "line": 10
        },
        "numeric": {
         "step_a": 7023888,
         "step_b": 7023888,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.0009396801469401992,
          "velocity": 0.3429326933253227,
          "force_total": 0.004407952217650086
         },
         "n_atoms_differ": {
          "position": 99429,
          "velocity": 99429,
          "force_total": 86805
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       },
       {
        "frame": "mix_7056864.liggghts",
        "step": 7056864,
        "cmp": "differs",
        "first_difference": {
         "byte": 203,
         "line": 10
        },
        "numeric": {
         "step_a": 7056864,
         "step_b": 7056864,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.002638760609388476,
          "velocity": 0.42202532509404794,
          "force_total": 0.0017052604565207102
         },
         "n_atoms_differ": {
          "position": 99918,
          "velocity": 99918,
          "force_total": 88394
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       }
      ]
     },
     "note": "trajectory after the checkpoint comes from the resume job; it may differ from an uninterrupted run (periodic restart contact history is one step older). Pre-resume dumps of the overlap frames are kept in post_pre_resume_7000000/."
    }
   }
  },
  "B2S3C": {
   "wave": 2,
   "role": "C",
   "seed": 86028121,
   "ratio": 1.0,
   "kind": "fresh",
   "original_job": "384762",
   "job": "384762",
   "pointer": "return.json",
   "directory": "collection_wyiax47k",
   "archives": {
    "b2_report.tar.gz": "eae5ddb1b2c7e4e604345f3cbe75d073aa9773d42891f4cdcdd6f5db5510d7a1",
    "b2_full_result.tar.gz": "87190ed2fb71c749be98bf2d81ef0ffcf7f2e80d8b6a9b368ca834f61251dc78"
   },
   "record": {
    "case": "MIXER_B2_B2S3C",
    "role": "B2S3C",
    "ratio": 1.0,
    "fr": 0.0827,
    "seed": 86028121,
    "release_pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
    "job_id": "384762",
    "job_end_id": "384762",
    "label": "DEVELOPMENT_DATA_ONLY",
    "scheduler": {
     "job_id": "384762",
     "state": "COMPLETED",
     "exit_code": "0:0",
     "raw": [
      "384762",
      "COMPLETED",
      "0:0",
      "1-04:01:26",
      "2026-12-03T20:15:55",
      "2026-12-05T00:17:21"
     ]
    },
    "runner_rc": 0,
    "frame_count": 234,
    "exact_frame_names": true,
    "post_runtime_matches": true,
    "w9": "RECOVERY_ONLY",
    "post_runtime_error": null,
    "post_start_unix": 1796526658.3416617,
    "post_finished_unix": 1796526661.2745543,
    "job_end_unix": 1796397440.87636,
    "disposition": "TECH_MISSING",
    "return_ready": false
   }
  },
  "B2S4U": {
   "wave": 3,
   "role": "U",
   "seed": 104395301,
   "ratio": 0.1,
   "kind": "resumed",
   "original_job": "393709",
   "job": "400132",
   "pointer": "resume_20261208/return.json",
   "directory": "collection_resume_xybor2ig",
   "archives": {
    "b2_report.tar.gz": "b3a1b81ba21da6ef50ada1ab8d791cbff26476e2cbc0db5cd788680d4dbe1080",
    "b2_full_result.tar.gz": "f090ac2603856dc2e31f632024108e0c7208423b6baf548d7da8b0616a734f23"
   },
   "record": {
    "case": "MIXER_B2_B2S4U",
    "role": "B2S4U",
    "ratio": 0.1,
    "fr": 0.0827,
    "seed": 104395301,
    "release_pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
    "job_id": "400132",
    "job_end_id": "400132",
    "label": "DEVELOPMENT_DATA_ONLY",
    "scheduler": {
     "job_id": "400132",
     "state": "COMPLETED",
     "exit_code": "0:0",
     "raw": [
      "400132",
      "COMPLETED",
      "0:0",
      "02:57:33",
      "2026-12-08T16:24:06",
      "2026-12-08T19:21:39"
     ]
    },
    "runner_rc": 0,
    "frame_count": 234,
    "exact_frame_names": true,
    "post_runtime_matches": true,
    "w9": "LIVE_TERMINAL_MATCH",
    "post_runtime_error": null,
    "post_start_unix": 1796725327.2888825,
    "post_finished_unix": 1796725351.2470396,
    "job_end_unix": 1796725299.3039837,
    "disposition": "COMPLETE",
    "return_ready": true,
    "resume": {
     "label": "RESUMED_FROM_CHECKPOINT",
     "tool": "mixer_b2_resume/2 (2026-12-08)",
     "tool_sha256": "3908a4c9d6321ebc476766694e7d65fc5293c15ab28a174416fa8818307a727d",
     "make_mixer_resume_sha256": "0505c5035f080b438bfc912a7853a23735304cdb9d36368125f3a6bcd67022bf",
     "original_job_id": "393709",
     "original_return": {
      "directory": "collection_p_rbtdpq",
      "archive_hashes": {
       "b2_report.tar.gz": "955d162101cf70ee238f8454236331d1136ad45080c811aa700619a2c1b1486a",
       "b2_full_result.tar.gz": "bdd74d2d19421fa53722c6452e137f8e7ff2f9c67526b0678334f77091d87e19"
      },
      "disposition": "TECH_MISSING_TIMEOUT",
      "frame_count": 222
     },
     "checkpoint_step": 7200000,
     "checkpoint_file": "restart/b.bin",
     "checkpoint_choice": "newest",
     "progress": {
      "log_step": 6830000,
      "dump_step": 7320672,
      "dump_file": "mix_7320672.liggghts",
      "dump_incomplete": [],
      "step": 7320672,
      "source": "dump"
     },
     "checkpoint_sha256": "ed31275c47175129d691ccafd6182e280e57befffd7e5ecae681e30ae88e83f0",
     "resume_receipt_sha256": "58c1041568b6758f68b80fab76fd5fb6f40b7fd7125fb3eb93c20e87a47b7416",
     "in_resume_sha256": "64059e4faaf15ad33c05f0ea52a44c60cac792a01e6d64417e7cf32be231e874",
     "frames_from_original": 218,
     "frames_from_resume": 16,
     "smoke": {
      "attempt": 1,
      "job_id": "400124",
      "result": "PASS"
     },
     "walltime": "0-08:00:00",
     "live_monitor": true,
     "overlap": {
      "frames": 4,
      "identical": 0,
      "differs": 4,
      "missing": 0,
      "error": 0,
      "max_abs": {
       "position": 0.006323927762821974,
       "velocity": 0.6968408867634811,
       "force_total": 0.00870566370980378
      },
      "tangential_force": "not in dump",
      "torque": "not in dump",
      "items": [
       {
        "frame": "mix_7221744.liggghts",
        "step": 7221744,
        "cmp": "differs",
        "first_difference": {
         "byte": 209,
         "line": 10
        },
        "numeric": {
         "step_a": 7221744,
         "step_b": 7221744,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.0006454820662860985,
          "velocity": 0.4207291686989617,
          "force_total": 0.00870566370980378
         },
         "n_atoms_differ": {
          "position": 99162,
          "velocity": 99162,
          "force_total": 86041
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       },
       {
        "frame": "mix_7254720.liggghts",
        "step": 7254720,
        "cmp": "differs",
        "first_difference": {
         "byte": 209,
         "line": 10
        },
        "numeric": {
         "step_a": 7254720,
         "step_b": 7254720,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.0019973132465525194,
          "velocity": 0.3616711812390826,
          "force_total": 0.0045378036488361384
         },
         "n_atoms_differ": {
          "position": 99868,
          "velocity": 99868,
          "force_total": 87781
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       },
       {
        "frame": "mix_7287696.liggghts",
        "step": 7287696,
        "cmp": "differs",
        "first_difference": {
         "byte": 203,
         "line": 10
        },
        "numeric": {
         "step_a": 7287696,
         "step_b": 7287696,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.003913631126370519,
          "velocity": 0.6968408867634811,
          "force_total": 0.0032265957028955582
         },
         "n_atoms_differ": {
          "position": 99973,
          "velocity": 99973,
          "force_total": 88162
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       },
       {
        "frame": "mix_7320672.liggghts",
        "step": 7320672,
        "cmp": "differs",
        "first_difference": {
         "byte": 209,
         "line": 10
        },
        "numeric": {
         "step_a": 7320672,
         "step_b": 7320672,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.006323927762821974,
          "velocity": 0.5590255112935498,
          "force_total": 0.0012830150502902782
         },
         "n_atoms_differ": {
          "position": 99994,
          "velocity": 99994,
          "force_total": 88492
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       }
      ]
     },
     "note": "trajectory after the checkpoint comes from the resume job; it may differ from an uninterrupted run (periodic restart contact history is one step older). Pre-resume dumps of the overlap frames are kept in post_pre_resume_7200000/."
    }
   }
  },
  "B2S4C": {
   "wave": 3,
   "role": "C",
   "seed": 104395301,
   "ratio": 1.0,
   "kind": "resumed",
   "original_job": "393710",
   "job": "400133",
   "pointer": "resume_20261208/return.json",
   "directory": "collection_resume_iejz_cvu",
   "archives": {
    "b2_report.tar.gz": "d4e892bd1f62efe20b0f56ee692a5d4b41a9015bb061c66a40d95bf04df69928",
    "b2_full_result.tar.gz": "22362c538335c0df2c5f69d05cd5aa071cbcfdeb68969d0b0926fac2caa5a7de"
   },
   "record": {
    "case": "MIXER_B2_B2S4C",
    "role": "B2S4C",
    "ratio": 1.0,
    "fr": 0.0827,
    "seed": 104395301,
    "release_pin": "489e0f0e62c3b70df66b335038cb26726f3a2e24",
    "job_id": "400133",
    "job_end_id": "400133",
    "label": "DEVELOPMENT_DATA_ONLY",
    "scheduler": {
     "job_id": "400133",
     "state": "COMPLETED",
     "exit_code": "0:0",
     "raw": [
      "400133",
      "COMPLETED",
      "0:0",
      "04:04:11",
      "2026-12-08T16:24:06",
      "2026-12-08T20:28:17"
     ]
    },
    "runner_rc": 0,
    "frame_count": 234,
    "exact_frame_names": true,
    "post_runtime_matches": true,
    "w9": "LIVE_TERMINAL_MATCH",
    "post_runtime_error": null,
    "post_start_unix": 1796729336.2912261,
    "post_finished_unix": 1796729364.1427927,
    "job_end_unix": 1796729297.2215626,
    "disposition": "COMPLETE",
    "return_ready": true,
    "resume": {
     "label": "RESUMED_FROM_CHECKPOINT",
     "tool": "mixer_b2_resume/2 (2026-12-08)",
     "tool_sha256": "3908a4c9d6321ebc476766694e7d65fc5293c15ab28a174416fa8818307a727d",
     "make_mixer_resume_sha256": "0505c5035f080b438bfc912a7853a23735304cdb9d36368125f3a6bcd67022bf",
     "original_job_id": "393710",
     "original_return": {
      "directory": "collection_h_ut6s8u",
      "archive_hashes": {
       "b2_report.tar.gz": "b2496f970709f72983f8604c95a786b127819e0a111e26d400ea939374934110",
       "b2_full_result.tar.gz": "94b439d83fa2c9eb313a1d61509d1b4492c476baa8def7d8b58f3aa9453582f9"
      },
      "disposition": "TECH_MISSING_TIMEOUT",
      "frame_count": 210
     },
     "checkpoint_step": 6800000,
     "checkpoint_file": "restart/b.bin",
     "checkpoint_choice": "newest",
     "progress": {
      "log_step": 6830000,
      "dump_step": 6924960,
      "dump_file": "mix_6924960.liggghts",
      "dump_incomplete": [],
      "step": 6924960,
      "source": "dump"
     },
     "checkpoint_sha256": "878aedd90dfe9d21984e6dd924b6d0010156a2ce2c0b56ee2f4512f0b90514be",
     "resume_receipt_sha256": "cb88bfb476905d8fc59ee5c53f9f7c8f9212b60cf9a4bff5066df27580b070c1",
     "in_resume_sha256": "cee4a72f8491bb82cb5354e3d21619c64d5e3bfe1474437e3788bd74d7890161",
     "frames_from_original": 206,
     "frames_from_resume": 28,
     "smoke": {
      "attempt": 1,
      "job_id": "400125",
      "result": "PASS"
     },
     "walltime": "0-10:00:00",
     "live_monitor": true,
     "overlap": {
      "frames": 4,
      "identical": 0,
      "differs": 4,
      "missing": 0,
      "error": 0,
      "max_abs": {
       "position": 0.003212728670832242,
       "velocity": 0.5047199927548959,
       "force_total": 0.008936617391190987
      },
      "tangential_force": "not in dump",
      "torque": "not in dump",
      "items": [
       {
        "frame": "mix_6826032.liggghts",
        "step": 6826032,
        "cmp": "differs",
        "first_difference": {
         "byte": 209,
         "line": 10
        },
        "numeric": {
         "step_a": 6826032,
         "step_b": 6826032,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.0007261091060165677,
          "velocity": 0.3946228310768475,
          "force_total": 0.0020366869521742333
         },
         "n_atoms_differ": {
          "position": 99420,
          "velocity": 99420,
          "force_total": 87620
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       },
       {
        "frame": "mix_6859008.liggghts",
        "step": 6859008,
        "cmp": "differs",
        "first_difference": {
         "byte": 208,
         "line": 10
        },
        "numeric": {
         "step_a": 6859008,
         "step_b": 6859008,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.0013087496695343111,
          "velocity": 0.4359412123770186,
          "force_total": 0.008936617391190987
         },
         "n_atoms_differ": {
          "position": 99918,
          "velocity": 99918,
          "force_total": 88281
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       },
       {
        "frame": "mix_6891984.liggghts",
        "step": 6891984,
        "cmp": "differs",
        "first_difference": {
         "byte": 208,
         "line": 10
        },
        "numeric": {
         "step_a": 6891984,
         "step_b": 6891984,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.0020546359124575466,
          "velocity": 0.5047199927548959,
          "force_total": 0.0027010895392243347
         },
         "n_atoms_differ": {
          "position": 99984,
          "velocity": 99984,
          "force_total": 87748
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       },
       {
        "frame": "mix_6924960.liggghts",
        "step": 6924960,
        "cmp": "differs",
        "first_difference": {
         "byte": 208,
         "line": 10
        },
        "numeric": {
         "step_a": 6924960,
         "step_b": 6924960,
         "atoms_a": 100000,
         "atoms_b": 100000,
         "columns_same": true,
         "ids_same": true,
         "max_abs": {
          "position": 0.003212728670832242,
          "velocity": 0.3802910475501016,
          "force_total": 0.007748369002633877
         },
         "n_atoms_differ": {
          "position": 99997,
          "velocity": 99997,
          "force_total": 87451
         },
         "tangential_force": "not in dump",
         "torque": "not in dump",
         "type_differ": 0,
         "radius_differ": 0
        }
       }
      ]
     },
     "note": "trajectory after the checkpoint comes from the resume job; it may differ from an uninterrupted run (periodic restart contact history is one step older). Pre-resume dumps of the overlap frames are kept in post_pre_resume_6800000/."
    }
   }
  }
 }
}
""")


class Stop(Exception):
    def __init__(self, msg, code="stop"):
        Exception.__init__(self, msg)
        self.code = code


class Refuse(ValueError):
    """A refusal of one arm with a code (never carries a value)."""

    def __init__(self, msg, code):
        ValueError.__init__(self, msg)
        self.code = code


def need(ok, msg, code="stop"):
    if not ok:
        raise Stop(msg, code)


def refuse(ok, msg, code):
    if not ok:
        raise Refuse(msg, code)


def load_profile():
    p = os.environ.get("MB2READ_PROFILE") or ""
    if p:
        raw = Path(p).read_bytes()
        prof = json.loads(raw.decode("utf-8"))
        prof["_label"] = "TEST:" + hashlib.sha256(raw).hexdigest()[:12]
        return prof
    prof = copy.deepcopy(EMBEDDED)
    prof["_label"] = "embedded"
    return prof


PROFILE = load_profile()
HOME = (os.environ.get("HOME") or "").rstrip("/")
HOMES = sorted({h for h in (HOME, os.path.realpath(HOME).rstrip("/") if HOME else "") if h}, key=len, reverse=True)


# ───────────────────────── small helpers ─────────────────────────
def say(msg=""):
    print(msg, flush=True)


def show(p):
    s = str(p)
    for h in HOMES:
        if s == h or s.startswith(h + "/"):
            return "~" + s[len(h):]
    return s


def scrub(text, extra=()):
    s = str(text)
    for a in list(extra) + HOMES:
        if a:
            s = s.replace(a, "~" if a in HOMES else "<stage>")
    return s[:600]


def sha_b(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(p):
    h = hashlib.sha256()
    with open(str(p), "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_json(p):
    return json.loads(Path(p).read_bytes().decode("utf-8"))


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False, sort_keys=True) + "\n"


def put_x(p, obj):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    text = dumps(obj)
    for h in HOMES:
        if h and h in text:
            raise Stop("output would carry the home path — refused: " + p.name, "hygiene")
    with p.open("x", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())


def run_cmd(argv, timeout=120):
    return subprocess.run([str(a) for a in argv], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True, timeout=timeout)


def stamp_of(p):
    s = Path(p).stat()
    return (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)


class HashReader(io.RawIOBase):
    """Read-through sha256 of the compressed archive bytes, so the bytes that are unpacked are the bytes that are hashed."""

    def __init__(self, f):
        io.RawIOBase.__init__(self)
        self.f = f
        self.h = hashlib.sha256()
        self.n = 0

    def readable(self):
        return True

    def readinto(self, b):
        data = self.f.read(len(b))
        n = len(data)
        b[:n] = data
        self.h.update(data)
        self.n += n
        return n


# ───────────────────────── observer ─────────────────────────
def load_observer(obs_dir, approved):
    """The registered observer with its eight bound dependencies; every file must equal the approved B set."""
    obs_dir = Path(obs_dir)
    for name, want in approved.items():
        p = obs_dir / (name + ".py")
        need(p.is_file() and not p.is_symlink(), "observer file missing: observer/" + name + ".py", "observer_sha")
        need(sha_file(p) == want, "observer/" + name + ".py differs from the approved sha256", "observer_sha")
    spec = importlib.util.spec_from_file_location("mixer_precal_observe", str(obs_dir / "mixer_precal_observe.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    need(mod._BOOT_ERROR is None, "observer bootstrap failed: " + scrub(mod._BOOT_ERROR), "observer_boot")
    need(mod._BOUND_DIGESTS == approved, "observer bound digests differ from the approved set", "observer_sha")
    return mod


def reference_binding(obs, prof, role):
    """PRECAL_R1_B2_<role> geometry from the registered preparation recipe (synthetic dict in tests)."""
    if prof.get("reference") == "synthetic":
        B = copy.deepcopy(prof["reference_bindings"][role])
    else:
        refid = prof["reference"] + "_" + role
        item = obs.preparation.prepare_case(refid)
        B = obs.validate_case(refid, item["deck"], item["meta"])
    obs._check_binding(B, B["case_id"])
    need(B["role"] == role, "reference role differs", "reference")
    return B


def make_qualifier(prof, arm, ref):
    e = prof["arms"][arm]
    case = "MIXER_B2_" + arm
    files = prof["waves"][str(e["wave"])]["files"]
    want_deck = files["assets/%s/in.mixer" % arm]

    def bind(cid, deck, meta):
        refuse(cid == case, "case name differs from the arm", "deck")
        refuse(type(deck) is bytes and sha_b(deck) == want_deck, "in.mixer differs from the release asset of " + arm, "deck")
        refuse(type(meta) is dict and meta.get("deck_sha256") == sha_b(deck) and meta.get("deck_bytes") == len(deck),
               "deck_meta.json does not bind the deck bytes", "meta")
        refuse(meta.get("seed") == e["seed"], "deck_meta.json seed differs from the registered seed of " + arm, "meta")
        B = copy.deepcopy(ref)
        B.update(case_id=case, seed=e["seed"])
        B["frame_pm"] = dict(B["frame_pm"], seed=e["seed"])
        return B
    return bind


def native_log(obs):
    orig = obs._log_contract

    def contract(raw, runs, facts=None):
        try:
            res = orig(raw, runs, facts)
        except obs.Tech as exc:
            raise Refuse("registered log contract: " + str(exc), "log_contract")
        return dict(res, rule="native")
    return contract


def _rows_of(obs, lines, what):
    rows = []
    for ln in lines:
        if not ln.strip(" \t"):
            continue
        refuse(not ln.startswith("Loop time of"), what + ": unexpected Loop line", "rlc1_log")
        refuse(ln.isascii(), what + ": non-ASCII line inside the thermo table", "rlc1_log")
        m = obs._THERMO_ROW.fullmatch(ln)
        refuse(m is not None and all(obs._THERMO_VALUE.fullmatch(x) for x in m.groups()[2:]),
               what + ": invalid five-column thermo row", "rlc1_log")
        refuse(all(math.isfinite(float(x)) for x in m.groups()), what + ": nonfinite thermo row", "rlc1_log")
        rows.append((int(m.group(1)), int(m.group(2))))
    return rows


def rlc1_contract(obs, raw_orig, runs, facts, resume_raw, in_resume_raw, rs):
    """RLC-1 — the registered fresh four-run log contract split over a resumed arm's two logs (README section 4).

    original log.liggghts : the registered contract on the text before the fourth thermo table with the first three
                            runs (1, F, F), then the cut fourth table: rows only, setup row = rotation start, steps
                            increasing below the run total, atom count = end of run 3, no Loop line (a partial last
                            line without newline is dropped and recorded)
    log.resume.liggghts   : one RESUME_STEP line = checkpoint, one read_restart echo = checkpoint file, one thermo
                            table from the checkpoint to the run total with the same atom count, one Loop line for
                            (total - checkpoint) steps, ERROR words only as echoed in.resume comments
    in.resume             : one read_restart of the checkpoint file, one `run <total> upto`, no create_box, no insert
    """
    refuse(len(runs) == 4, "four-run deck required", "rlc1_log")
    total, rot = sum(runs), sum(runs[:3])
    ckpt, ckfile = rs.get("checkpoint_step"), rs.get("checkpoint_file")
    refuse(type(ckpt) is int and rot <= ckpt < total and type(ckfile) is str and ckfile, "checkpoint record", "rlc1_log")
    text = raw_orig.decode("utf-8")
    lines = text.split("\n")
    partial = None
    if not text.endswith("\n"):
        partial = len(lines[-1])
    lines = lines[:-1]
    heads = [i for i, ln in enumerate(lines) if ln.isascii() and obs._THERMO_HEADER.fullmatch(ln)]
    refuse(len(heads) == 4, "original log must hold four thermo tables (three complete runs and the cut fourth), has %d"
           % len(heads), "rlc1_log")
    prefix = ("\n".join(lines[:heads[3]]) + "\n").encode("utf-8")
    try:
        first3 = obs._log_contract(prefix, runs[:3], facts)
    except obs.Tech as exc:
        raise Refuse("original log (first three runs): " + str(exc), "rlc1_log")
    loops = [obs._LOOP_LINE.fullmatch(ln) for ln in lines[:heads[3]] if ln.startswith("Loop time of")]
    refuse(len(loops) == 3 and all(loops), "original log: three Loop lines before the fourth table", "rlc1_log")
    atoms = int(loops[2].group(3))
    cut = _rows_of(obs, lines[heads[3] + 1:], "original log, cut fourth run")
    refuse(cut, "original log: the cut fourth run has no thermo row", "rlc1_log")
    refuse(cut[0][0] == rot, "original log: the fourth table does not start at the rotation start", "rlc1_log")
    refuse(all(b[0] > a[0] for a, b in zip(cut, cut[1:])) and cut[-1][0] < total,
           "original log: fourth-table steps not increasing below the run total", "rlc1_log")
    refuse(all(a == atoms for _, a in cut), "original log: atom count changed in the cut fourth run", "rlc1_log")
    # resume log
    rtext = resume_raw.decode("utf-8")
    rlines = rtext.splitlines()
    rstep = [i for i, ln in enumerate(rlines) if re.fullmatch(r"RESUME_STEP ([0-9]+)[ \t]*", ln)]
    refuse(len(rstep) == 1 and int(rlines[rstep[0]].split()[1]) == ckpt, "resume log: one RESUME_STEP = checkpoint",
           "rlc1_log")
    rr = [m.group(1) for m in (re.fullmatch(r"read_restart[ \t]+(\S+)[ \t]*", ln) for ln in rlines) if m]
    refuse(rr == [ckfile], "resume log: one read_restart echo of the checkpoint file", "rlc1_log")
    rfacts = obs._deck_log_facts(in_resume_raw)
    refuse(not rfacts["insert_fix_run"], "resume deck must not insert particles", "rlc1_log")
    echoes = {}
    for ln in rlines:
        if obs._ERROR_LINE.search(ln):
            k = ln.rstrip()
            echoes[k] = echoes.get(k, 0) + 1
            refuse(echoes[k] <= rfacts["comment_lines"].get(k, 0), "resume log: ERROR line", "rlc1_log")
    rheads = [i for i, ln in enumerate(rlines) if ln.isascii() and obs._THERMO_HEADER.fullmatch(ln)]
    refuse(len(rheads) == 1 and rheads[0] > rstep[0], "resume log: exactly one thermo table after RESUME_STEP", "rlc1_log")
    rloops = [i for i, ln in enumerate(rlines) if ln.startswith("Loop time of")]
    refuse(len(rloops) == 1 and rloops[0] > rheads[0], "resume log: exactly one Loop line after its table", "rlc1_log")
    lm = obs._LOOP_LINE.fullmatch(rlines[rloops[0]])
    refuse(lm is not None, "resume log: malformed Loop line", "rlc1_log")
    rrows = _rows_of(obs, rlines[rheads[0] + 1:rloops[0]], "resume log")
    refuse(rrows and rrows[0][0] == ckpt and rrows[-1][0] == total and all(b[0] > a[0] for a, b in zip(rrows, rrows[1:])),
           "resume log: table from the checkpoint to the run total", "rlc1_log")
    refuse(all(a == atoms for _, a in rrows), "resume log: atom count differs from the original run", "rlc1_log")
    refuse(int(lm.group(2)) == total - ckpt and int(lm.group(3)) == atoms, "resume log: Loop steps or atoms", "rlc1_log")
    # resume deck
    D = obs.preparation.rb.read_deck(in_resume_raw.decode("utf-8"))
    cmds = [t for _, t in D["cmds"]]
    runs_r = [t for t in cmds if t[:1] == ["run"]]
    refuse(runs_r == [["run", str(total), "upto"]], "in.resume must run `run <total> upto` once", "rlc1_log")
    refuse([t[1:] for t in cmds if t[:1] == ["read_restart"]] == [[ckfile]], "in.resume read_restart", "rlc1_log")
    refuse(not [t for t in cmds if t[:1] == ["create_box"]], "in.resume must not create a box", "rlc1_log")
    return dict(status="MATCH_RLC1", rule="RLC-1", original_first_three=first3, original_cut_rows=len(cut),
                original_cut_last_step=cut[-1][0], original_partial_last_line_chars=partial,
                resume_rows=len(rrows), resume_loop_steps=int(lm.group(2)), resume_loop_procs=int(lm.group(1)),
                atoms=atoms, checkpoint_step=ckpt, checkpoint_file=ckfile,
                limitation="RLC-1 is the README section 4 rule (first-author decision); not the registered fresh-run "
                           "contract")


def make_rlc1(obs, run_dir, rs, sources):
    def contract(raw, runs, facts=None):
        res = obs._read(Path(run_dir) / "log.resume.liggghts", sources)
        ir = obs._read(Path(run_dir) / "in.resume", sources)
        return rlc1_contract(obs, raw, runs, facts or dict(comment_lines={}, insert_fix_run={}), res, ir, rs)
    return contract


# ───────────────────────── locating (login node and job) ─────────────────────────
def walk(top, prof):
    top = Path(top).resolve()
    base = len(top.parts)
    found = {a: [] for a in ORDER}
    for dirpath, dirnames, filenames in os.walk(str(top)):
        d = Path(dirpath)
        depth = len(d.parts) - base
        if "arms" in dirnames and "release.json" in filenames:
            for a in ORDER:
                r = d / "arms" / a / ("MIXER_B2_" + a)
                if r.is_dir() and not any(x.is_symlink() for x in (d / "arms", d / "arms" / a, r)):
                    found[a].append(r.resolve())
        keep = []
        if depth < MAXDEPTH:
            for n in dirnames:
                if n in PRUNE or n.startswith((".", "post", "restart", "collection_", "smoke_", "resume_",
                                               "mixer_b2_readout_")):
                    continue
                if (d / n).is_symlink():
                    continue
                keep.append(n)
        dirnames[:] = sorted(keep)
    return found


def identity_gaps(prof, arm, run):
    e = prof["arms"][arm]
    root = run.parent.parent.parent
    why = []
    try:
        rel = read_json(root / "release.json")
    except (OSError, ValueError):
        return ["release.json unreadable"]
    if not rel.get("pin") == prof["release_pin"]:
        why.append("release pin")
    if not (rel.get("arms") or {}).get(arm) == e["ratio"]:
        why.append("arm not in release")
    try:
        sub = read_json(run.parent / "submission.json")
    except (OSError, ValueError):
        sub = {}
    if not str(sub.get("job_id")) == e["original_job"]:
        why.append("original job id")
    return why


def locate(prof, search_root):
    found = walk(search_root, prof)
    out, problems = {}, []
    for a in ORDER:
        good = [r for r in found[a] if not identity_gaps(prof, a, r)]
        for r in found[a]:
            if r not in good:
                say("  ignored: %s (%s)" % (show(r), " · ".join(identity_gaps(prof, a, r))))
        if not good:
            problems.append(("missing", "%s: run folder not found under %s (arms/%s/MIXER_B2_%s · release pin · job %s)"
                             % (a, show(search_root), a, a, prof["arms"][a]["original_job"])))
        elif len(good) > 1:
            problems.append(("ambiguous", "%s: more than one installation: %s" % (a, " · ".join(show(r) for r in good))))
        else:
            out[a] = good[0]
    return out, problems


RELEASE_KEYS = ("pin", "arms", "seed", "wave", "fr", "NP", "dump_every", "expected_frames", "eval_rev2_frames_1based",
                "t0_ordinal", "prereg", "files")


def verify_release(prof, arm, run):
    e = prof["arms"][arm]
    rel = read_json(run.parent.parent.parent / "release.json")
    want = prof["waves"][str(e["wave"])]
    bad = [k for k in RELEASE_KEYS if not canon(rel.get(k)) == canon(want.get(k))]
    need(not bad, "%s: release.json differs from the committed wave %d release in %s" % (arm, e["wave"], ", ".join(bad)),
         "release")


def verify_pointer(prof, arm, ctx):
    e = prof["arms"][arm]
    p = ctx / e["pointer"]
    need(p.is_file() and not p.is_symlink(), "%s: return pointer missing (%s)" % (arm, e["pointer"]), "pointer")
    r = read_json(p)
    body = {k: v for k, v in r.items() if k not in ("directory", "archive_hashes")}
    if not canon(body) == canon(e["record"]):
        keys = sorted(set(body) | set(e["record"]))
        diff = [k for k in keys if not canon(body.get(k)) == canon(e["record"].get(k))]
        raise Stop("%s: return record differs from the committed receipt in %s" % (arm, ", ".join(diff)), "record")
    need(r.get("directory") == e["directory"], "%s: return directory differs from the committed receipt" % arm, "record")
    need(r.get("archive_hashes") == e["archives"], "%s: archive hashes differ from the committed receipt" % arm, "record")
    return r, sha_file(p)


def verify_sums(prof, arm, ctx):
    e = prof["arms"][arm]
    coll = ctx / e["directory"]
    need(coll.is_dir() and not coll.is_symlink(), "%s: collection folder missing (%s)" % (arm, e["directory"]), "collection")
    sums = coll / "SHA256SUMS"
    need(sums.is_file(), "%s: SHA256SUMS missing" % arm, "collection")
    lines = sums.read_text(encoding="ascii").splitlines()
    need(len(lines) == 2 and set(lines) == {"%s  %s" % (h, n) for n, h in e["archives"].items()},
         "%s: SHA256SUMS differs from the committed receipt" % arm, "sums")
    sizes = {}
    for n in e["archives"]:
        f = coll / n
        need(f.is_file() and not f.is_symlink(), "%s: archive missing: %s" % (arm, n), "collection")
        sizes[n] = f.stat().st_size
    return coll, sizes


def source_report(root):
    """source.tar.gz of a wave root (registration section 2 names it): sha256 and whether its release.json member
    equals the installed release.json.  Report only — the repository holds no committed sha256 for it."""
    p = Path(root) / "source.tar.gz"
    if not p.is_file() or p.is_symlink():
        return dict(present=False)
    out = dict(present=True, sha256=sha_file(p), bytes=p.stat().st_size, release_member_equal=None)
    try:
        with tarfile.open(str(p), "r:gz") as t:
            m = [x for x in t.getmembers() if x.name in ("release.json", "./release.json") and x.isfile()]
            if len(m) == 1:
                out["release_member_equal"] = t.extractfile(m[0]).read() == (Path(root) / "release.json").read_bytes()
    except (tarfile.TarError, OSError, EOFError, zlib.error):
        out["release_member_equal"] = "unreadable"
    return out


def original_bundle_report(prof, arm, ctx):
    """Resumed arms: the original TIMEOUT collection named in the resume record (amendment section 5 binds its hashes
    to the resume record).  Report only: is its SHA256SUMS still the recorded pair?"""
    e = prof["arms"][arm]
    if not e["kind"] == "resumed":
        return None
    orig = e["record"]["resume"]["original_return"]
    sums = ctx / orig["directory"] / "SHA256SUMS"
    if not sums.is_file():
        return dict(present=False)
    lines = set(sums.read_text(encoding="ascii").splitlines())
    return dict(present=True, sums_match=lines == {"%s  %s" % (h, n) for n, h in orig["archive_hashes"].items()})


def inspect_all(prof, search_root):
    problems, facts = [], {}
    arms, probs = locate(prof, search_root)
    problems += probs
    for a in ORDER:
        if a not in arms:
            continue
        run = arms[a]
        ctx = run.parent
        try:
            verify_release(prof, a, run)
            rec, psha = verify_pointer(prof, a, ctx)
            coll, sizes = verify_sums(prof, a, ctx)
            facts[a] = dict(run=run, ctx=ctx, coll=coll, sizes=sizes, pointer_sha256=psha, record=rec,
                            source=source_report(run.parent.parent.parent),
                            original_bundle=original_bundle_report(prof, a, ctx))
        except Stop as exc:
            problems.append((exc.code, str(exc)))
        except (OSError, ValueError, KeyError) as exc:
            problems.append(("record", "%s: %s" % (a, scrub(exc))))
    return facts, problems


def env_versions():
    out = {"python": sys.version.split()[0]}
    for m in ("numpy", "scipy"):
        try:
            mod = importlib.import_module(m)
            out[m] = getattr(mod, "__version__", "unknown")
        except ImportError:
            out[m] = None
    return out


def squeue_rows():
    user = os.environ.get("USER") or ""
    need(user, "USER is not set", "env")
    last = ""
    for i in range(3):
        try:
            r = run_cmd(["squeue", "-h", "-u", user, "-o", "%i|%j|%T|%C|%q|%P|%M|%L"], 60)
        except (OSError, subprocess.SubprocessError) as exc:
            last = str(exc)
        else:
            if r.returncode == 0:
                rows = []
                for line in r.stdout.splitlines():
                    if not line.strip():
                        continue
                    c = [x.strip() for x in line.split("|")]
                    need(len(c) == 8 and c[3].isdigit(), "squeue line not understood: " + line, "squeue")
                    rows.append(dict(id=c[0], name=c[1], state=c[2], cpus=int(c[3]), qos=c[4], partition=c[5]))
                return rows
            last = (r.stderr or r.stdout).strip()
        if i < 2:
            time.sleep(2)
    raise Stop("squeue failed three times — not read as an empty queue (" + scrub(last) + ")", "squeue")


def queue_facts(rows):
    same = [r for r in rows if r["name"] == JOB_NAME]
    used = sum(r["cpus"] for r in rows if r["qos"] in (QOS, "") and r["state"] not in TERMINAL)
    return same, used


def disk_need(facts):
    total = 0
    for a, f in facts.items():
        t0 = f["run"] / "post" / ("mix_%d.liggghts" % (PROFILE["t0_ordinal"] * PROFILE["dump_every"]))
        frame = t0.stat().st_size if t0.is_file() else 32 * 1024 ** 2
        total += int(1.25 * 101 * frame) + 64 * 1024 ** 2
    return total + 2 * 1024 ** 3


def free_bytes(p):
    v = os.statvfs(str(p))
    return v.f_bavail * v.f_frsize


def print_arm_line(a, f):
    e = PROFILE["arms"][a]
    rec = f["record"]
    mb = sum(f["sizes"].values()) // (1024 ** 2)
    say("CHECK_ARM %s role=%s seed=%d kind=%s job=%s w9=%s disposition=%s record=ok sums=ok archives_mb=%d" % (
        a, e["role"], e["seed"], e["kind"], e["job"], rec.get("w9"), rec.get("disposition"), mb))


def run_check(search_root, quiet=False):
    """All login-node checks.  Returns (facts, problems, env, queue)."""
    problems = []
    obs = None
    env = env_versions()
    if not env.get("numpy") or not env.get("scipy"):
        problems.append(("env", "numpy and scipy must import in this interpreter (conda env myenv or MB2READ_PY)"))
    try:
        obs = load_observer(OBS_DIR, PROFILE["observer"])
        need(PROFILE["observer"][PROFILE["registered_observer"]] == sha_file(OBS_DIR / "mixer_precal_observe.py"),
             "registered observer sha differs", "observer_sha")
    except Stop as exc:
        problems.append((exc.code, str(exc)))
    except Exception as exc:  # an import failure of numpy/scipy inside the observer
        problems.append(("observer_boot", scrub(repr(exc))))
    facts, probs = inspect_all(PROFILE, search_root)
    problems += probs
    if not quiet:
        for a in ORDER:
            if a in facts:
                print_arm_line(a, facts[a])
        for w in sorted({PROFILE["arms"][a]["wave"] for a in facts}):
            a = next(x for x in ORDER if x in facts and PROFILE["arms"][x]["wave"] == w)
            src = facts[a]["source"]
            say("CHECK_SOURCE wave=%d source_tar=%s release_member_equal=%s (report only)" % (
                w, "present" if src["present"] else "absent",
                {True: "yes", False: "no", None: "-"}.get(src.get("release_member_equal"), "unreadable")))
    queue = None
    try:
        rows = squeue_rows()
        same, used = queue_facts(rows)
        queue = dict(same_name=len(same), cpu60_used=used)
    except Stop as exc:
        problems.append((exc.code, str(exc)))
    need_b = disk_need(facts) if facts else 0
    free = free_bytes(HERE)
    if need_b and free < need_b:
        problems.append(("disk", "free %d GB < needed %d GB under the tool folder" % (free // 1024 ** 3, need_b // 1024 ** 3)))
    if not quiet:
        say("CHECK_ENV python=%s numpy=%s scipy=%s observer=%s" % (
            "ok", "ok" if env.get("numpy") else "missing", "ok" if env.get("scipy") else "missing",
            "ok(9)" if obs is not None else "refused"))
        if queue is not None:
            say("CHECK_QUEUE same_name=%d cpu60_used=%d cap=%d new=%d" % (queue["same_name"], queue["cpu60_used"], CAP, CPUS))
        say("CHECK_DISK free_gb=%d need_gb=%d" % (free // 1024 ** 3, max(need_b // 1024 ** 3, 1)))
        say("CHECK_RULES b2s3c: ga = B2S3C missing (RECOVERY_ONLY) · na = B2S3C read if post_runtime_matches · "
            "resumed arms need --resumed-log rlc1 · count-rule observer | registered3")
    return facts, problems, env, queue, obs


def stop_lines(problems):
    for code, msg in problems:
        say("⛔ [%s] %s" % (code, msg))
    say("STOP codes=%s" % ",".join(sorted({c for c, _ in problems})))


# ───────────────────────── commands: check · start · status · show · selfcheck ─────────────────────────
def cmd_check(args):
    say("[mb2read] check — %s · profile %s (reads only)" % (TOOL, PROFILE["_label"]))
    facts, problems, env, queue, obs = run_check(Path(args.search_root or HOME))
    if queue is not None and queue["same_name"]:
        problems.append(("same_name", "a job named %s is in the queue" % JOB_NAME))
    if problems:
        stop_lines(problems)
        return 2
    say("CHECK_OK arms=%d" % len(facts))
    say("next = bash ~/%s/mb2read.sh start --b2s3c <ga|na> --resumed-log <none|rlc1> --count-rule <observer|registered3>"
        % HERE.name)
    return 0


def previous_runs():
    if not RUNS_DIR.is_dir():
        return []
    out = []
    for d in sorted(RUNS_DIR.iterdir()):
        s = d / "start.json"
        if s.is_file():
            try:
                out.append(dict(run=d.name, job_id=read_json(s).get("job_id")))
            except (OSError, ValueError):
                out.append(dict(run=d.name, job_id=None))
    return out


def job_script(run, py):
    q = shlex.quote
    return "\n".join([
        "#" + chr(33) + "/bin/bash",
        "# mixer B2 n=3 readout job - written by mixer_b2_readout.py (%s); do not edit" % TOOL,
        "set -u",
        "umask 077",
        "cd -- " + q(str(run)) + " || exit 2",
        "jid=${SLURM_JOB_ID:-}",
        "case \"$jid\" in ''|*[^0-9]*) echo 'HOLD: not a Slurm job' >&2; exit 2;; esac",
        "export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1",
        "exec " + q(py) + " -I -B " + q(str(TOOL_PATH)) + " job --run-dir " + q(str(run)),
    ]) + "\n"


def cmd_start(args):
    say("[mb2read] start — %s · profile %s" % (TOOL, PROFILE["_label"]))
    rules = dict(b2s3c=args.b2s3c, resumed_log=args.resumed_log, count_rule=args.count_rule)
    miss = [k for k, v in rules.items() if v is None]
    if miss:
        stop_lines([("rules_missing", "decide before the readout opens any value: --%s" % " --".join(
            m.replace("_", "-") for m in miss))])
        return 2
    bad = [k for k, v in rules.items() if v not in RULES[k]]
    if bad:
        stop_lines([("rules_value", "unknown rule value: " + ", ".join(bad))])
        return 2
    facts, problems, env, queue, obs = run_check(Path(args.search_root or HOME), quiet=True)
    prev = previous_runs()
    if prev and not args.again:
        problems.append(("previous_run", "a readout was already started (%s) — no automatic re-run; --again makes a "
                                         "new attempt" % ", ".join(p["run"] for p in prev)))
    if queue is not None:
        if queue["same_name"]:
            problems.append(("same_name", "a job named %s is in the queue — wait until it ends" % JOB_NAME))
        if queue["cpu60_used"] + CPUS > CAP:
            problems.append(("capacity", "cpu-60 already uses %d cores; %d more would exceed %d" % (
                queue["cpu60_used"], CPUS, CAP)))
    if problems or len(facts) < len(ORDER):
        stop_lines(problems or [("missing", "not all arms located")])
        return 2
    RUNS_DIR.mkdir(parents=True, exist_ok=True)
    attempt = len(prev) + 1
    run = RUNS_DIR / ("%s_%d" % (time.strftime("%Y%m%d-%H%M%S"), attempt))
    run.mkdir()
    plan = dict(schema="mixer_b2_readout_plan/1", tool=TOOL, tool_sha256=sha_file(TOOL_PATH),
                profile_label=PROFILE["_label"], rules=rules, attempt=attempt, created_unix=time.time(),
                python=sys.executable, cpus=CPUS,
                arms={a: dict(run=str(facts[a]["run"]), ctx=str(facts[a]["ctx"]), coll=str(facts[a]["coll"]),
                              pointer_sha256=facts[a]["pointer_sha256"], source=facts[a]["source"],
                              original_bundle=facts[a]["original_bundle"]) for a in ORDER})
    (run / "plan.json").write_text(json.dumps(plan, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    script = run / "job.sh"
    script.write_text(job_script(run, sys.executable), encoding="utf-8")
    argv = ["sbatch", "--parsable", "--no-requeue", "--partition=" + PARTITION, "--qos=" + QOS, "--nodes=1",
            "--ntasks=1", "--cpus-per-task=%d" % CPUS, "--time=" + WALL, "--job-name=" + JOB_NAME,
            "--chdir=" + str(run), "--output=" + str(run / "slurm.out"), "--error=" + str(run / "slurm.err"), str(script)]
    try:
        r = run_cmd(argv, timeout=24 * 3600)
    except (OSError, subprocess.SubprocessError) as exc:
        stop_lines([("sbatch", "sbatch did not answer: " + scrub(exc))])
        return 2
    m = re.fullmatch(r"([0-9]+)(;[\w.-]+)?", r.stdout.strip())
    if not (r.returncode == 0 and m):
        (run / "sbatch.reply").write_text("rc %d\n%s\n%s\n" % (r.returncode, r.stdout, r.stderr), encoding="utf-8")
        stop_lines([("sbatch", "sbatch refused or answered unclearly (rc %d) — no automatic retry; see %s" % (
            r.returncode, show(run / "sbatch.reply")))])
        return 2
    jid = m.group(1)
    (run / "start.json").write_text(json.dumps(dict(tool=TOOL, job_id=jid, rules=rules, attempt=attempt,
                                                    previous_attempts=prev, argv_shape=[a for a in argv if a.startswith("--")
                                                                                        and not a.startswith(("--chdir", "--output", "--error"))],
                                                    submitted_unix=time.time()), indent=2, sort_keys=True) + "\n",
                                    encoding="utf-8")
    say("START_OK job=%s run=%s rules=b2s3c:%s,resumed_log:%s,count_rule:%s" % (
        jid, show(run), rules["b2s3c"], rules["resumed_log"], rules["count_rule"]))
    say("next = bash ~/%s/mb2read.sh status   ·   after it ends: bash ~/%s/mb2read.sh show" % (HERE.name, HERE.name))
    return 0


def latest_run():
    if not RUNS_DIR.is_dir():
        return None
    runs = sorted(d for d in RUNS_DIR.iterdir() if (d / "start.json").is_file())
    return runs[-1] if runs else None


def job_state(jid):
    try:
        r = run_cmd(["sacct", "-n", "-P", "-j", jid, "--format=JobIDRaw,State,ExitCode,Elapsed,Start,End"], 60)
        for ln in r.stdout.splitlines():
            c = ln.split("|")
            if c[0] == jid and len(c) >= 3:
                return c[1].split()[0].rstrip("+"), c[2]
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        r = run_cmd(["squeue", "-h", "-j", jid, "-o", "%T"], 60)
        if r.returncode == 0 and r.stdout.strip():
            return r.stdout.strip().split()[0], ""
    except (OSError, subprocess.SubprocessError):
        pass
    return "UNKNOWN", ""


def cmd_status(args):
    run = latest_run()
    if run is None:
        say("STATUS no readout started")
        return 0
    st = read_json(run / "start.json")
    state, code = job_state(st["job_id"])
    done = len(list((run / "out" / "arms").glob("*.json"))) if (run / "out" / "arms").is_dir() else 0
    say("STATUS job=%s state=%s exit=%s arms_done=%d/6 outputs=%s run=%s" % (
        st["job_id"], state, code or "-", done, "yes" if (run / "out.tgz").is_file() else "no", show(run)))
    return 0


def screen_lines(run):
    lines = []
    readout = read_json(run / "out" / "readout.json")
    for a in ORDER:
        x = readout["arms"][a]
        lines.append("READOUT_ARM %s status=%s code=%s eligible=%s why=%s" % (
            a, x["status"], x.get("code") or "-", "yes" if x["eligible"] else "no", x["eligibility_code"]))
    lines.append("READOUT_PAIRS valid=%d of=3 aggregate=%s" % (readout["pairs_valid"], readout["aggregate"]["status"]))
    for ln in (run / "out" / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        lines.append("SHA256 " + ln)
    if (run / "out.tgz").is_file():
        lines.append("OUT_TGZ %s  %s" % (sha_file(run / "out.tgz"), show(run / "out.tgz")))
    return lines


def cmd_show(args):
    run = latest_run()
    if run is None or not (run / "out" / "readout.json").is_file():
        say("SHOW nothing finished yet (status first)")
        return 2
    for ln in screen_lines(run):
        say(ln)
    say("bring back = the single file out.tgz above (values are read only after it is uploaded)")
    return 0


def cmd_selfcheck(args):
    say("[mb2read] selfcheck — no data · profile %s" % PROFILE["_label"])
    obs = load_observer(OBS_DIR, PROFILE["observer"])
    reg = PROFILE["registered_observer"]
    need(sha_file(OBS_DIR / (reg + ".py")) == PROFILE["observer"][reg], "registered observer sha", "observer_sha")
    say("SELFCHECK_OBSERVER modules=9 registered=%s sha256=%s" % (reg, PROFILE["observer"][reg]))
    rc = PROFILE["registered_counts"]
    de, nfr, t0o = PROFILE["dump_every"], PROFILE["n_frames"], PROFILE["t0_ordinal"]
    for role in ("U", "C"):
        B = reference_binding(obs, PROFILE, role)
        if PROFILE.get("reference") == "synthetic":
            deck = None
        else:
            deck = obs.preparation.prepare_case(PROFILE["reference"] + "_" + role)["deck"]
        names = {1: "AM_P", 2: "AM_S", 3: "SE"}
        planned = {names[int(k)]: v for k, v in B["expected_counts"].items()}
        line = "SELFCHECK_REFERENCE role=%s case=%s planned=%s registered=%s" % (
            role, B["case_id"], ",".join("%s:%d" % (k, planned[k]) for k in ("AM_P", "AM_S", "SE")),
            ",".join("%s:%d" % (k, rc[k]) for k in ("AM_P", "AM_S", "SE")))
        if deck is not None:
            listing = [(k * de, Path("post/mix_%d.liggghts" % (k * de))) for k in range(1, nfr + 1)]
            fp = obs._frozen_plan(deck, B, listing)
            w0, w1 = fp["bin_steps"][0] // de, fp["bin_steps"][-1] // de
            need(fp["t0_step"] == t0o * de and [s // de for s in fp["bin_steps"]] == list(
                range(PROFILE["window"][0], PROFILE["window"][1] + 1)), "reference frame plan differs", "reference")
            need(fp["runs"] == PROFILE["runs"], "reference runs differ", "reference")
            line += " t0_ordinal=%d window=%d-%d runs=%s" % (fp["t0_step"] // de, w0, w1, ",".join(str(x) for x in fp["runs"]))
        say(line)
    for a in ORDER:
        e = PROFILE["arms"][a]
        w = PROFILE["waves"][str(e["wave"])]
        need(w["arms"].get(a) == e["ratio"] and w["seed"] == e["seed"], a + ": wave release", "reference")
        need("assets/%s/in.mixer" % a in w["files"] and "assets/%s/deck_meta.json" % a in w["files"], a + ": assets",
             "reference")
    say("SELFCHECK_OK")
    return 0


# ───────────────────────── job (inside Slurm) ─────────────────────────
def stage_archive(full, run_dir, arm, e, prof, want_sha):
    """Stream the full archive once (hashing it), hash every post/ frame, stage t0 + window + control files."""
    case = "MIXER_B2_" + arm
    de, nfr = prof["dump_every"], prof["n_frames"]
    selected = {prof["t0_ordinal"] * de} | {k * de for k in range(prof["window"][0], prof["window"][1] + 1)}
    want = set(CONTROL) | (set(RESUME_CONTROL) if e["kind"] == "resumed" else set())
    frames, controls, seen = {}, {}, set()
    pre, other = 0, 0
    st0 = stamp_of(full)
    with open(str(full), "rb") as raw:
        hr = HashReader(raw)
        try:
            with gzip.GzipFile(fileobj=io.BufferedReader(hr, 1 << 20), mode="rb") as gz:
                with tarfile.open(fileobj=gz, mode="r|") as tar:
                    for m in tar:
                        name = m.name
                        parts = name.split("/")
                        refuse(name not in seen, "duplicate archive member", "archive_member")
                        seen.add(name)
                        refuse(m.isfile() and len(parts) >= 2 and parts[0] == case and not name.startswith("/")
                               and "\\" not in name and all(p not in ("", ".", "..") for p in parts),
                               "archive member outside the arm run folder or not a regular file", "archive_member")
                        rel = "/".join(parts[1:])
                        mf = FRAME_RE.fullmatch(rel)
                        if mf is not None:
                            refuse(rel == "post/mix_%d.liggghts" % int(mf.group(1)),
                                   "non-canonical frame name under post/: " + rel, "frame_set")
                            refuse(int(mf.group(1)) not in frames, "two frames for one step under post/", "frame_set")
                        if mf is None and rel.startswith("post/"):
                            raise Refuse("unexpected file under post/: " + rel, "frame_set")
                        if mf is None and rel not in want:
                            if rel.startswith("post_pre_resume_"):
                                pre += 1
                            else:
                                other += 1
                            continue
                        refuse(m.size <= MEMBER_LIMIT, "archive member larger than the reader bound", "archive_member")
                        stage_it = rel in want or int(mf.group(1)) in selected
                        dst = None
                        if stage_it:
                            target = run_dir / rel
                            target.parent.mkdir(parents=True, exist_ok=True)
                            dst = target.open("xb")
                        h = hashlib.sha256()
                        n = 0
                        src = tar.extractfile(m)
                        for chunk in iter(lambda: src.read(1 << 20), b""):
                            h.update(chunk)
                            n += len(chunk)
                            if dst is not None:
                                dst.write(chunk)
                        if dst is not None:
                            dst.close()
                        refuse(n == m.size, "archive member shorter than its header", "archive_member")
                        if mf is not None:
                            frames[int(mf.group(1))] = dict(bytes=n, sha256=h.hexdigest(), staged=stage_it)
                        else:
                            controls[rel] = dict(bytes=n, sha256=h.hexdigest())
        except (tarfile.TarError, EOFError, OSError, zlib.error) as exc:
            if isinstance(exc, Refuse):
                raise
            raise Refuse("full archive not readable: " + type(exc).__name__, "archive_member")
        while hr.read(1 << 20):
            pass
    refuse(stamp_of(full) == st0, "archive changed while it was read", "archive_hash")
    refuse(hr.h.hexdigest() == want_sha, "b2_full_result.tar.gz differs from the committed receipt", "archive_hash")
    expect = {k * de for k in range(1, nfr + 1)}
    refuse(set(frames) == expect, "post/ frame names are not exactly the %d registered steps (archive holds %d)" % (
        nfr, len(frames)), "frame_set")
    return frames, controls, dict(pre_resume_dumps=pre, other_files=other, members=len(seen))


def check_controls(run_dir, arm, e, prof, record, controls):
    files = prof["waves"][str(e["wave"])]["files"]
    case = "MIXER_B2_" + arm
    need_names = ["in.mixer", "deck_meta.json", "log.liggghts", "job_start.json", "Drum.stl", "Front.stl", "Back.stl"]
    if e["kind"] == "resumed":
        need_names += list(RESUME_CONTROL)
    else:
        need_names += ["job_end.json"]
    for n in need_names:
        refuse(n in controls, "control file missing in the archive: " + n, "control_file")
    refuse(controls["in.mixer"]["sha256"] == files["assets/%s/in.mixer" % arm], "in.mixer differs from the release asset",
           "deck")
    refuse(controls["deck_meta.json"]["sha256"] == files["assets/%s/deck_meta.json" % arm],
           "deck_meta.json differs from the release asset", "meta")
    for n in ("Drum.stl", "Front.stl", "Back.stl"):
        refuse(controls[n]["sha256"] == files["assets/%s/%s" % (arm, n)], n + " differs from the release asset", "stl")
    js = read_json(run_dir / "job_start.json")
    refuse(str(js.get("job_id")) == e["original_job"] and js.get("case") == case, "job_start.json identity", "job_record")
    if e["kind"] == "fresh":
        je = read_json(run_dir / "job_end.json")
        refuse(str(je.get("job_id")) == e["job"] and type(je.get("returncode")) is int and je["returncode"] == 0
               and je.get("end_unix") == record["job_end_unix"], "job_end.json identity or return code", "job_record")
        return {}
    rs = record["resume"]
    original_end = None
    if "job_end.json" in controls:
        oe = read_json(run_dir / "job_end.json")
        refuse(str(oe.get("job_id")) == e["original_job"], "original job_end.json identity", "job_record")
        original_end = dict(present=True, returncode=oe.get("returncode"))
    s2 = read_json(run_dir / "job_start.resume.json")
    refuse(str(s2.get("job_id")) == e["job"] and s2.get("case") == case and s2.get("kind") == "resume",
           "job_start.resume.json identity", "job_record")
    e2 = read_json(run_dir / "job_end.resume.json")
    refuse(str(e2.get("job_id")) == e["job"] and type(e2.get("returncode")) is int and e2["returncode"] == 0
           and e2.get("end_unix") == record["job_end_unix"], "job_end.resume.json identity or return code", "job_record")
    refuse(controls["in.resume"]["sha256"] == rs.get("in_resume_sha256"), "in.resume differs from the resume record",
           "resume_record")
    refuse(controls["resume_receipt.json"]["sha256"] == rs.get("resume_receipt_sha256"),
           "resume_receipt.json differs from the resume record", "resume_record")
    rr = read_json(run_dir / "resume_receipt.json")
    total = sum(prof["runs"])
    refuse(rr.get("checkpoint_step") == rs.get("checkpoint_step") and rr.get("checkpoint_file") == rs.get("checkpoint_file")
           and rr.get("run_total") == total and rr.get("target") == total, "resume receipt checkpoint or target",
           "resume_record")
    de = prof["dump_every"]
    refuse(rs.get("frames_from_original") == rs["checkpoint_step"] // de and
           rs.get("frames_from_original", 0) + rs.get("frames_from_resume", 0) == prof["n_frames"],
           "resume record frame split", "resume_record")
    return dict(original_job_end=original_end or dict(present=False),
                checkpoint_step=rs["checkpoint_step"], checkpoint_file=rs["checkpoint_file"],
                frames_from_original=rs["frames_from_original"], frames_from_resume=rs["frames_from_resume"],
                original_job_id=rs.get("original_job_id"), in_resume_sha256=rs.get("in_resume_sha256"),
                resume_receipt_sha256=rs.get("resume_receipt_sha256"))


def canonical_itr(arr):
    import numpy as np
    ids = np.asarray(arr["id"], dtype=float).astype(np.int64)
    o = np.argsort(ids, kind="stable")
    t = np.asarray(arr["type"], dtype=float).astype(np.int64)[o]
    r = np.asarray(arr["radius"], dtype=float)[o]
    blob = ids[o].astype("<i8").tobytes() + t.astype("<i8").tobytes() + r.astype("<f8").tobytes()
    return sha_b(blob)


def count_of(value, n, what):
    refuse(type(value) in (float, int) and math.isfinite(value) and 0 <= value <= 1, what + " missing or invalid",
           "arithmetic")
    c = int(round(value * n))
    refuse(c / n == value, what + " is not an integer-count ratio of the SE denominator", "arithmetic")
    return c


def cmd_arm(args):
    run = Path(args.run_dir)
    plan = read_json(run / "plan.json")
    arm = args.arm
    out = run / "out" / "arms" / (arm + ".json")
    e = PROFILE["arms"][arm]
    loc = plan["arms"][arm]
    res = dict(schema="mixer_b2_readout_arm/1", label="DEVELOPMENT_DATA_ONLY", arm=arm, case="MIXER_B2_" + arm,
               role=e["role"], seed=e["seed"], ratio=e["ratio"], kind=e["kind"], status="TECH", code=None, reasons=[],
               started_unix=time.time())
    stage_root = None
    try:
        need(plan["profile_label"] == PROFILE["_label"], "profile changed since start", "profile")
        ctx = Path(loc["ctx"])
        record, psha = verify_pointer(PROFILE, arm, ctx)
        need(psha == loc["pointer_sha256"], "return pointer changed since start", "pointer")
        coll, sizes = verify_sums(PROFILE, arm, ctx)
        rep = sha_file(coll / "b2_report.tar.gz")
        refuse(rep == e["archives"]["b2_report.tar.gz"], "b2_report.tar.gz differs from the committed receipt",
               "archive_hash")
        res["archives"] = dict(e["archives"])
        obs = load_observer(OBS_DIR, PROFILE["observer"])
        ref = reference_binding(obs, PROFILE, e["role"])
        (run / "stage").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="stage_%s_" % arm, dir=str(run / "stage")) as tmpd:
            stage_root = tmpd
            run_dir = Path(tmpd) / ("MIXER_B2_" + arm)
            run_dir.mkdir()
            frames, controls, other = stage_archive(coll / "b2_full_result.tar.gz", run_dir, arm, e, PROFILE,
                                                    e["archives"]["b2_full_result.tar.gz"])
            res["frames"] = dict(names=len(frames), used=None, manifest_sha256=sha_b(canon(sorted(
                [s, f["sha256"]] for s, f in frames.items())).encode()), archive_other=other)
            res["controls"] = {k: v["sha256"] for k, v in sorted(controls.items())}
            rinfo = check_controls(run_dir, arm, e, PROFILE, record, controls)
            if rinfo:
                res["resume"] = rinfo
            g = dict(obs._load.__globals__)
            g["validate_case"] = make_qualifier(PROFILE, arm, ref)
            sources, listings, optional = {}, {}, {}
            if e["kind"] == "resumed" and plan["rules"]["resumed_log"] == "rlc1":
                g["_log_contract"] = make_rlc1(obs, run_dir, record["resume"], sources)
            else:
                g["_log_contract"] = native_log(obs)
            load = obs._load
            loader = types.FunctionType(load.__code__, g, load.__name__, load.__defaults__, load.__closure__)
            obs._verify_bound()
            data = loader("MIXER_B2_" + arm, str(run_dir), sources, listings, optional)
            fp = data["frame_plan"]
            de = PROFILE["dump_every"]
            refuse(fp["t0_step"] == PROFILE["t0_ordinal"] * de and [s // de for s in fp["bin_steps"]] == list(
                range(PROFILE["window"][0], PROFILE["window"][1] + 1)), "observer frame plan differs from registration",
                "frame_set")
            refuse([f["sha256"] for f in data["frames"]] == [frames[f["step"]]["sha256"] for f in data["frames"]],
                   "observed frame bytes differ from the archive manifest", "frame_set")
            res["frames"]["used"] = len(data["frames"])
            res["frames"]["used_sha256"] = [[f["step"], f["sha256"]] for f in data["frames"]]
            cl = data["completion_log"]
            res["completion_log"] = cl
            counts = data["counts"]
            names = {1: "AM_P", 2: "AM_S", 3: "SE"}
            observed = {names[int(k)]: v for k, v in counts["observed_by_type"].items()}
            res["counts"] = dict(observed=observed, planned={names[int(k)]: v for k, v in counts["planned_by_type"].items()},
                                 registered=dict(PROFILE["registered_counts"]),
                                 equal_registered=observed == PROFILE["registered_counts"],
                                 initial_missing=counts["initial_missing"], rule=counts["rule"])
            res["id_type_radius_sha256"] = canonical_itr(data["arrays"][0])
            n_se = observed["SE"]
            refuse(type(n_se) is int and n_se > 0, "SE denominator", "arithmetic")
            rows = []
            qrows = []
            pm = data["binding"]["frame_pm"]
            for step, arr in zip(fp["bin_steps"], data["arrays"][1:]):
                q = obs.contact.frame_quantities(arr, pm)
                refuse(q["n"]["SE"] == n_se, "SE count differs across frames", "arithmetic")
                c = count_of(q["s1_se_clusters"]["se_frac_in_clusters"], n_se, "cluster fraction")
                refuse(c == n_se - q["s1_se_clusters"]["hist_components"]["1"], "singleton count mismatch", "arithmetic")
                a_ = count_of(q["s2_am_se_attach"]["se_attached_any_frac"], n_se, "AM-contact fraction")
                lo, hi = q["resolution"]["lo"], q["resolution"]["hi"]
                rows.append([int(step), c, a_,
                             count_of(lo["se_frac_in_clusters"], n_se, "cluster lo"),
                             count_of(hi["se_frac_in_clusters"], n_se, "cluster hi"),
                             count_of(lo["se_attached_any_frac"], n_se, "contact lo"),
                             count_of(hi["se_attached_any_frac"], n_se, "contact hi")])
                qrows.append(dict(step=int(step), **q))
            summary = obs.contact.bin_summary(qrows, [int(s) for s in fp["bin_steps"]])
            for col, (_, key, _) in ((1, METRICS[0]), (2, METRICS[1])):
                exact = Fraction(sum(r[col] for r in rows), len(rows) * n_se)
                refuse(math.isclose(float(exact), summary["mean"][key], rel_tol=1e-14, abs_tol=1e-15),
                       "observer bin mean differs from the integer recount", "arithmetic")
            obs._verify_sources(sources, listings, optional)
            res["frame_counts"] = dict(columns=["step", "cluster_count", "contact_count", "cluster_lo", "cluster_hi",
                                                "contact_lo", "contact_hi"], denominator_se=n_se, rows=rows)
            res["totals"] = dict(cluster=sum(r[1] for r in rows), contact=sum(r[2] for r in rows), frames=len(rows))
            res["observer"] = dict(module_sha256=dict(obs._BOUND_DIGESTS), binding_case=data["binding"]["case_id"],
                                   binding_seed=data["binding"]["seed"], reference_case=ref["case_id"])
            res.update(status="OK", code=None)
    except Refuse as exc:
        res.update(status="TECH", code=exc.code, reasons=[scrub(exc, [stage_root or ""])])
    except Stop as exc:
        res.update(status="TECH", code=exc.code, reasons=[scrub(exc, [stage_root or ""])])
    except Exception as exc:
        obs_mod = sys.modules.get("mixer_precal_observe")
        kind = type(exc).__name__
        code = "observer" if kind in ("Tech",) else ("undefined" if kind == "Undefined" else "process")
        res.update(status="UNDEFINED" if code == "undefined" else "TECH", code=code,
                   reasons=[kind + ": " + scrub(exc, [stage_root or ""])])
    res["finished_unix"] = time.time()
    put_x(out, res)
    return 0


def eligibility(prof, arm, aj, rules):
    e = prof["arms"][arm]
    rec = e["record"]
    if aj is None:
        return False, "arm_missing"
    if not aj["status"] == "OK":
        return False, "arm_" + aj["status"].lower()
    s = rec.get("scheduler") or {}
    base = (s.get("state") == "COMPLETED" and s.get("exit_code") == "0:0" and type(rec.get("runner_rc")) is int
            and rec["runner_rc"] == 0 and rec.get("frame_count") == prof["n_frames"] and rec.get("exact_frame_names") is True
            and rec.get("post_runtime_error") is None and rec.get("job_id") == rec.get("job_end_id") == s.get("job_id")
            == e["job"])
    if not base:
        return False, "record_incomplete"
    w9 = rec.get("w9")
    if w9 == "LIVE_TERMINAL_MATCH":
        if not (rec.get("disposition") == "COMPLETE" and rec.get("return_ready") is True
                and rec.get("post_runtime_matches") is True):
            return False, "record_incomplete"
    elif w9 == "RECOVERY_ONLY":
        if not arm == "B2S3C":
            return False, "w9_recovery_only"
        if rules["b2s3c"] == "ga":
            return False, "w9_recovery_only_rule_ga"
        if not rec.get("post_runtime_matches") is True:
            return False, "post_runtime_not_matched"
    else:
        return False, "w9_other"
    if e["kind"] == "resumed":
        rs = rec.get("resume") or {}
        if not (rs.get("label") == "RESUMED_FROM_CHECKPOINT" and (rs.get("smoke") or {}).get("result") == "PASS"
                and (rs.get("original_return") or {}).get("disposition") == "TECH_MISSING_TIMEOUT"
                and rs.get("original_job_id") == e["original_job"]):
            return False, "resume_record"
        if not rules["resumed_log"] == "rlc1":
            return False, "resumed_log_none"
    if rules["count_rule"] == "registered3" and not aj["counts"]["equal_registered"]:
        return False, "count_rule"
    return True, "yes"


def _pp(fr):
    return float(100 * fr)


def pair_metrics(u, c):
    out = {}
    for col, (_, key, expected) in ((1, METRICS[0]), (2, METRICS[1])):
        nu, nc = u["frame_counts"]["denominator_se"], c["frame_counts"]["denominator_se"]
        ru, rc_ = u["frame_counts"]["rows"], c["frame_counts"]["rows"]
        mu = Fraction(sum(r[col] for r in ru), len(ru) * nu)
        mc = Fraction(sum(r[col] for r in rc_), len(rc_) * nc)
        d = mc - mu
        per = [Fraction(b[col], nc) - Fraction(a[col], nu) for a, b in zip(ru, rc_)]
        mean = sum(per) / len(per)
        var = sum((x - mean) ** 2 for x in per) / (len(per) - 1)
        lo_i, hi_i = (3, 4) if col == 1 else (5, 6)
        plo = sum(Fraction(b[lo_i], nc) - Fraction(a[hi_i], nu) for a, b in zip(ru, rc_)) / len(ru)
        phi = sum(Fraction(b[hi_i], nc) - Fraction(a[lo_i], nu) for a, b in zip(ru, rc_)) / len(ru)
        out[key] = dict(U_percent=_pp(mu), C_percent=_pp(mc), C_minus_U_percentage_points=_pp(d),
                        exact_fraction_delta=str(d), sign="zero" if d == 0 else ("positive" if d > 0 else "negative"),
                        registered_direction=("negative" if expected < 0 else "positive"),
                        predicted_direction_observed=expected * d > 0, frame_sd_pp=100 * math.sqrt(float(var)),
                        precision_interval_pp=[_pp(plo), _pp(phi)])
    return out


def category(key, lo, hi):
    if key == "se_frac_in_clusters":
        if hi <= -THRESH_PP:
            return "practical"
        if hi < 0:
            return "direction_only"
        if lo > 0:
            return "opposite"
        return "includes_zero"
    if lo >= THRESH_PP:
        return "practical"
    if lo > 0:
        return "direction_only"
    if hi < 0:
        return "opposite"
    return "includes_zero"


def aggregate(prof, arm_jsons, rules):
    arms = {}
    for a in ORDER:
        aj = arm_jsons.get(a)
        ok, why = eligibility(prof, a, aj, rules)
        arms[a] = dict(status=(aj or {}).get("status", "MISSING"), code=(aj or {}).get("code"), eligible=ok,
                       eligibility_code=why, kind=prof["arms"][a]["kind"], role=prof["arms"][a]["role"],
                       seed=prof["arms"][a]["seed"], ratio=prof["arms"][a]["ratio"],
                       counts=(aj or {}).get("counts"))
    pairs = {}
    deltas = []
    for fam in FAMILIES:
        u, c = fam + "U", fam + "C"
        seed = prof["arms"][u]["seed"]
        guard = (prof["arms"][c]["seed"] == seed and prof["arms"][u]["ratio"] == 0.1 and prof["arms"][c]["ratio"] == 1.0
                 and prof["arms"][u]["role"] == "U" and prof["arms"][c]["role"] == "C")
        if not (arms[u]["eligible"] and arms[c]["eligible"] and guard):
            pairs[fam] = dict(status="MISSING", seed=seed, U=arms[u]["eligibility_code"], C=arms[c]["eligibility_code"],
                              pairing_guard=guard)
            continue
        uj, cj = arm_jsons[u], arm_jsons[c]
        same = ([r[0] for r in uj["frame_counts"]["rows"]] == [r[0] for r in cj["frame_counts"]["rows"]]
                and uj["observer"]["module_sha256"] == cj["observer"]["module_sha256"])
        if not same:
            pairs[fam] = dict(status="MISSING", seed=seed, U="pair_provenance", C="pair_provenance", pairing_guard=guard)
            continue
        m = pair_metrics(uj, cj)
        pairs[fam] = dict(status="OK", seed=seed, metrics=m, same_id_type_radius=uj["id_type_radius_sha256"] ==
                          cj["id_type_radius_sha256"], kinds=dict(U=uj["kind"], C=cj["kind"]))
        deltas.append((fam, m))
    valid = len(deltas)
    if valid < 3:
        agg = dict(status="NEED_THREE_VALID_SEEDS", valid_pairs=valid,
                   note="registration: the paired t interval is computed only with three valid independent seeds")
    else:
        mets = {}
        for _, key, _ in METRICS:
            vals = [Fraction(m[key]["exact_fraction_delta"]) * 100 for _, m in deltas]
            mean = sum(vals) / 3
            var = sum((v - mean) ** 2 for v in vals) / 2
            sd = math.sqrt(float(var))
            half = T_REGISTERED * sd / math.sqrt(3)
            half_x = T_EXACT * sd / math.sqrt(3)
            lo, hi = float(mean) - half, float(mean) + half
            mets[key] = dict(seed_values_pp=[float(v) for v in vals], seed_mean_pp=float(mean), seed_sd_pp=sd,
                             t_registered=T_REGISTERED, ci95_pp=[lo, hi],
                             ci95_exact_t_pp=[float(mean) - half_x, float(mean) + half_x],
                             category=category(key, lo, hi),
                             boundary_within_1e9=min(abs(hi + THRESH_PP), abs(lo - THRESH_PP)) < 1e-9)
        clu, att = mets["se_frac_in_clusters"], mets["se_attached_any_frac"]
        agg = dict(status="THREE_SEED_PAIRS", valid_pairs=3, df=2, comparison="0.10_to_1.00", metrics=mets,
                   cluster_upper_le_minus2=clu["ci95_pp"][1] <= -THRESH_PP,
                   contact_lower_ge_plus2=att["ci95_pp"][0] >= THRESH_PP,
                   both_practical_directions=clu["ci95_pp"][1] <= -THRESH_PP and att["ci95_pp"][0] >= THRESH_PP,
                   rule="ladder.md section 3: cluster interval upper <= -0.020 and AM-contact interval lower >= +0.020 "
                        "simultaneously; a straddling interval is recorded as not resolved; opposite sign shown as is")
    return dict(schema="mixer_b2_readout/1", label="DEVELOPMENT_DATA_ONLY", rules=rules, arms=arms, pairs=pairs,
                pairs_valid=valid, aggregate=agg, not_in_this_readout=NOT_IN_THIS_READOUT, limitations=LIMITATIONS,
                registration=dict(prereg="docs/reviews/mixer_b2_multiseed_20261202/preregistration.md",
                                  readable_copy="docs/reviews/mixer_b2_multiseed_20261202/preregistration_redecoded_20261208.md",
                                  rule_text="docs/reviews/mixer_b2_prereg_20261124/ladder.md section 3",
                                  amendment="docs/reviews/mixer_b2_multiseed_20261202/amendment_resume_draft_20261208.md"))


def write_tgz(run):
    out = run / "out"
    files = sorted(p for p in out.rglob("*") if p.is_file())
    with open(str(run / "out.tgz"), "xb") as f:
        with gzip.GzipFile(fileobj=f, mode="wb", mtime=0, filename="") as gz:
            with tarfile.open(fileobj=gz, mode="w", format=tarfile.USTAR_FORMAT) as t:
                for p in files:
                    data = p.read_bytes()
                    ti = tarfile.TarInfo("out/" + str(p.relative_to(out)))
                    ti.size = len(data)
                    ti.mode = 0o600
                    ti.mtime = 0
                    t.addfile(ti, io.BytesIO(data))


def cmd_job(args):
    run = Path(args.run_dir)
    plan = read_json(run / "plan.json")
    jid = os.environ.get("SLURM_JOB_ID") or ""
    need(jid.isdigit(), "not inside a Slurm job", "env")
    cpus = int(os.environ.get("SLURM_CPUS_PER_TASK") or "1")
    t_start = time.time()
    say("[mb2read job %s] %s · %d arms · %d processes" % (jid, TOOL, len(ORDER), max(1, min(cpus, len(ORDER)))))
    (run / "out" / "arms").mkdir(parents=True)
    (run / "logs").mkdir(exist_ok=True)
    obs = load_observer(OBS_DIR, PROFILE["observer"])
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    todo = list(ORDER)
    live = {}
    while todo or live:
        while todo and len(live) < max(1, min(cpus, len(ORDER))):
            a = todo.pop(0)
            lo = open(str(run / "logs" / (a + ".out")), "w")
            le = open(str(run / "logs" / (a + ".err")), "w")
            p = subprocess.Popen([sys.executable, "-I", "-B", str(TOOL_PATH), "arm", "--run-dir", str(run), "--arm", a],
                                 stdout=lo, stderr=le, stdin=subprocess.DEVNULL, env=env)
            live[a] = (p, time.time(), lo, le)
        time.sleep(0.2)
        for a in list(live):
            p, t0, lo, le = live[a]
            rc = p.poll()
            if rc is None and time.time() - t0 > ARM_TIMEOUT_S:
                p.kill()
                rc = p.wait()
                rc = "timeout"
            if rc is not None:
                lo.close()
                le.close()
                del live[a]
                outp = run / "out" / "arms" / (a + ".json")
                if not outp.is_file():
                    e = PROFILE["arms"][a]
                    put_x(outp, dict(schema="mixer_b2_readout_arm/1", label="DEVELOPMENT_DATA_ONLY", arm=a,
                                     case="MIXER_B2_" + a, role=e["role"], seed=e["seed"], ratio=e["ratio"],
                                     kind=e["kind"], status="TECH", code="process",
                                     reasons=["arm process ended without its record (rc %s)" % rc]))
                aj = read_json(outp)
                say("READOUT_ARM_DONE %s status=%s code=%s" % (a, aj["status"], aj.get("code") or "-"))
    arm_jsons = {a: read_json(run / "out" / "arms" / (a + ".json")) for a in ORDER}
    readout = aggregate(PROFILE, arm_jsons, plan["rules"])
    put_x(run / "out" / "readout.json", readout)
    reg = PROFILE["registered_observer"]
    receipt = dict(schema="mixer_b2_readout_receipt/1", label="DEVELOPMENT_DATA_ONLY", tool=TOOL,
                   tool_sha256=sha_file(TOOL_PATH), profile_label=PROFILE["_label"], rules=plan["rules"],
                   attempt=plan["attempt"], slurm_job_id=jid, cpus=cpus, started_unix=t_start, finished_unix=time.time(),
                   runtime=env_versions(), observer_sha256=dict(obs._BOUND_DIGESTS),
                   registered_observer=dict(name=reg + ".py", sha256=PROFILE["observer"][reg]),
                   arms={a: dict(status=arm_jsons[a]["status"], code=arm_jsons[a].get("code"),
                                 archives=arm_jsons[a].get("archives"), frames=arm_jsons[a].get("frames", {}).get("names"),
                                 manifest_sha256=arm_jsons[a].get("frames", {}).get("manifest_sha256"),
                                 pointer_sha256=plan["arms"][a]["pointer_sha256"],
                                 wave_source_tar=plan["arms"][a].get("source"),
                                 original_timeout_bundle=plan["arms"][a].get("original_bundle"),
                                 log_rule=(arm_jsons[a].get("completion_log") or {}).get("rule"))
                         for a in ORDER},
                   prints="completion lines, status codes and sha256 only; values are in readout.json and arms/*.json",
                   limitations=LIMITATIONS, not_in_this_readout=NOT_IN_THIS_READOUT)
    put_x(run / "out" / "receipt.json", receipt)
    out = run / "out"
    names = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    (out / "SHA256SUMS").write_text("".join("%s  %s\n" % (sha_file(out / n), n) for n in names), encoding="ascii")
    write_tgz(run)
    for ln in screen_lines(run):
        say(ln)
    say("READOUT_DONE")
    return 0


# ───────────────────────── main ─────────────────────────
def main(argv=None):
    ap = argparse.ArgumentParser(description="mixer B2 n = 3 readout (ibb, qos cpu-60) — see the README of the block")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("check")
    c.add_argument("--search-root")
    s = sub.add_parser("start")
    s.add_argument("--b2s3c")
    s.add_argument("--resumed-log")
    s.add_argument("--count-rule")
    s.add_argument("--again", action="store_true")
    s.add_argument("--search-root")
    sub.add_parser("status")
    sub.add_parser("show")
    sub.add_parser("selfcheck")
    j = sub.add_parser("job")
    j.add_argument("--run-dir", required=True)
    a = sub.add_parser("arm")
    a.add_argument("--run-dir", required=True)
    a.add_argument("--arm", required=True, choices=ORDER)
    args = ap.parse_args(argv)
    fn = dict(check=cmd_check, start=cmd_start, status=cmd_status, show=cmd_show, selfcheck=cmd_selfcheck,
              job=cmd_job, arm=cmd_arm).get(args.cmd)
    if fn is None:
        ap.print_help()
        return 2
    try:
        return fn(args)
    except Stop as exc:
        stop_lines([(exc.code, str(exc))])
        return 2


if __name__ == "__main__":
    sys.exit(main())
