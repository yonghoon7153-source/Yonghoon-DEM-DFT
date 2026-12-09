# mixer_b2_mixing.py — 믹서 B2 다중 시드 · 따로 등록된 보고 "혼합지수 M (세 격자)" (ibb · partition cpu · qos cpu-60 · 개발 자료)
#   bash ~/mixer_b2_mixing_20261209/mb2mix.sh check        읽기만 — 여섯 팔 · E0 기준 · 관측기 아홉 파일 · 판독 도구 · 환경 · 큐 · 공간
#   bash ~/mixer_b2_mixing_20261209/mb2mix.sh start --decided    1저자 12-09 "다 권고대로" = exempt · paired · na · rlc1 · observer (GO 뒤에만)
#        (같은 규칙의 긴 꼴: start --e0-seed exempt --seed-summary paired --b2s3c na --resumed-log rlc1 --count-rule observer)
#   bash ~/mixer_b2_mixing_20261209/mb2mix.sh status       잡 상태 · 끝난 팔 수 (값 없음)
#   bash ~/mixer_b2_mixing_20261209/mb2mix.sh show         끝난 뒤 — 완료 줄 · 출력 sha256 · out.tgz (값 없음)
#   bash ~/mixer_b2_mixing_20261209/mb2mix.sh selfcheck    데이터 없이 — 판독 도구 · 관측기 · PRECAL_R1_B2 / PRECAL_E0 결속 · 시드 규칙
"""Separately registered auxiliary report of the mixer B2 multi-seed study: mixing index M on three grids
(DEVELOPMENT_DATA_ONLY).

What the registration fixes (docs/reviews/mixer_b2_prereg_20261124/ladder.md section 2, row "mixing index M"):
report the existing E0 reference and the values on 16x16x4, 12x12x3 and 8x8x2 together; t0 is compared together with
the E0 reference and left out of the evaluation-rotation average.  The registered observer (scripts/mixer_precal_observe.py,
named by the multi-seed registration) computes it in _metrics: per grid M = (S0 - S)/(S0 - SR) per frame of the second
rotation (frames 134-233), S0 = the run's own t0 cell variance (frame 34), SR = the t0 cell variance of the qualified
uniform zero-cohesion E0 run (PRECAL_E0), n_min 20, axis x, no clipping, equal frame weights, frame SD only.

This tool reuses the 12-08 readout block (mixer_b2_readout.py, unchanged bytes, sha256 checked) for finding the six arms,
the committed receipts, the archive streaming and the per-arm qualification, and calls the registered observer functions
unchanged (_load, qualify_reference, _metrics).  Two things are new:
  1. the E0 reference: the existing E0 (job 366423, seed 32452843) is found under $HOME as a folder holding its four
     files (in.mixer, deck_meta.json, log.liggghts, the t0 frame) with the committed sha256, or as its full archive
     e0_full_result.tar.gz with the committed sha256; its three reference variances must reproduce the committed E0
     receipt.  The registered observer refuses an E0 of another seed (qualify_reference); --e0-seed decides: refuse =
     the registered rule unchanged (the six arms stop), exempt = only the seed field is aligned and every other field
     is still checked by the registered function.
  2. the M read is bound to the 12-09 readout (job 400600): the same frame manifest, the same 101 frames, the same
     control files, ids/types/radii, phase counts and the same contact means.
The five rules (--e0-seed, --seed-summary, --b2s3c, --resumed-log, --count-rule) have no default.  The first author
decided them on 2026-12-09, before any M value was computed or opened ("all as recommended": exempt, paired, na, rlc1,
observer — the last three are the rules of the 12-09 readout).  `start --decided` takes exactly that decision; an
explicit rule flag next to --decided must say the same (else rules_conflict); without --decided the five flags stay
required.  plan.json, start.json, receipt.json and mixing.json record where the rules came from (rules_source) and
whether they equal the decision (decided_match).
Screens only show completion lines, status codes and sha256 — never a value.  Outputs carry no server path.
No automatic retry, no job cancel.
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
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import types
import zlib

TOOL = "mixer_b2_mixing/2 (2026-12-09 · decided rules)"
HERE = Path(__file__).resolve().parent
TOOL_PATH = Path(__file__).resolve()
OBS_DIR = HERE / "observer"
RUNS_DIR = HERE / "runs"
RB_PATH = HERE / "mixer_b2_readout.py"
RB_SHA256 = "d7f1b04d29b56b043fd985a069c3231f8f440bc51273b52d4d50ea288b12d4f6"
JOB_NAME = "mxb2mix"
CPUS = 6
WALL = "0-03:00:00"
ARM_TIMEOUT_S = 2 * 3600 + 30 * 60
SBATCH_TIMEOUT_S = 3600
QOS = "cpu-60"
PARTITION = "cpu"
CAP = 60
E0_MAXDEPTH = 9
E0_PRUNE = {"arms", "post", "restart", "logs", "lib", "assets", "control", "evidence", "observer", "runs", "stage",
            "conda-meta", "node_modules", "site-packages", "__pycache__", "miniconda3", "anaconda3", "miniforge3",
            "mambaforge", "pkgs", "envs"}
E0_PRUNE_PREFIX = (".", "post", "restart", "collection_", "smoke_", "mixer_b2_readout_", "mixer_b2_mixing_")
ORDER = ("B2S2U", "B2S2C", "B2S3U", "B2S3C", "B2S4U", "B2S4C")
FAMILIES = ("B2S2", "B2S3", "B2S4")
GRIDS = ((16, 4), (12, 3), (8, 2))
GRID_KEYS = tuple("%dx%dx%d" % (c, c, a) for c, a in GRIDS)
N_MIN = 20
RULES = (("e0_seed", ("refuse", "exempt")), ("seed_summary", ("values", "paired", "paired-t")),
         ("b2s3c", ("ga", "na")), ("resumed_log", ("none", "rlc1")), ("count_rule", ("observer", "registered3")))
READOUT_RULES = ("b2s3c", "resumed_log", "count_rule")
#  1저자 12-09 "다 권고대로" (mixing_block README §2): Q1 e0-seed exempt (+ 한정어) · Q2 seed-summary paired · Q3 b2s3c na ·
#  resumed-log rlc1 · count-rule observer (= the 12-09 readout rules).  `start --decided` = exactly these; never a default.
DECIDED = (("e0_seed", "exempt"), ("seed_summary", "paired"), ("b2s3c", "na"), ("resumed_log", "rlc1"),
           ("count_rule", "observer"))
DECIDED_SOURCE = "decided-2026-12-09"
DECIDED_NOTE = ("first author 2026-12-09 'all as recommended' (mixing_block README section 2), decided before any M value "
                "was computed or opened: Q1 e0-seed exempt with the qualifier (not a same-seed E0; the basis of the "
                "seed-field exemption goes with every M result sentence), Q2 seed-summary paired (per-seed C-U, mean and "
                "sd only; no interval, no category, no threshold for this auxiliary quantity), Q3 b2s3c na, resumed-log "
                "rlc1, count-rule observer (the rules of the 12-09 readout, job 400600)")
SR_REL_TOL = 1e-12
LIMITATIONS = [
    "development data only; n = 3 seeds; frames are not added to the sample size",
    "registered auxiliary quantity (ladder.md section 2): no threshold, no predicted direction and no category for M",
    "M = (S0 - S)/(S0 - SR) per frame from the registered observer (mixing_summary): no clipping, not the theoretical "
    "Lacey denominator; S0 = the run's own t0 (frame 34); SR = the t0 of the existing E0 reference (PRECAL_E0, job 366423, "
    "seed 32452843, t0 step 1121000)",
    "the E0 reference is not a same-seed E0: the existing E0 (job 366423) has seed 32452843 and the arms have other seeds; "
    "the registered observer requires the same seed (qualify_reference); the rule given at start is recorded (--e0-seed, "
    "or --decided = exempt); with exempt only the seed field was aligned, every other reference field was still checked "
    "by the registered function; basis of exempting the seed field: the registration names the existing E0 reference "
    "(ladder.md section 2) and that is the only existing E0; no same-seed E0 was run (first author's decision 2026-12-09)",
    "the E0 observed phase counts (AM_P 136, AM_S 693, SE 99171) differ from the arms; SR is that E0 bed's value",
    "a shared E0 for U and C does not make the E0 effect cancel (M depends on S0 and SR together)",
    "M above 1 can occur (finite sample; SR comes from one reference bed); it is not an error",
    "M absolute values are not compared across the three grids",
    "frame SD is within-run variation, not seed uncertainty",
    "qc (volume kept in the used cells) is reported per grid; a failing qc means a selected-cell M (whole-bed conclusion "
    "limited); qc is not a representativeness guarantee",
    "resumed arms (B2S3U, B2S4U, B2S4C): the trajectory after the checkpoint comes from the resume job (amendment section 3); "
    "RLC-1 replaces the fresh-run log contract when --resumed-log rlc1",
    "B2S3C read under the amendment section 5 choice given on the command line",
    "gamma_AM/gamma_SE changes SE-AM, AM-AM and AM-wall adhesion together; not a coating effect",
]
NOT_IN_THIS_REPORT = [
    "the two registered contact fractions and their n = 3 verdict (12-09 readout, job 400600)",
    "auxiliary n = 4 analysis with the development seed 32452843 (registration section 3.3)",
    "flight-state classification (fr.md section 1, registration section 3.4) — separate reader",
]
M_EMBEDDED = json.loads(r"""
{
 "e0": {
  "archive_bytes": 11152406005,
  "archive_name": "e0_full_result.tar.gz",
  "archive_prefix": "run/",
  "archive_sha256": "c9f4fb005a4a937cdefa17493cb9fca3729fb5410a4a7baaa22fe111cbe77a91",
  "binding": null,
  "case": "PRECAL_E0",
  "dump_every": 1000,
  "files": {
   "deck_meta.json": "498b941c898ea963ae50d931dc1fb71e164f6b5082436f661d1a474ea8ae80d3",
   "in.mixer": "8b588b24117ab77bf72d93662237268b401f714df8515d62ef7b964d01c6e718",
   "log.liggghts": "26ec53c72a7c647de6769845962481161554cc7b98e9c853b3c5f205e34d956c",
   "post/mix_1121000.liggghts": "e30390648d2f2d6add0d972e0efe6d880d1341cd807ba99af0b506149c4d3cea"
  },
  "job": "366423",
  "observed_counts": {
   "AM_P": 136,
   "AM_S": 693,
   "SE": 99171
  },
  "receipt": "docs/data/mixer_e0_pilot_20261116_return/receipt.json",
  "seed": 32452843,
  "sizes": {
   "deck_meta.json": 5240,
   "in.mixer": 11347,
   "log.liggghts": 30935,
   "post/mix_1121000.liggghts": 24044984
  },
  "sr_receipt": {
   "12x12x3": 0.052227964048852,
   "16x16x4": 0.062363317956040935,
   "8x8x2": 0.013837215777854094
  },
  "t0_step": 1121000
 },
 "m_label": "embedded-m-20261209",
 "readout_1209": {
  "B2S2C": {
   "controls": {
    "Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "deck_meta.json": "e0309e3f540b466914f6e18e3c96bdd5d0fbdb190a40758da3361324ee0ba9ec",
    "in.mixer": "facb6cc3c16aeed94bf5b74d46597f404b97a583009419e0e4216f626315c5f2",
    "job_end.json": "0824727ddf02147a113ce61d60335e6d1df9e4c7d794f5865a2723eada91f0b3",
    "job_start.json": "5fbb0288811b9f5d6fbe794a40c46178f025772e29fb30de057e3e84cfab3bc3",
    "log.liggghts": "ab4d1bdf8fb5451de7809bd9447ff2663bb63a4cb00899946d4c720eea7714db"
   },
   "id_type_radius_sha256": "69e5cc5d1b8d5d8d88a5d20fe15754973ddff268eed77d97edef0c9e6800659b",
   "manifest_sha256": "51ac00a76ed0b82376222d4fa8ab7c88387d2c75f4f517bc0d16aed9278866cd",
   "observed": {
    "AM_P": 134,
    "AM_S": 708,
    "SE": 99158
   },
   "totals": {
    "cluster": 7159117,
    "contact": 1449417,
    "denominator_se": 99158,
    "frames": 100
   },
   "used_sha256_digest": "5262b63624315a43052c1a2cc2d439b4bc566cd259bad43ad06e313d49bf31a0"
  },
  "B2S2U": {
   "controls": {
    "Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "deck_meta.json": "db0adb43f62757db3f9cb96c6f74344d2a0a507854307d334de4957d3d4a6e05",
    "in.mixer": "58252e32878ecf97d4b5a8aacaf5e82792cee9e72acdc9207e1d5537094af108",
    "job_end.json": "3927257b4d5917320ed85f0c7eaafd4d23f71eb888505bf6c35c4c2e5fd6010f",
    "job_start.json": "f26760ae8f720d8d7e10c3179ec196277b54a944d51fc2a602ecadc64a65b331",
    "log.liggghts": "2f2187b4c15da5dfe50f5145bb316e019192b6c57ab20ade5905a3cdb6385847"
   },
   "id_type_radius_sha256": "69e5cc5d1b8d5d8d88a5d20fe15754973ddff268eed77d97edef0c9e6800659b",
   "manifest_sha256": "e99a0cf5d4488d1f15f86d744332fc425af2e86d206fb6f73fec475452fbb87a",
   "observed": {
    "AM_P": 134,
    "AM_S": 708,
    "SE": 99158
   },
   "totals": {
    "cluster": 7336743,
    "contact": 1048141,
    "denominator_se": 99158,
    "frames": 100
   },
   "used_sha256_digest": "f18e5a4e3d6f0f74976cc2ac9f9c9a651048b661e60c2b57d181195b67700e36"
  },
  "B2S3C": {
   "controls": {
    "Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "deck_meta.json": "22d55eb8745ed15550b0509e98adb32c739d02d56ebbded7abf0af860f08a778",
    "in.mixer": "fd662c8614c7123e0ed420acd8e3d289b08073d10f0defe2960e5b15b6e09971",
    "job_end.json": "bcdc1130e48ff6186ae19ad029e15458b8c237cc702b0b6f5b861dd48a9dbc07",
    "job_start.json": "ec9e049384702db5802fc6a548d6ab34bdaee6c455fd2d4464771c755b353908",
    "log.liggghts": "b97bfd4b63a536475e2495686e142f91b230d3a4084b222c47747c62e41fcb79"
   },
   "id_type_radius_sha256": "6ea51ee2783b941e4e2ce9da4e1931de52162c630881dbe503232f3b5941f0de",
   "manifest_sha256": "88d7b0763b30cd48a8a6d10e6b82953b7f22d18af56c2d2228b6d4c0821c6fdc",
   "observed": {
    "AM_P": 132,
    "AM_S": 710,
    "SE": 99158
   },
   "totals": {
    "cluster": 7189274,
    "contact": 1469306,
    "denominator_se": 99158,
    "frames": 100
   },
   "used_sha256_digest": "0b49aabcb4859f1aa9e57350bbb364a53abf79ba8b1bcefad72e4d107fd02c5a"
  },
  "B2S3U": {
   "controls": {
    "Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "deck_meta.json": "ea42b62e1f6c64c1df5148e70db61f3656ac3832c2f272f81dbafec3d64227dd",
    "in.mixer": "9e559b1067bcf5a926237416fed22967dfc7c8b641cb69559bdd6a57c77c6d30",
    "in.resume": "512616bf8344373846d7967edd1fce57c64256229561e4d7d96de6c6c38d664b",
    "job_end.resume.json": "eefe532c92ab49d993a984945fb4d5bb3dc455246174ac19231e991ba5b86a90",
    "job_start.json": "1220704cc1ff35337c7a73517ddbe2af71b014a416f1af1f49e88cd3896b5b48",
    "job_start.resume.json": "45dc5156f0c4464200b84e817c26ac9306d3da6ff007705bb20b783353701f29",
    "log.liggghts": "657ce1dedbe4265dfba92bef71636cea5b6d4fb53f465ca71019368504173441",
    "log.resume.liggghts": "bfdb786400193d6204f70955f4c3d8127875959547fca0f357d9265c8baac78c",
    "resume_receipt.json": "f3c051877980ff911b7f97a9e7b7480ead3b3da96c2b1b90869f3cb35e0d257e"
   },
   "id_type_radius_sha256": "6ea51ee2783b941e4e2ce9da4e1931de52162c630881dbe503232f3b5941f0de",
   "manifest_sha256": "74b6887db42575610e3a72260963ba4942c3a80e8cc75e49953a884f827aafe4",
   "observed": {
    "AM_P": 132,
    "AM_S": 710,
    "SE": 99158
   },
   "totals": {
    "cluster": 7356369,
    "contact": 1059669,
    "denominator_se": 99158,
    "frames": 100
   },
   "used_sha256_digest": "8481df54c2116d56c6157a7145d86b52310b03699eb2089ba2dae054e9d2cb82"
  },
  "B2S4C": {
   "controls": {
    "Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "deck_meta.json": "7bdd5ceafc91f268d0e814de6683124bc62d889f0ba775a4187fdb9bc08e9a02",
    "in.mixer": "13c4764614f10a8c405e3ff2ce57b39b381937ea02d2707f55890e083f856a3a",
    "in.resume": "cee4a72f8491bb82cb5354e3d21619c64d5e3bfe1474437e3788bd74d7890161",
    "job_end.resume.json": "83f6b2ed42663192e65c001c65abd81b1857d29f54063325f368085402310abe",
    "job_start.json": "80c6e7668b5e024c4bc8ba4c7f6bccabf746091fc10ad1e3e852bfb743fb59af",
    "job_start.resume.json": "7f52761ef0b2a70c47bb46142126a51f8c9b2c2561f0a9e1e97ddf528635bce1",
    "log.liggghts": "a443cb390b23d7d3f7ebe499bdb1cff1baae6d3b7d7dc258416227fafed9ff02",
    "log.resume.liggghts": "d9eaa5246af465ff2397022d2cb3215123b80053bc0dbef0bd0611d363c4ca99",
    "resume_receipt.json": "cb88bfb476905d8fc59ee5c53f9f7c8f9212b60cf9a4bff5066df27580b070c1"
   },
   "id_type_radius_sha256": "bd2c7ea72f5f96ae94585a0a8a886025dd96af12fb2922c24a0e7555f86c490f",
   "manifest_sha256": "502a378cfc9862d5d5dafc81f18cd0c8211fa7db5a331bb0f48f7d050db15828",
   "observed": {
    "AM_P": 131,
    "AM_S": 711,
    "SE": 99158
   },
   "totals": {
    "cluster": 7165573,
    "contact": 1468258,
    "denominator_se": 99158,
    "frames": 100
   },
   "used_sha256_digest": "f0924aa68606bf27a7e4137804ecc46fb5778acb2c286824e8d13af9cc6bfd4a"
  },
  "B2S4U": {
   "controls": {
    "Back.stl": "2e7b962d14ced968d8178456feaf2f6a4856edd4b151070c23a8ac1588a461e5",
    "Drum.stl": "fe821a8ab6db0d94151e9d84bf19cc1fad77abb417cd640bf4577c2f87279730",
    "Front.stl": "443f9c3c859b2562dc041cde2af712fdfc4ab0225032ebb9420267c781843c81",
    "deck_meta.json": "5473c03bfbfe6ec286d2244105ee23a76f3231e6edd85edad7a8b76a62f68b53",
    "in.mixer": "286d58e7618e9fb1d23313eda63c7d105ec8224a8ce734f03d82f1b4d2d63014",
    "in.resume": "64059e4faaf15ad33c05f0ea52a44c60cac792a01e6d64417e7cf32be231e874",
    "job_end.resume.json": "0d3699f02df7cccd45c43733ddcab36bf913e8fe110205bad87b42dc1fc08901",
    "job_start.json": "33b21ea50c8b59aa11d22ce4ae9de3a4c8175d14d3416ec2b523edfdb7798b68",
    "job_start.resume.json": "6c77a26c10ea3eba307f986dc0e4574cbccf5c18037c37fa82938fe1ce36258a",
    "log.liggghts": "07d90d8efbc9855fc77a967aeb3b6f71ba04dd159ae6c45138e2486d382f1ab9",
    "log.resume.liggghts": "dd98c96c0a3375afb6a461027435261a1a0de73f8c627777fb2311f0ffc842c9",
    "resume_receipt.json": "58c1041568b6758f68b80fab76fd5fb6f40b7fd7125fb3eb93c20e87a47b7416"
   },
   "id_type_radius_sha256": "bd2c7ea72f5f96ae94585a0a8a886025dd96af12fb2922c24a0e7555f86c490f",
   "manifest_sha256": "c837f0e0f23d6df5333298327000c0fd3b3349ab4617da4921cf5c8bfdf9a21e",
   "observed": {
    "AM_P": 131,
    "AM_S": 711,
    "SE": 99158
   },
   "totals": {
    "cluster": 7342241,
    "contact": 1048313,
    "denominator_se": 99158,
    "frames": 100
   },
   "used_sha256_digest": "1ef561cc3542c13349aceddf1b1f578f23eaa8cb9900bb62b8bf035da6628c0f"
  }
 },
 "readout_receipt": {
  "out_tgz_sha256": "3ad2134667f52bc19fe9254ec8ccc1c7b63f123fffa2ea3b577c02ee6ccdf9c8",
  "record": "docs/data/mixer_b2_readout_400600_20261209/README.md",
  "rules": {
   "b2s3c": "na",
   "count_rule": "observer",
   "resumed_log": "rlc1"
  },
  "slurm_job_id": "400600",
  "tool_sha256": "d7f1b04d29b56b043fd985a069c3231f8f440bc51273b52d4d50ea288b12d4f6"
 }
}
""")

RB = None
PROF = None


class MixStop(Exception):
    def __init__(self, msg, code="stop"):
        Exception.__init__(self, msg)
        self.code = code


class MixRefuse(ValueError):
    """A refusal of one arm or of the E0 reference with a code (never carries a value)."""

    def __init__(self, msg, code):
        ValueError.__init__(self, msg)
        self.code = code


def need(ok, msg, code="stop"):
    if not ok:
        raise MixStop(msg, code)


def refuse(ok, msg, code):
    if not ok:
        raise MixRefuse(msg, code)


def say(msg=""):
    print(msg, flush=True)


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


def regular_size(p):
    try:
        st = os.lstat(str(p))
    except OSError:
        return None
    return st.st_size if stat.S_ISREG(st.st_mode) else None


def clean(v):
    """JSON-safe copy: numpy scalars and arrays become Python values, nonfinite floats become null."""
    if isinstance(v, dict):
        return {str(k): clean(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [clean(x) for x in v]
    if type(v).__module__ == "numpy":
        if hasattr(v, "tolist"):
            return clean(v.tolist())
        if hasattr(v, "item"):
            return clean(v.item())
    if isinstance(v, float) and not math.isfinite(v):
        return None
    return v


# ───────────────────────── the reused 12-08 readout tool and the profile ─────────────────────────
def load_rb():
    """The committed readout tool next to this tool — its machinery (locate, receipts, archive staging, qualification)."""
    os.environ.pop("MB2READ_PROFILE", None)
    need(RB_PATH.is_file() and not RB_PATH.is_symlink(), "readout tool missing next to this tool: mixer_b2_readout.py",
         "readout_tool")
    need(sha_file(RB_PATH) == RB_SHA256, "mixer_b2_readout.py differs from the committed 12-08 readout tool (sha256)",
         "readout_tool")
    spec = importlib.util.spec_from_file_location("mixer_b2_readout_for_m", str(RB_PATH))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    need(tuple(mod.ORDER) == ORDER and tuple(mod.FAMILIES) == FAMILIES, "readout tool arm order differs", "readout_tool")
    return mod


def load_profile(R):
    p = os.environ.get("MB2MIX_PROFILE") or ""
    if p:
        raw = Path(p).read_bytes()
        prof = json.loads(raw.decode("utf-8"))
        prof["_label"] = "TEST:" + sha_b(raw)[:12]
        return prof
    prof = copy.deepcopy(R.EMBEDDED)
    prof.update(copy.deepcopy(M_EMBEDDED))
    prof["_label"] = "embedded"
    return prof


def user_token():
    u = os.environ.get("USER") or ""
    return u if len(u) >= 2 else ""


def scrub(R, text, extra=()):
    """Free text for the outputs (reasons): home path and stage folder as the readout tool does, and the user name —
    every occurrence when it has 3 or more characters, only as a path part when shorter."""
    s = R.scrub(text, extra)
    u = user_token()
    if len(u) >= 3:
        s = s.replace(u, "<user>")
    elif u:
        s = re.sub(r"(?<=/)%s(?=/|$|[ :'\"])" % re.escape(u), "<user>", s)
    return s


def put_m(R, p, obj):
    """Write one output file once (exclusive); refuse it if it would carry the home path.  Free text in the outputs
    (reasons) has already passed scrub(), which also replaces the user name (see scrub)."""
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    text = R.dumps(obj)
    for h in R.HOMES:
        if h and h in text:
            raise MixStop("output would carry the home path — refused: " + p.name, "hygiene")
    with p.open("x", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())


# ───────────────────────── the E0 reference ─────────────────────────
def e0_order(e0):
    t0 = "post/mix_%d.liggghts" % e0["t0_step"]
    names = ["in.mixer", "deck_meta.json", "log.liggghts", t0]
    need(sorted(names) == sorted(e0["files"]) and sorted(names) == sorted(e0["sizes"]), "E0 profile file list", "profile")
    return names


def e0_walk(prof, top):
    e0 = prof["e0"]
    top = Path(top).resolve()
    base = len(top.parts)
    folders, archives = [], []
    for dirpath, dirnames, filenames in os.walk(str(top)):
        d = Path(dirpath)
        depth = len(d.parts) - base
        if "in.mixer" in filenames and regular_size(d / "in.mixer") == e0["sizes"]["in.mixer"]:
            folders.append(d)
        if e0["archive_name"] in filenames and regular_size(d / e0["archive_name"]) == e0["archive_bytes"]:
            archives.append(d / e0["archive_name"])
        keep = []
        if depth < E0_MAXDEPTH:
            for n in dirnames:
                if n in E0_PRUNE or n.startswith(E0_PRUNE_PREFIX) or (d / n).is_symlink():
                    continue
                keep.append(n)
        dirnames[:] = sorted(keep)
    return sorted(folders), sorted(archives)


def verify_e0_folder(prof, d):
    """None when the folder holds the four committed E0 files (regular files, recorded size and sha256)."""
    e0 = prof["e0"]
    for rel in e0_order(e0):
        p = Path(d) / rel
        size = regular_size(p)
        if size is None:
            return rel + " missing"
        if not size == e0["sizes"][rel]:
            return rel + " size"
        if not sha_file(p) == e0["files"][rel]:
            return rel + " sha256"
    return None


def locate_e0(prof, top):
    folders, archives = e0_walk(prof, top)
    good = [d for d in folders if verify_e0_folder(prof, d) is None]
    if good:
        return dict(source="folder", folder=good[0], count=len(good), archives=archives)
    if archives:
        return dict(source="archive", folder=None, count=0, archives=archives)
    return dict(source="missing", folder=None, count=0, archives=[])


def copy_hashed(src, dst, want, size, rel):
    refuse(regular_size(src) == size, "E0 file missing or of another size: " + rel, "e0_file")
    dst.parent.mkdir(parents=True, exist_ok=True)
    h = hashlib.sha256()
    n = 0
    with open(str(src), "rb") as f, open(str(dst), "xb") as g:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
            g.write(b)
            n += len(b)
    refuse(n == size and h.hexdigest() == want, "E0 file differs from the committed E0 inventory: " + rel, "e0_file")


def stage_e0_archive(R, path, dst, e0):
    """Stream the full E0 archive once (hashing it) and stage only its four needed members."""
    want = {e0["archive_prefix"] + rel: rel for rel in e0_order(e0)}
    got, seen = {}, set()
    st0 = R.stamp_of(path)
    with open(str(path), "rb") as raw:
        hr = R.HashReader(raw)
        try:
            with gzip.GzipFile(fileobj=io.BufferedReader(hr, 1 << 20), mode="rb") as gz:
                with tarfile.open(fileobj=gz, mode="r|") as tar:
                    for m in tar:
                        if m.name not in want:
                            continue
                        refuse(m.name not in seen, "duplicate E0 archive member: " + m.name, "e0_archive")
                        seen.add(m.name)
                        rel = want[m.name]
                        refuse(m.isfile() and m.size == e0["sizes"][rel],
                               "E0 archive member is not a regular file of the recorded size: " + rel, "e0_archive")
                        target = dst / rel
                        target.parent.mkdir(parents=True, exist_ok=True)
                        h = hashlib.sha256()
                        n = 0
                        src = tar.extractfile(m)
                        with target.open("xb") as g:
                            for chunk in iter(lambda: src.read(1 << 20), b""):
                                h.update(chunk)
                                g.write(chunk)
                                n += len(chunk)
                        refuse(n == m.size and h.hexdigest() == e0["files"][rel],
                               "E0 archive member differs from the committed E0 inventory: " + rel, "e0_archive")
                        got[rel] = True
        except (tarfile.TarError, EOFError, OSError, zlib.error) as exc:
            raise MixRefuse("E0 archive not readable: " + type(exc).__name__, "e0_archive")
        while hr.read(1 << 20):
            pass
    refuse(R.stamp_of(path) == st0, "E0 archive changed while it was read", "e0_archive")
    refuse(hr.h.hexdigest() == e0["archive_sha256"], "E0 archive differs from the committed E0 receipt (sha256)",
           "e0_archive")
    refuse(sorted(got) == sorted(want.values()), "E0 archive lacks a needed member", "e0_archive")


def stage_e0(R, prof, run, plan):
    e0 = prof["e0"]
    src = plan["e0"]
    root = run / "stage" / "E0"
    final = root / e0["case"]
    if src["source"] == "folder":
        for rel in e0_order(e0):
            copy_hashed(Path(src["folder"]) / rel, final / rel, e0["files"][rel], e0["sizes"][rel], rel)
        return dict(source="folder", folders_found=src["count"], archive_sha256=None)
    refuse(src["source"] == "archive" and src["archives"], "no E0 reference located at start", "e0_missing")
    last = None
    for i, cand in enumerate(src["archives"]):
        dst = root / ("try%d" % i) / e0["case"]
        try:
            stage_e0_archive(R, Path(cand), dst, e0)
        except MixRefuse as exc:
            last = exc
            shutil.rmtree(str(dst.parent), ignore_errors=True)
            continue
        os.rename(str(dst), str(final))
        return dict(source="archive", archives_found=len(src["archives"]), archive_sha256=e0["archive_sha256"])
    raise MixRefuse("no E0 archive matched the committed E0 receipt (last refusal: %s)" % (last.code if last else "-"),
                    "e0_archive")


def e0_qualifier(prof, obs):
    """E0 case binding: the deck must be the committed E0 deck; the binding is the registered fixed PRECAL_E0 recipe."""
    e0 = prof["e0"]

    def bind(cid, deck, meta):
        refuse(cid == e0["case"], "E0 case name differs", "e0_deck")
        refuse(type(deck) is bytes and sha_b(deck) == e0["files"]["in.mixer"], "E0 in.mixer differs from the committed E0",
               "e0_deck")
        refuse(type(meta) is dict and meta.get("deck_sha256") == sha_b(deck) and meta.get("deck_bytes") == len(deck),
               "E0 deck_meta.json does not bind the deck bytes", "e0_meta")
        if prof.get("reference") == "synthetic":
            return copy.deepcopy(e0["binding"])
        return obs.validate_case(cid, deck, meta)
    return bind


def load_e0(R, obs, prof, e0_dir, sources, listings, optional):
    g = dict(obs._load.__globals__)
    g["validate_case"] = e0_qualifier(prof, obs)
    g["_log_contract"] = R.native_log(obs)
    load = obs._load
    loader = types.FunctionType(load.__code__, g, load.__name__, load.__defaults__, load.__closure__)
    return loader(prof["e0"]["case"], str(e0_dir), sources, listings, optional)


def e0_qualify(R, obs, prof, run):
    """Load the staged E0 with the registered observer and check that its three reference variances reproduce the
    committed E0 receipt.  The values stay in out/e0.json."""
    e0 = prof["e0"]
    d = run / "stage" / "E0" / e0["case"]
    sources, listings, optional = {}, {}, {}
    obs._verify_bound()
    ref = load_e0(R, obs, prof, d, sources, listings, optional)
    fp = ref["frame_plan"]
    refuse(fp["mode"] == "t0_only" and fp["t0_step"] == e0["t0_step"], "E0 frame plan differs from the committed E0",
           "e0_plan")
    t0rel = "post/mix_%d.liggghts" % e0["t0_step"]
    refuse([f["sha256"] for f in ref["frames"]] == [e0["files"][t0rel]], "E0 t0 frame bytes differ", "e0_file")
    B = ref["binding"]
    sr = {}
    for (cells, axial), key in zip(GRIDS, GRID_KEYS):
        cs = obs.mixing.cell_stats(ref["arrays"][0], B["r_container"], cells=cells, x_cells=axial, n_min=N_MIN, axis="x")
        sr[key] = float(cs["s2"])
    obs._verify_sources(sources, listings, optional)
    want = e0["sr_receipt"]
    refuse(all(math.isfinite(sr[k]) and sr[k] >= 0 for k in GRID_KEYS), "E0 reference variance not finite", "e0_sr")
    diff = {k: abs(sr[k] - want[k]) / abs(want[k]) if want[k] else abs(sr[k]) for k in GRID_KEYS}
    refuse(all(diff[k] <= SR_REL_TOL for k in GRID_KEYS), "E0 reference variances differ from the committed E0 receipt",
           "e0_sr")
    names = {1: "AM_P", 2: "AM_S", 3: "SE"}
    c = ref["counts"]
    return dict(case=B["case_id"], role=B["role"], seed=B["seed"], t0_step=fp["t0_step"], t0_frame_sha256=e0["files"][t0rel],
                files=dict(e0["files"]), counts=dict(observed={names[int(k)]: v for k, v in c["observed_by_type"].items()},
                                                     planned={names[int(k)]: v for k, v in c["planned_by_type"].items()},
                                                     initial_missing=c["initial_missing"]),
                completion_log=ref["completion_log"], sr=sr, sr_receipt=dict(want), sr_receipt_rel_diff=diff,
                sr_receipt_match=True, n_min=N_MIN, axis="x")


# ───────────────────────── login node: check · start · status · show · selfcheck ─────────────────────────
def print_arm_line(prof, a, f):
    e = prof["arms"][a]
    rec = f["record"]
    mb = sum(f["sizes"].values()) // (1024 ** 2)
    say("CHECK_ARM %s role=%s seed=%d kind=%s job=%s w9=%s disposition=%s record=ok sums=ok archives_mb=%d" % (
        a, e["role"], e["seed"], e["kind"], e["job"], rec.get("w9"), rec.get("disposition"), mb))


def queue_facts(rows):
    same = [r for r in rows if r["name"] == JOB_NAME]
    used = sum(r["cpus"] for r in rows if r["qos"] in (QOS, "") and r["state"] not in RB.TERMINAL)
    return same, used


def disk_need(prof, facts):
    total = 0
    for a, f in facts.items():
        t0 = f["run"] / "post" / ("mix_%d.liggghts" % (prof["t0_ordinal"] * prof["dump_every"]))
        frame = t0.stat().st_size if t0.is_file() else 32 * 1024 ** 2
        total += int(1.25 * 101 * frame) + 64 * 1024 ** 2
    e0 = prof["e0"]
    return total + 2 * e0["sizes"]["post/mix_%d.liggghts" % e0["t0_step"]] + 2 * 1024 ** 3


def run_check(prof, search_root, e0_root, quiet=False):
    R = RB
    problems = []
    obs = None
    env = R.env_versions()
    if not env.get("numpy") or not env.get("scipy"):
        problems.append(("env", "numpy and scipy must import in this interpreter (conda env myenv or MB2MIX_PY)"))
    try:
        obs = R.load_observer(OBS_DIR, prof["observer"])
        need(prof["observer"][prof["registered_observer"]] == sha_file(OBS_DIR / "mixer_precal_observe.py"),
             "registered observer sha differs", "observer_sha")
        need(tuple(tuple(g) for g in obs.GRIDS) == GRIDS, "observer grids differ from the three registered grids",
             "observer_sha")
    except (MixStop, R.Stop) as exc:
        problems.append((exc.code, str(exc)))
    except Exception as exc:  # an import failure of numpy/scipy inside the observer
        problems.append(("observer_boot", scrub(R, repr(exc))))
    facts, probs = R.inspect_all(prof, search_root)
    problems += probs
    try:
        e0 = locate_e0(prof, e0_root)
    except (MixStop, OSError) as exc:
        e0 = dict(source="missing", folder=None, count=0, archives=[])
        problems.append(("e0_search", scrub(R, exc)))
    if e0["source"] == "missing":
        problems.append(("e0_missing", "E0 reference (PRECAL_E0, job %s) not found under %s — neither a folder with its "
                                       "four committed files nor %s of the committed size" % (
                                           prof["e0"]["job"], R.show(e0_root), prof["e0"]["archive_name"])))
    if not quiet:
        for a in ORDER:
            if a in facts:
                print_arm_line(prof, a, facts[a])
        for w in sorted({prof["arms"][a]["wave"] for a in facts}):
            a = next(x for x in ORDER if x in facts and prof["arms"][x]["wave"] == w)
            src = facts[a]["source"]
            say("CHECK_SOURCE wave=%d source_tar=%s release_member_equal=%s (report only)" % (
                w, "present" if src["present"] else "absent",
                {True: "yes", False: "no", None: "-"}.get(src.get("release_member_equal"), "unreadable")))
        say("CHECK_E0 source=%s folders=%d archives=%d case=%s job=%s seed=%d" % (
            e0["source"], e0["count"], len(e0["archives"]), prof["e0"]["case"], prof["e0"]["job"], prof["e0"]["seed"]))
    queue = None
    try:
        rows = R.squeue_rows()
        same, used = queue_facts(rows)
        queue = dict(same_name=len(same), cpu60_used=used)
    except R.Stop as exc:
        problems.append((exc.code, str(exc)))
    need_b = disk_need(prof, facts) if facts else 0
    free = R.free_bytes(HERE)
    if need_b and free < need_b:
        problems.append(("disk", "free %d GB < needed %d GB under the tool folder" % (free // 1024 ** 3, need_b // 1024 ** 3)))
    if not quiet:
        say("CHECK_TOOLS readout_tool=ok observer=%s" % ("ok(9)" if obs is not None else "refused"))
        say("CHECK_ENV python=ok numpy=%s scipy=%s" % ("ok" if env.get("numpy") else "missing",
                                                     "ok" if env.get("scipy") else "missing"))
        if queue is not None:
            say("CHECK_QUEUE same_name=%d cpu60_used=%d cap=%d new=%d" % (queue["same_name"], queue["cpu60_used"], CAP, CPUS))
        say("CHECK_DISK free_gb=%d need_gb=%d" % (free // 1024 ** 3, max(need_b // 1024 ** 3, 1)))
        say("CHECK_RULES e0-seed: refuse = registered observer rule (E0 seed must equal the arm seed, the six arms stop) "
            "· exempt = existing E0 with only the seed field aligned · seed-summary: values | paired | paired-t · "
            "b2s3c, resumed-log, count-rule = the 12-08 readout rules · --decided = the first author's 2026-12-09 rules")
    return facts, problems, env, queue, obs, e0


def stop_lines(problems):
    for code, msg in problems:
        say("⛔ [%s] %s" % (code, msg))
    say("STOP codes=%s" % ",".join(sorted({c for c, _ in problems})))


def rules_hint():
    return " ".join("--%s <%s>" % (k.replace("_", "-"), "|".join(v)) for k, v in RULES)


def decided_flags():
    return " ".join("--%s %s" % (k.replace("_", "-"), v) for k, v in DECIDED)


def rules_provenance(rules, source):
    """Where the five rules of an attempt came from (--decided or the command line) and whether they equal the first
    author's 2026-12-09 decision — recorded in plan.json, start.json, receipt.json and mixing.json."""
    return dict(rules_source=source, decided_match=dict(rules) == dict(DECIDED), decided_rules=dict(DECIDED),
                decided_note=DECIDED_NOTE)


