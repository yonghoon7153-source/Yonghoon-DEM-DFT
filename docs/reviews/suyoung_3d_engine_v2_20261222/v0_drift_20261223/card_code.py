#!/usr/bin/env python3
"""Which instructions does a card get for the engine's step?  Needs Taichi and a C compiler, no card.  DEVELOPMENT_DATA_ONLY.

Taichi hands the text of every kernel (PTX) to the driver library.  Here a stand-in for that library takes the text, writes it down and computes nothing; it says it is a card of the
kind in the server (compute capability 8.6).  So this is the very text that Taichi 1.7.3 makes for that card.  Counted: quotients, additions into the grid, float64 arithmetic;
shown: the lines that turn the momentum of a node into its speed; compared line by line: what does fast_math change?
  card_code.py        table for the engine (transfer single / double, fast_math off / on) and for the variants of card_diagnosis.py; at the end: how much memory
                      Taichi asks this card for with the registered bed, and how much of it its data structures take (its own trace log)"""
import collections
import difflib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "known_solutions")]
DRIVER = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#define F(name, ...) int name(__VA_ARGS__)
#define NOTHING(name) int name() { return 0; }
static int modules = 0;
static int none(const void *p) { return (size_t)p < 4096; }
static void copy(void *a, const void *b, size_t n) { if (none(a)) return; if (none(b)) memset(a, 0, n); else memcpy(a, b, n); }
static int room(void **p, size_t n) { fprintf(stderr, "ASKED %zu\n", n); *p = mmap(0, n + 4096, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_NORESERVE, -1, 0); return *p == MAP_FAILED ? 2 : 0; }
F(cuGetErrorName, int e, const char **s) { *s = "stand-in"; return 0; }
F(cuGetErrorString, int e, const char **s) { *s = "stand-in"; return 0; }
F(cuDriverGetVersion, int *v) { *v = 12080; return 0; }
F(cuDeviceGetCount, int *n) { *n = 1; return 0; }
F(cuDeviceGet, int *d, int i) { *d = 0; return 0; }
F(cuDeviceGetName, char *s, int n, int d) { strncpy(s, "stand-in", n); return 0; }
F(cuDeviceGetAttribute, int *v, int a, int d) { *v = a == 75 ? 8 : a == 76 ? 6 : a == 16 ? 82 : a == 106 ? 16 : a == 97 ? 100352 : a <= 2 ? 1024 : 0; return 0; }
F(cuCtxGetCurrent, void **c) { *c = (void *)1; return 0; }
F(cuDevicePrimaryCtxRetain, void **c, int d) { *c = (void *)1; return 0; }
F(cuMemGetInfo_v2, size_t *some, size_t *all) { *some = 24000ull << 20; *all = 24576ull << 20; return 0; }
F(cuMemAlloc_v2, void **p, size_t n) { return room(p, n); }
F(cuMemAllocAsync, void **p, size_t n, void *s) { return room(p, n); }
F(cuMemAllocManaged, void **p, size_t n, unsigned f) { return room(p, n); }
F(cuMemcpyHtoD_v2, void *a, void *b, size_t n) { copy(a, b, n); return 0; }
F(cuMemcpyDtoH_v2, void *a, void *b, size_t n) { copy(a, b, n); return 0; }
F(cuMemcpyDtoD_v2, void *a, void *b, size_t n) { copy(a, b, n); return 0; }
F(cuMemcpyHtoDAsync_v2, void *a, void *b, size_t n, void *s) { copy(a, b, n); return 0; }
F(cuMemcpyDtoHAsync_v2, void *a, void *b, size_t n, void *s) { copy(a, b, n); return 0; }
F(cuPointerGetAttribute, void *v, unsigned a, void *p) { *(int *)v = 2; return 0; }
F(cuModuleGetFunction, void **f, void *m, const char *name) { *f = strdup(name); return 0; }
F(cuModuleLoadDataEx, void **m, const char *text, unsigned n, unsigned *o, void **v) {
  char name[4096]; snprintf(name, sizeof name, "%s/%04d.ptx", getenv("CARD_CODE"), modules++);
  FILE *f = fopen(name, "w"); if (f) { fputs(text, f); fclose(f); } *m = (void *)(size_t)modules; return 0; }