def decided_rules(given, prof):
    """start --decided: the decided five; an explicit flag next to it must say the same; the three readout rules must be
    the rules of the 12-09 readout this report is bound to (profile readout_receipt)."""
    dec = dict(DECIDED)
    bad = ["--%s %s (decided %s)" % (k.replace("_", "-"), v, dec[k]) for k, v in given.items()
           if v is not None and not v == dec[k]]
    if bad:
        raise MixStop("--decided fixes the first author's 2026-12-09 rules; the command line also gives " + ", ".join(bad)
                      + " — drop --decided or the other flag", "rules_conflict")
    rr = (prof.get("readout_receipt") or {}).get("rules")
    if not rr == {k: dec[k] for k in READOUT_RULES}:
        raise MixStop("the decided b2s3c / resumed-log / count-rule are not the rules of the 12-09 readout in this profile "
                      "— the decision is bound to that readout", "rules_decided")
    return dec


def cmd_check(args):
    prof = PROF
    say("[mb2mix] check — %s · profile %s (reads only)" % (TOOL, prof["_label"]))
    root = Path(args.search_root or RB.HOME)
    facts, problems, env, queue, obs, e0 = run_check(prof, root, Path(args.e0_root or root))
    if queue is not None and queue["same_name"]:
        problems.append(("same_name", "a job named %s is in the queue" % JOB_NAME))
    if problems:
        stop_lines(problems)
        return 2
    say("CHECK_OK arms=%d e0=%s" % (len(facts), e0["source"]))
    say("next (only after the first author's GO; rules decided 2026-12-09) = bash ~/%s/mb2mix.sh start --decided" % HERE.name)
    say("  --decided = %s   (the same rules written out; flags without --decided: %s)" % (decided_flags(), rules_hint()))
    return 0