F(cuFuncGetAttribute, int *v, int a, void *f) { *v = 1024; return 0; }
F(cuOccupancyMaxActiveBlocksPerMultiprocessor, int *v, void *f, int b, size_t s) { *v = 16; return 0; }
NOTHING(cuInit) NOTHING(cuDeviceGetDefaultMemPool) NOTHING(cuCtxCreate_v2) NOTHING(cuCtxSetCurrent) NOTHING(cuCtxSetLimit) NOTHING(cuStreamCreate) NOTHING(cuMemsetD8_v2) NOTHING(cuMemsetD32_v2)
NOTHING(cuMemFree_v2) NOTHING(cuMemFreeAsync) NOTHING(cuMemAdvise) NOTHING(cuMemPoolSetAttribute) NOTHING(cuLaunchKernel) NOTHING(cuFuncSetAttribute) NOTHING(cuStreamSynchronize) NOTHING(cuEventCreate)
NOTHING(cuEventDestroy) NOTHING(cuEventRecord) NOTHING(cuEventSynchronize) NOTHING(cuEventElapsedTime) NOTHING(cuImportExternalMemory) NOTHING(cuExternalMemoryGetMappedBuffer)
NOTHING(cuExternalMemoryGetMappedMipmappedArray) NOTHING(cuMipmappedArrayGetLevel) NOTHING(cuSurfObjectCreate) NOTHING(cuSignalExternalSemaphoresAsync) NOTHING(cuWaitExternalSemaphoresAsync)
NOTHING(cuImportExternalSemaphore)
'''
COUNTED = r"(?:rcp|div)\.[a-z.]*f(?:32|64)|atom\.add\.f(?:32|64)|fma\.rn\.f64|mul\.f64|add\.f64|cvt\.[a-z.]*f64\.f32|cvt\.[a-z.]*f32\.f64"


def make(what):
    """In a process of its own: lets Taichi compile the three kernels between points and grid of one engine, or the 1 / x of the diagnosis."""
    import numpy as np
    import taichi as ti
    import card_diagnosis as d
    import common
    init = ti.init
    ti.init = lambda **k: init(**{**k, "offline_cache": False, **({"log_level": ti.TRACE} if what.startswith("memory") else {})})
    eng = common.engine()
    if what.startswith("memory"):
        _, transfer, pool = what.split()
        eng.start("cuda", None, float(pool))
        sim = eng.Engine(eng.bed_from_packing(), touch_rule="local_gap", wall_touch_rule="local_gap", list_fraction=0.35, transfer=transfer)
        sim._p2g(20)
        print("points", sim.n_pts)
        return
    eng.start("cuda", None, 2.0)
    if what == "reciprocal":
        return d.reciprocals(eng, np.ones(8, np.float32))
    sim = d.variants(eng)[what]()
    sim._p2g(20)
    sim._grid_speeds(20, 0.0)
    sim._g2p(1.0)


def main():
    with tempfile.TemporaryDirectory() as t:
        (Path(t) / "driver.c").write_text(DRIVER)
        subprocess.run(["cc", "-shared", "-fPIC", "-w", "-o", f"{t}/libcuda.so", f"{t}/driver.c"], check=True)
        texts = {}
        for what, fast in [("as_it_is", 0), ("as_it_is", 1), ("double", 0), ("double", 1), ("reciprocal", 0), ("reciprocal", 1), ("true_quotient", 0), ("double_sums", 0), ("double_sums_true_quotient", 0), ("double_and_point_speeds", 0)]:
            out = Path(t) / f"{what}{fast}"
            out.mkdir()
            env = dict(os.environ, LD_LIBRARY_PATH=t, CARD_CODE=str(out), TI_FAST_MATH=str(fast), TI_SKIP_VERSION_CHECK="ON", PYTHONDONTWRITEBYTECODE="1")
            r = subprocess.run([sys.executable, str(Path(__file__).resolve()), what], env=env, capture_output=True, text=True)
            print(f"{what}, fast_math {'on' if fast else 'off'}" + ("" if r.returncode == 0 else f": {r.stderr[-300:]}"))
            for f in sorted(out.glob("*.ptx")):
                text = f.read_text()
                m = re.search(r"\.entry (_p2g|_grid_speeds|_g2p|turn_over)", text)
                if m:
                    print(f"  {m.group(1):13s}" + " · ".join(f"{n} {k}" for k, n in sorted(collections.Counter(re.findall(COUNTED, text)).items())))
                    texts[what, m.group(1), fast] = lines = text.splitlines()
                    if m.group(1) == "_grid_speeds":
                        at = next(i for i, q in enumerate(lines) if "\trcp." in q)
                        print("      momentum / mass:  " + "  ".join(re.sub(r"\s+", " ", q).strip() for q in lines[at:at + 4]))
        print("the text with fast_math off against the text with it on (the lines of momentum / mass are the same; other sums are taken in another order)")
        for what, kernel, fast in texts:
            if not fast and (what, kernel, 1) in texts:
                a, b = texts[what, kernel, 0], texts[what, kernel, 1]
                other = sum(q[:1] in "+-" and q[:3] not in ("+++", "---") for q in difflib.unified_diff(a, b, n=0, lineterm=""))
                print(f"  {what:12s}{kernel:13s}" + (f"the same, all {len(a)} lines" if a == b else f"{other} lines taken out or put in, of {len(a)}"))
        print("memory for the registered bed at 8 cells per SE")
        for transfer, pool in (("single", 9), ("double", 12)):                    # as blocks 2 and 2c ask for it
            out = Path(t) / f"memory_{transfer}"
            out.mkdir()
            env = dict(os.environ, LD_LIBRARY_PATH=t, CARD_CODE=str(out), TI_FAST_MATH="0", TI_SKIP_VERSION_CHECK="ON", PYTHONDONTWRITEBYTECODE="1")
            r = subprocess.run([sys.executable, str(Path(__file__).resolve()), f"memory {transfer} {pool}"], env=env, capture_output=True, text=True)
            asked, held = ([int(q) for q in re.findall(pattern, r.stdout + r.stderr)] for pattern in (r"ASKED (\d+)", r"[Aa]llocating data structure of size (\d+)"))
            print(f"  {transfer}: " + (f"asked for {sum(asked) / 2 ** 30:.2f} GiB, the largest piece {max(asked) / 2 ** 30:.2f}; its data structures take {sum(held) / 1e9:.2f} GB of that; "
                                       + " ".join(q for q in r.stdout.splitlines() if q.startswith("points")) if r.returncode == 0 else r.stderr[-300:]))


if __name__ == "__main__":
    make(sys.argv[1]) if len(sys.argv) > 1 else main()