def run_dirs():
    return sorted(d for d in RUNS_DIR.iterdir() if d.is_dir()) if RUNS_DIR.is_dir() else []


def previous_runs():
    out = []
    for d in run_dirs():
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
        "# mixer B2 mixing-index (M) report job - written by mixer_b2_mixing.py (%s); do not edit" % TOOL,
        "set -u",
        "umask 077",
        "cd -- " + q(str(run)) + " || exit 2",
        "jid=${SLURM_JOB_ID:-}",
        "case \"$jid\" in ''|*[^0-9]*) echo 'HOLD: not a Slurm job' >&2; exit 2;; esac",
        "export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1",
        "exec " + q(py) + " -I -B " + q(str(TOOL_PATH)) + " job --run-dir " + q(str(run)),
    ]) + "\n"


def cmd_start(args):
    R = RB
    prof = PROF
    say("[mb2mix] start — %s · profile %s" % (TOOL, prof["_label"]))
    rules = {k: getattr(args, k) for k, _ in RULES}
    source = "command_line"
    if args.decided:
        try:
            rules = decided_rules(rules, prof)
        except MixStop as exc:
            stop_lines([(exc.code, str(exc))])
            return 2
        source = DECIDED_SOURCE
    miss = [k for k, v in rules.items() if v is None]
    if miss:
        stop_lines([("rules_missing", "decide before the report opens any value: --%s" % " --".join(
            m.replace("_", "-") for m in miss))])
        return 2
    allowed = dict(RULES)
    bad = [k for k, v in rules.items() if v not in allowed[k]]
    if bad:
        stop_lines([("rules_value", "unknown rule value: " + ", ".join(bad))])
        return 2
    root = Path(args.search_root or R.HOME)
    facts, problems, env, queue, obs, e0 = run_check(prof, root, Path(args.e0_root or root), quiet=True)
    prev = previous_runs()
    if prev and not args.again:
        problems.append(("previous_run", "an M report was already started (%s) — no automatic re-run; --again makes a "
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
    attempt = len(run_dirs()) + 1
    run = RUNS_DIR / ("%s_%03d" % (time.strftime("%Y%m%d-%H%M%S"), attempt))
    run.mkdir()
    plan = dict(schema="mixer_b2_mixing_plan/1", tool=TOOL, tool_sha256=sha_file(TOOL_PATH), readout_tool_sha256=RB_SHA256,
                profile_label=prof["_label"], rules=rules, attempt=attempt, created_unix=time.time(),
                python=sys.executable, cpus=CPUS, **rules_provenance(rules, source),
                arms={a: dict(run=str(facts[a]["run"]), ctx=str(facts[a]["ctx"]), coll=str(facts[a]["coll"]),
                              pointer_sha256=facts[a]["pointer_sha256"], source=facts[a]["source"],
                              original_bundle=facts[a]["original_bundle"]) for a in ORDER},
                e0=dict(source=e0["source"], folder=str(e0["folder"]) if e0["folder"] is not None else None,
                        count=e0["count"], archives=[str(p) for p in e0["archives"]]))
    (run / "plan.json").write_text(json.dumps(plan, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    script = run / "job.sh"
    script.write_text(job_script(run, sys.executable), encoding="utf-8")
    argv = ["sbatch", "--parsable", "--no-requeue", "--partition=" + PARTITION, "--qos=" + QOS, "--nodes=1",
            "--ntasks=1", "--cpus-per-task=%d" % CPUS, "--time=" + WALL, "--job-name=" + JOB_NAME,
            "--chdir=" + str(run), "--output=" + str(run / "slurm.out"), "--error=" + str(run / "slurm.err"), str(script)]
    try:
        r = R.run_cmd(argv, timeout=SBATCH_TIMEOUT_S)
    except (OSError, subprocess.SubprocessError) as exc:
        stop_lines([("sbatch", "sbatch did not answer: " + scrub(R, exc))])
        return 2
    m = re.fullmatch(r"([0-9]+)(;[\w.-]+)?", r.stdout.strip())
    if not (r.returncode == 0 and m):
        (run / "sbatch.reply").write_text("rc %d\n%s\n%s\n" % (r.returncode, r.stdout, r.stderr), encoding="utf-8")
        stop_lines([("sbatch", "sbatch refused or answered unclearly (rc %d) — no automatic retry; see %s" % (
            r.returncode, R.show(run / "sbatch.reply")))])
        return 2
    jid = m.group(1)
    shape = [a for a in argv if a.startswith("--") and not a.startswith(("--chdir", "--output", "--error"))]
    (run / "start.json").write_text(json.dumps(dict(tool=TOOL, job_id=jid, rules=rules, attempt=attempt,
                                                    previous_attempts=prev, argv_shape=shape, submitted_unix=time.time(),
                                                    **rules_provenance(rules, source)), indent=2, sort_keys=True) + "\n",
                                    encoding="utf-8")
    say("START_OK job=%s run=%s rules=%s source=%s decided=%s" % (
        jid, R.show(run), ",".join("%s:%s" % (k, rules[k]) for k, _ in RULES), source,
        "yes" if rules == dict(DECIDED) else "no"))
    say("next = bash ~/%s/mb2mix.sh status   ·   after it ends: bash ~/%s/mb2mix.sh show" % (HERE.name, HERE.name))
    return 0


def latest_run():
    runs = [d for d in run_dirs() if (d / "start.json").is_file()]
    return runs[-1] if runs else None


def cmd_status(args):
    run = latest_run()
    if run is None:
        say("STATUS no M report started")
        return 0
    st = read_json(run / "start.json")
    state, code = RB.job_state(st["job_id"])
    done = len(list((run / "out" / "arms").glob("*.json"))) if (run / "out" / "arms").is_dir() else 0
    say("STATUS job=%s state=%s exit=%s e0=%s arms_done=%d/6 outputs=%s run=%s" % (
        st["job_id"], state, code or "-", "done" if (run / "out" / "e0.json").is_file() else "-", done,
        "yes" if (run / "out.tgz").is_file() else "no", RB.show(run)))
    return 0


def screen_lines(run):
    lines = []
    e0j = read_json(run / "out" / "e0.json")
    lines.append("MIX_E0 status=%s code=%s source=%s" % (e0j["status"], e0j.get("code") or "-", e0j.get("source") or "-"))
    mix = read_json(run / "out" / "mixing.json")
    for a in ORDER:
        x = mix["arms"][a]
        lines.append("MIX_ARM %s status=%s code=%s eligible=%s why=%s" % (
            a, x["status"], x.get("code") or "-", "yes" if x["eligible"] else "no", x["eligibility_code"]))
    lines.append("MIX_PAIRS valid=%s of=3 summary=%s aggregate=%s" % (
        "-" if mix["pairs_valid"] is None else mix["pairs_valid"], mix["rules"]["seed_summary"],
        mix["seed_summary"]["status"]))
    for ln in (run / "out" / "SHA256SUMS").read_text(encoding="ascii").splitlines():
        lines.append("SHA256 " + ln)
    if (run / "out.tgz").is_file():
        lines.append("OUT_TGZ %s  %s" % (sha_file(run / "out.tgz"), RB.show(run / "out.tgz")))
    return lines


def cmd_show(args):
    run = latest_run()
    if run is None or not (run / "out" / "mixing.json").is_file():
        say("SHOW nothing finished yet (status first)")
        return 2
    for ln in screen_lines(run):
        say(ln)
    say("bring back = the single file out.tgz above (values are read only after it is uploaded)")
    return 0


def cmd_selfcheck(args):
    R = RB
    prof = PROF
    say("[mb2mix] selfcheck — no data · profile %s" % prof["_label"])
    say("SELFCHECK_READOUT_TOOL sha256=%s" % RB_SHA256)
    obs = R.load_observer(OBS_DIR, prof["observer"])
    reg = prof["registered_observer"]
    need(sha_file(OBS_DIR / (reg + ".py")) == prof["observer"][reg], "registered observer sha", "observer_sha")
    say("SELFCHECK_OBSERVER modules=9 registered=%s sha256=%s" % (reg, prof["observer"][reg]))
    need(tuple(tuple(g) for g in obs.GRIDS) == GRIDS, "observer grids differ", "observer_sha")
    say("SELFCHECK_GRIDS grids=%s n_min=%d axis=x observer=same" % (",".join(GRID_KEYS), N_MIN))
    e0 = prof["e0"]
    if prof.get("reference") == "synthetic":
        RR = copy.deepcopy(e0["binding"])
    else:
        item = obs.preparation.prepare_case(e0["case"])
        need(sha_b(item["deck"]) == e0["files"]["in.mixer"], "PRECAL_E0 recipe deck differs from the committed E0 deck",
             "e0_deck")
        RR = obs.validate_case(e0["case"], item["deck"], item["meta"])
        obs._check_binding(RR, e0["case"])
        t0 = e0["t0_step"]
        fp = obs._frozen_plan(item["deck"], RR, [(t0, Path("post/mix_%d.liggghts" % t0))])
        need(fp["mode"] == "t0_only" and fp["t0_step"] == t0, "PRECAL_E0 recipe frame plan differs", "e0_plan")
    need(RR["seed"] == e0["seed"] and RR["role"] == "E0", "E0 binding seed or role", "e0_deck")
    refused, passed = 0, 0
    seeds = sorted({prof["arms"][a]["seed"] for a in ORDER})
    for role in ("U", "C"):
        B = R.reference_binding(obs, prof, role)
        for s in seeds:
            Bs = dict(B, seed=s)
            try:
                obs.qualify_reference(Bs, RR)
            except obs.Tech as exc:
                if "seed" in str(exc):
                    refused += 1
            obs.qualify_reference(dict(Bs, seed=RR["seed"]), RR)
            passed += 1
    say("SELFCHECK_E0 case=%s job=%s seed=%d t0_step=%d dump_every=%d deck=committed" % (
        e0["case"], e0["job"], RR["seed"], e0["t0_step"], e0["dump_every"]))
    say("SELFCHECK_E0_SEED registered=refuses %d/%d arm-seed bindings · exempt=passes %d/%d (the rule --e0-seed decides)" % (
        refused, 2 * len(seeds), passed, 2 * len(seeds)))
    allowed = dict(RULES)
    need(sorted(k for k, _ in DECIDED) == sorted(allowed) and all(v in allowed[k] for k, v in DECIDED),
         "the decided rules are not one allowed value per rule", "rules_decided")
    decided_rules({k: None for k in allowed}, prof)
    say("SELFCHECK_DECIDED source=%s rules=%s readout_rules_1209=same" % (
        DECIDED_SOURCE, ",".join("%s:%s" % (k, v) for k, v in DECIDED)))
    say("SELFCHECK_OK")
    return 0


# ───────────────────────── job (inside Slurm) ─────────────────────────
def strip_cells(cs):
    return {k: v for k, v in cs.items() if not k == "p"}


def mixing_record(obs, mq, bin_steps, e0sr):
    """The registered observer's M output per grid, without the per-cell arrays, with an arithmetic check."""
    grids = []
    items = mq["grids"]
    refuse(len(items) == len(GRIDS), "observer returned another number of grids", "arithmetic")
    for (cells, axial), key, item in zip(GRIDS, GRID_KEYS, items):
        refuse(list(item["grid"]) == [cells, cells, axial] and item["n_min"] == N_MIN and item["axis"] == "x",
               "observer grid order or convention differs", "arithmetic")
        refuse(item.get("status") == "OK", "observer grid status", "arithmetic")
        frames = [strip_cells(r) for r in item["frames"]]
        refuse([int(r["step"]) for r in frames] == list(bin_steps), "M frames are not the registered window", "arithmetic")
        s0, sr = float(item["S0"]), float(item["SR"])
        refuse(sr == e0sr[key], "SR differs from the qualified E0 reference variance", "arithmetic")
        for r in frames:
            refuse(r["M"] == (s0 - float(r["s2"])) / (s0 - sr), "frame M is not (S0 - S)/(S0 - SR)", "arithmetic")
        vals = [float(r["M"]) for r in frames]
        mean = math.fsum(vals) / len(vals)
        sd = math.sqrt(math.fsum((v - mean) ** 2 for v in vals) / (len(vals) - 1)) if len(vals) > 1 else 0.0
        refuse(math.isclose(mean, item["M_mean"], rel_tol=1e-12, abs_tol=1e-15), "M mean recount differs", "arithmetic")
        refuse(math.isclose(sd, item["M_sd"], rel_tol=1e-9, abs_tol=1e-15), "M frame SD recount differs", "arithmetic")
        grids.append(dict(grid=key, cells=[cells, cells, axial], n_min=item["n_min"], axis=item["axis"],
                          r_container=item["r_container"], status="OK", S0=s0, SR=sr,
                          S0_over_SR=(s0 / sr) if sr > 0 else None, M_mean=item["M_mean"], M_sd=item["M_sd"],
                          qc=item["qc"], t0_stats=strip_cells(item["t0_stats"]),
                          reference_t0_stats=strip_cells(item["reference_t0_stats"]), frames=frames,
                          sd_note=item["sd_note"]))
    return clean(dict(grids=grids, denominator=mq["denominator"], frame_steps=list(bin_steps),
                      definition="M = (S0 - S)/(S0 - SR) per frame; registered observer mixing_summary; no clipping"))


def cmd_marm(args):
    R = RB
    prof = PROF
    run = Path(args.run_dir)
    plan = read_json(run / "plan.json")
    arm = args.arm
    out = run / "out" / "arms" / (arm + ".json")
    e = prof["arms"][arm]
    loc = plan["arms"][arm]
    res = dict(schema="mixer_b2_mixing_arm/1", label="DEVELOPMENT_DATA_ONLY", arm=arm, case="MIXER_B2_" + arm,
               role=e["role"], seed=e["seed"], ratio=e["ratio"], kind=e["kind"], status="TECH", code=None, reasons=[],
               started_unix=time.time())
    stage_root = None
    try:
        need(plan["profile_label"] == prof["_label"], "profile changed since start", "profile")
        e0j = read_json(run / "out" / "e0.json")
        refuse(e0j.get("status") == "OK", "E0 reference not qualified", "e0_unavailable")
        ctx = Path(loc["ctx"])
        record, psha = R.verify_pointer(prof, arm, ctx)
        need(psha == loc["pointer_sha256"], "return pointer changed since start", "pointer")
        coll, sizes = R.verify_sums(prof, arm, ctx)
        refuse(sha_file(coll / "b2_report.tar.gz") == e["archives"]["b2_report.tar.gz"],
               "b2_report.tar.gz differs from the committed receipt", "archive_hash")
        res["archives"] = dict(e["archives"])
        obs = R.load_observer(OBS_DIR, prof["observer"])
        ref_b = R.reference_binding(obs, prof, e["role"])
        b12 = prof["readout_1209"][arm]
        (run / "stage").mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="stage_%s_" % arm, dir=str(run / "stage")) as tmpd:
            stage_root = tmpd
            run_dir = Path(tmpd) / ("MIXER_B2_" + arm)
            run_dir.mkdir()
            frames, controls, other = R.stage_archive(coll / "b2_full_result.tar.gz", run_dir, arm, e, prof,
                                                      e["archives"]["b2_full_result.tar.gz"])
            manifest = sha_b(R.canon(sorted([s, f["sha256"]] for s, f in frames.items())).encode())
            res["frames"] = dict(names=len(frames), used=None, manifest_sha256=manifest, archive_other=other)
            res["controls"] = {k: v["sha256"] for k, v in sorted(controls.items())}
            rinfo = R.check_controls(run_dir, arm, e, prof, record, controls)
            if rinfo:
                res["resume"] = rinfo
            refuse(manifest == b12["manifest_sha256"], "frame manifest differs from the 12-09 readout", "readout_binding")
            refuse(res["controls"] == b12["controls"], "control files differ from the 12-09 readout", "readout_binding")
            g = dict(obs._load.__globals__)
            g["validate_case"] = R.make_qualifier(prof, arm, ref_b)
            sources, listings, optional = {}, {}, {}
            if e["kind"] == "resumed" and plan["rules"]["resumed_log"] == "rlc1":
                g["_log_contract"] = R.make_rlc1(obs, run_dir, record["resume"], sources)
            else:
                g["_log_contract"] = R.native_log(obs)
            load = obs._load
            loader = types.FunctionType(load.__code__, g, load.__name__, load.__defaults__, load.__closure__)
            obs._verify_bound()
            data = loader("MIXER_B2_" + arm, str(run_dir), sources, listings, optional)
            fp = data["frame_plan"]
            de = prof["dump_every"]
            bin_steps = [int(s) for s in fp["bin_steps"]]
            refuse(fp["t0_step"] == prof["t0_ordinal"] * de and [s // de for s in bin_steps] == list(
                range(prof["window"][0], prof["window"][1] + 1)), "observer frame plan differs from registration",
                "frame_set")
            used = [[f["step"], f["sha256"]] for f in data["frames"]]
            refuse([u[1] for u in used] == [frames[u[0]]["sha256"] for u in used],
                   "observed frame bytes differ from the archive manifest", "frame_set")
            res["frames"]["used"] = len(used)
            res["frames"]["used_sha256"] = used
            refuse(sha_b(R.canon(used).encode()) == b12["used_sha256_digest"], "used frames differ from the 12-09 readout",
                   "readout_binding")
            res["completion_log"] = data["completion_log"]
            counts = data["counts"]
            names = {1: "AM_P", 2: "AM_S", 3: "SE"}
            observed = {names[int(k)]: v for k, v in counts["observed_by_type"].items()}
            res["counts"] = dict(observed=observed, planned={names[int(k)]: v for k, v in counts["planned_by_type"].items()},
                                 registered=dict(prof["registered_counts"]),
                                 equal_registered=observed == prof["registered_counts"],
                                 initial_missing=counts["initial_missing"], rule=counts["rule"])
            refuse(observed == b12["observed"], "observed phase counts differ from the 12-09 readout", "readout_binding")
            itr = R.canonical_itr(data["arrays"][0])
            res["id_type_radius_sha256"] = itr
            refuse(itr == b12["id_type_radius_sha256"], "ids/types/radii differ from the 12-09 readout", "readout_binding")
            e0_dir = run / "stage" / "E0" / prof["e0"]["case"]
            ref = load_e0(R, obs, prof, e0_dir, sources, listings, optional)
            rb_, rr = data["binding"], ref["binding"]
            rule = plan["rules"]["e0_seed"]
            try:
                if rule == "refuse":
                    obs.qualify_reference(rb_, rr)
                else:
                    obs.qualify_reference(dict(rb_, seed=rr["seed"]), rr)
            except obs.Tech as exc:
                raise MixRefuse("E0 reference refused by the registered rule: " + str(exc),
                                "e0_seed" if "seed" in str(exc) else "e0_reference")
            res["e0_binding"] = dict(e0_case=rr["case_id"], e0_seed=rr["seed"], arm_seed=rb_["seed"], seed_rule=rule,
                                     seed_equal=rb_["seed"] == rr["seed"],
                                     qualify="registered" if rule == "refuse" else "registered_with_seed_aligned",
                                     e0_t0_sha256=ref["frames"][0]["sha256"])
            obs._verify_sources(sources, listings, optional)
            cq, mq = obs._metrics(data, ref)
            obs._verify_sources(sources, listings, optional)
            tot = b12["totals"]
            for key, tk in (("se_frac_in_clusters", "cluster"), ("se_attached_any_frac", "contact")):
                exact = tot[tk] / float(tot["frames"] * tot["denominator_se"])
                refuse(math.isclose(exact, cq["bin"]["mean"][key], rel_tol=1e-14, abs_tol=1e-15),
                       "contact means differ from the 12-09 readout", "readout_binding")
            res["readout_1209"] = dict(manifest=True, used_frames=True, controls=True, counts=True, id_type_radius=True,
                                       contact_means=True, out_tgz_sha256=(prof.get("readout_receipt") or {}).get(
                                           "out_tgz_sha256"))
            res["mixing"] = mixing_record(obs, mq, bin_steps, e0j["sr"])
            res["observer"] = dict(module_sha256=dict(obs._BOUND_DIGESTS), binding_case=rb_["case_id"],
                                   binding_seed=rb_["seed"], reference_case=ref_b["case_id"])
            res.update(status="OK", code=None)
    except (MixRefuse, R.Refuse, MixStop, R.Stop) as exc:
        res.update(status="TECH", code=exc.code, reasons=[scrub(R, exc, [stage_root or ""])])
    except Exception as exc:
        kind = type(exc).__name__
        code = "observer" if kind == "Tech" else ("undefined" if kind == "Undefined" else "process")
        res.update(status="UNDEFINED" if code == "undefined" else "TECH", code=code,
                   reasons=[kind + ": " + scrub(R, exc, [stage_root or ""])])
    res["finished_unix"] = time.time()
    put_m(R, out, clean(res))
    return 0


def pair_m(uj, cj):
    gu = {g["grid"]: g for g in uj["mixing"]["grids"]}
    gc = {g["grid"]: g for g in cj["mixing"]["grids"]}
    out = {}
    for key in GRID_KEYS:
        u, c = gu[key], gc[key]
        diffs = [b["M"] - a["M"] for a, b in zip(u["frames"], c["frames"])]
        mean_d = math.fsum(diffs) / len(diffs)
        sd_d = math.sqrt(math.fsum((x - mean_d) ** 2 for x in diffs) / (len(diffs) - 1)) if len(diffs) > 1 else 0.0
        delta = c["M_mean"] - u["M_mean"]
        out[key] = dict(U_M_mean=u["M_mean"], C_M_mean=c["M_mean"], C_minus_U=delta, frame_mean_of_differences=mean_d,
                        frame_diff_sd=sd_d, sign="zero" if delta == 0 else ("positive" if delta > 0 else "negative"),
                        U_qc_pass=u["qc"]["pass"], C_qc_pass=c["qc"]["pass"], U_S0=u["S0"], C_S0=c["S0"], SR=u["SR"])
    return out


def aggregate_m(prof, arm_jsons, e0j, rules, provenance=None):
    R = RB
    rrules = {k: rules[k] for k in READOUT_RULES}
    arms = {}
    for a in ORDER:
        aj = arm_jsons.get(a)
        ok, why = R.eligibility(prof, a, aj, rrules)
        grids = None
        if aj and aj.get("status") == "OK":
            grids = {g["grid"]: dict(M_mean=g["M_mean"], M_sd=g["M_sd"], S0=g["S0"], SR=g["SR"], S0_over_SR=g["S0_over_SR"],
                                     qc_pass=g["qc"]["pass"]) for g in aj["mixing"]["grids"]}
        arms[a] = dict(status=(aj or {}).get("status", "MISSING"), code=(aj or {}).get("code"), eligible=ok,
                       eligibility_code=why, kind=prof["arms"][a]["kind"], role=prof["arms"][a]["role"],
                       seed=prof["arms"][a]["seed"], ratio=prof["arms"][a]["ratio"], grids=grids,
                       e0_binding=(aj or {}).get("e0_binding"))
    out = dict(schema="mixer_b2_mixing/1", label="DEVELOPMENT_DATA_ONLY", rules=rules, **(provenance or {}),
               e0=dict(status=e0j.get("status"), code=e0j.get("code"), source=e0j.get("source"), case=e0j.get("case"),
                       seed=e0j.get("seed"), job=prof["e0"]["job"], sr=e0j.get("sr"),
                       sr_receipt_match=e0j.get("sr_receipt_match")),
               arms=arms, grids=list(GRID_KEYS))
    if rules["seed_summary"] == "values":
        out.update(pairs=None, pairs_valid=None,
                   seed_summary=dict(status="VALUES_ONLY",
                                     note="registration (ladder.md section 2): the values on the three grids next to the "
                                          "E0 reference; no C-U and no across-seed summary (decided before values)"))
    else:
        pairs, deltas = {}, []
        for fam in FAMILIES:
            u, c = fam + "U", fam + "C"
            seed = prof["arms"][u]["seed"]
            guard = (prof["arms"][c]["seed"] == seed and prof["arms"][u]["ratio"] == 0.1
                     and prof["arms"][c]["ratio"] == 1.0 and prof["arms"][u]["role"] == "U"
                     and prof["arms"][c]["role"] == "C")
            if not (arms[u]["eligible"] and arms[c]["eligible"] and guard):
                pairs[fam] = dict(status="MISSING", seed=seed, U=arms[u]["eligibility_code"],
                                  C=arms[c]["eligibility_code"], pairing_guard=guard)
                continue
            uj, cj = arm_jsons[u], arm_jsons[c]
            same = (uj["mixing"]["frame_steps"] == cj["mixing"]["frame_steps"]
                    and uj["observer"]["module_sha256"] == cj["observer"]["module_sha256"]
                    and uj["e0_binding"]["e0_t0_sha256"] == cj["e0_binding"]["e0_t0_sha256"]
                    and [g["SR"] for g in uj["mixing"]["grids"]] == [g["SR"] for g in cj["mixing"]["grids"]])
            if not same:
                pairs[fam] = dict(status="MISSING", seed=seed, U="pair_provenance", C="pair_provenance",
                                  pairing_guard=guard)
                continue
            m = pair_m(uj, cj)
            pairs[fam] = dict(status="OK", seed=seed, grids=m, same_id_type_radius=uj["id_type_radius_sha256"] ==
                              cj["id_type_radius_sha256"], kinds=dict(U=uj["kind"], C=cj["kind"]))
            deltas.append((fam, m))
        valid = len(deltas)
        if valid < 3:
            ss = dict(status="NEED_THREE_VALID_SEEDS", valid_pairs=valid,
                      note="the across-seed summary is computed only with three valid independent seeds")
        else:
            mets = {}
            for key in GRID_KEYS:
                vals = [m[key]["C_minus_U"] for _, m in deltas]
                mean = math.fsum(vals) / 3
                sd = math.sqrt(math.fsum((v - mean) ** 2 for v in vals) / 2)
                item = dict(seed_values=vals, seed_mean=mean, seed_sd=sd)
                if rules["seed_summary"] == "paired-t":
                    half = R.T_REGISTERED * sd / math.sqrt(3)
                    half_x = R.T_EXACT * sd / math.sqrt(3)
                    item.update(t_registered=R.T_REGISTERED, ci95=[mean - half, mean + half],
                                ci95_exact_t=[mean - half_x, mean + half_x], df=2)
                mets[key] = item
            ss = dict(status="THREE_SEED_PAIRS", valid_pairs=3, comparison="0.10_to_1.00", metrics=mets,
                      note="auxiliary quantity: no threshold, no predicted direction and no category; C-U is M(C) - M(U) "
                           "of the same seed (unitless)")
        out.update(pairs=pairs, pairs_valid=valid, seed_summary=ss)
    out.update(not_in_this_report=NOT_IN_THIS_REPORT, limitations=LIMITATIONS,
               registration=dict(rule_text="docs/reviews/mixer_b2_prereg_20261124/ladder.md section 2 (row: mixing index M)",
                                 reference_variance="docs/reviews/mixer_b2_prereg_20261124/registration.md (E0 gives the "
                                                    "per-grid reference variance of M)",
                                 prereg="docs/reviews/mixer_b2_multiseed_20261202/preregistration.md",
                                 readable_copy="docs/reviews/mixer_b2_multiseed_20261202/preregistration_redecoded_20261208.md",
                                 amendment="docs/reviews/mixer_b2_multiseed_20261202/amendment_resume_draft_20261208.md",
                                 readout="docs/data/mixer_b2_readout_400600_20261209/README.md"))
    return clean(out)


def cmd_job(args):
    R = RB
    prof = PROF
    run = Path(args.run_dir)
    plan = read_json(run / "plan.json")
    jid = os.environ.get("SLURM_JOB_ID") or ""
    need(jid.isdigit(), "not inside a Slurm job", "env")
    cpus = int(os.environ.get("SLURM_CPUS_PER_TASK") or "1")
    t_start = time.time()
    procs = max(1, min(cpus, len(ORDER)))
    say("[mb2mix job %s] %s · E0 reference then %d arms · %d processes" % (jid, TOOL, len(ORDER), procs))
    (run / "out" / "arms").mkdir(parents=True)
    (run / "logs").mkdir(exist_ok=True)
    obs = R.load_observer(OBS_DIR, prof["observer"])
    e0j = dict(schema="mixer_b2_mixing_e0/1", label="DEVELOPMENT_DATA_ONLY", case=prof["e0"]["case"], job=prof["e0"]["job"],
               status="TECH", code=None, reasons=[], source=plan["e0"]["source"])
    try:
        e0j.update(stage_e0(R, prof, run, plan))
        e0j.update(e0_qualify(R, obs, prof, run))
        e0j.update(status="OK", code=None)
    except (MixRefuse, R.Refuse, MixStop, R.Stop) as exc:
        code = exc.code if str(exc.code).startswith("e0_") else "e0_" + str(exc.code)
        e0j.update(status="TECH", code=code, reasons=[scrub(R, exc, [str(run)])])
    except Exception as exc:
        kind = type(exc).__name__
        e0j.update(status="TECH", code="e0_observer" if kind == "Tech" else "e0_process",
                   reasons=[kind + ": " + scrub(R, exc, [str(run)])])
    put_m(R, run / "out" / "e0.json", clean(e0j))
    say("MIX_E0_DONE status=%s code=%s" % (e0j["status"], e0j.get("code") or "-"))
    env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
    todo = list(ORDER) if e0j["status"] == "OK" else []
    for a in ORDER:
        if a not in todo:
            e = prof["arms"][a]
            put_m(R, run / "out" / "arms" / (a + ".json"),
                  dict(schema="mixer_b2_mixing_arm/1", label="DEVELOPMENT_DATA_ONLY", arm=a, case="MIXER_B2_" + a,
                       role=e["role"], seed=e["seed"], ratio=e["ratio"], kind=e["kind"], status="TECH",
                       code="e0_unavailable", reasons=["E0 reference not qualified (out/e0.json); the arm was not read"]))
            say("MIX_ARM_DONE %s status=TECH code=e0_unavailable" % a)
    live = {}
    while todo or live:
        while todo and len(live) < procs:
            a = todo.pop(0)
            lo = open(str(run / "logs" / (a + ".out")), "w")
            le = open(str(run / "logs" / (a + ".err")), "w")
            p = subprocess.Popen([sys.executable, "-I", "-B", str(TOOL_PATH), "marm", "--run-dir", str(run), "--arm", a],
                                 stdout=lo, stderr=le, stdin=subprocess.DEVNULL, env=env)
            live[a] = (p, time.time(), lo, le)
        time.sleep(0.2)
        for a in list(live):
            p, t0, lo, le = live[a]
            rc = p.poll()
            if rc is None and time.time() - t0 > ARM_TIMEOUT_S:
                p.kill()
                p.wait()
                rc = "timeout"
            if rc is not None:
                lo.close()
                le.close()
                del live[a]
                outp = run / "out" / "arms" / (a + ".json")
                if not outp.is_file():
                    e = prof["arms"][a]
                    put_m(R, outp, dict(schema="mixer_b2_mixing_arm/1", label="DEVELOPMENT_DATA_ONLY", arm=a,
                                        case="MIXER_B2_" + a, role=e["role"], seed=e["seed"], ratio=e["ratio"],
                                        kind=e["kind"], status="TECH", code="process",
                                        reasons=["arm process ended without its record (rc %s)" % rc]))
                aj = read_json(outp)
                say("MIX_ARM_DONE %s status=%s code=%s" % (a, aj["status"], aj.get("code") or "-"))
    arm_jsons = {a: read_json(run / "out" / "arms" / (a + ".json")) for a in ORDER}
    prov = rules_provenance(plan["rules"], plan.get("rules_source", "command_line"))
    put_m(R, run / "out" / "mixing.json", aggregate_m(prof, arm_jsons, e0j, plan["rules"], prov))
    reg = prof["registered_observer"]
    receipt = dict(schema="mixer_b2_mixing_receipt/1", label="DEVELOPMENT_DATA_ONLY", tool=TOOL,
                   tool_sha256=sha_file(TOOL_PATH), readout_tool_sha256=sha_file(RB_PATH), profile_label=prof["_label"],
                   rules=plan["rules"], **prov, attempt=plan["attempt"], slurm_job_id=jid, cpus=cpus, started_unix=t_start,
                   finished_unix=time.time(), runtime=R.env_versions(), observer_sha256=dict(obs._BOUND_DIGESTS),
                   registered_observer=dict(name=reg + ".py", sha256=prof["observer"][reg]),
                   e0=dict(status=e0j["status"], code=e0j.get("code"), source=e0j.get("source"), case=prof["e0"]["case"],
                           job=prof["e0"]["job"], files=dict(prof["e0"]["files"]),
                           archive_sha256=prof["e0"]["archive_sha256"] if e0j.get("source") == "archive" else None),
                   readout_1209=prof.get("readout_receipt"),
                   arms={a: dict(status=arm_jsons[a]["status"], code=arm_jsons[a].get("code"),
                                 archives=arm_jsons[a].get("archives"),
                                 manifest_sha256=arm_jsons[a].get("frames", {}).get("manifest_sha256"),
                                 pointer_sha256=plan["arms"][a]["pointer_sha256"],
                                 log_rule=(arm_jsons[a].get("completion_log") or {}).get("rule"),
                                 e0_seed_rule=(arm_jsons[a].get("e0_binding") or {}).get("seed_rule"))
                         for a in ORDER},
                   prints="completion lines, status codes and sha256 only; values are in mixing.json, e0.json and "
                          "arms/*.json",
                   limitations=LIMITATIONS, not_in_this_report=NOT_IN_THIS_REPORT)
    put_m(R, run / "out" / "receipt.json", clean(receipt))
    out = run / "out"
    names = sorted(str(p.relative_to(out)) for p in out.rglob("*") if p.is_file())
    (out / "SHA256SUMS").write_text("".join("%s  %s\n" % (sha_file(out / n), n) for n in names), encoding="ascii")
    R.write_tgz(run)
    shutil.rmtree(str(run / "stage"), ignore_errors=True)
    for ln in screen_lines(run):
        say(ln)
    say("MIX_DONE")
    return 0


# ───────────────────────── main ─────────────────────────
def main(argv=None):
    global RB, PROF
    ap = argparse.ArgumentParser(description="mixer B2 mixing index M on three grids (ibb, qos cpu-60) — see the README")
    sub = ap.add_subparsers(dest="cmd")
    c = sub.add_parser("check")
    c.add_argument("--search-root")
    c.add_argument("--e0-root")
    s = sub.add_parser("start")
    for k, _ in RULES:
        s.add_argument("--" + k.replace("_", "-"))
    s.add_argument("--decided", action="store_true",
                   help="the first author's 2026-12-09 rules: " + " ".join("--%s %s" % (k.replace("_", "-"), v)
                                                                       for k, v in DECIDED))
    s.add_argument("--again", action="store_true")
    s.add_argument("--search-root")
    s.add_argument("--e0-root")
    sub.add_parser("status")
    sub.add_parser("show")
    sub.add_parser("selfcheck")
    j = sub.add_parser("job")
    j.add_argument("--run-dir", required=True)
    a = sub.add_parser("marm")
    a.add_argument("--run-dir", required=True)
    a.add_argument("--arm", required=True, choices=ORDER)
    args = ap.parse_args(argv)
    fn = dict(check=cmd_check, start=cmd_start, status=cmd_status, show=cmd_show, selfcheck=cmd_selfcheck,
              job=cmd_job, marm=cmd_marm).get(args.cmd)
    if fn is None:
        ap.print_help()
        return 2
    try:
        RB = load_rb()
        PROF = load_profile(RB)
        return fn(args)
    except MixStop as exc:
        stop_lines([(exc.code, str(exc))])
        return 2
    except Exception as exc:
        if RB is not None and isinstance(exc, RB.Stop):
            stop_lines([(exc.code, str(exc))])
            return 2
        raise


if __name__ == "__main__":
    sys.exit(main())
