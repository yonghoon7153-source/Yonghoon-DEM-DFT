"""python run_part.py <repo> <k> <n>  - every n-th light test of the coating r3 suite, starting with the k-th."""
import os, sys, time, unittest


def flat(s):
    for t in s:
        if isinstance(t, unittest.TestSuite):
            yield from flat(t)
        else:
            yield t


def main():
    repo, k, n = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    os.chdir(repo)
    sys.path.insert(0, repo)
    tests = list(flat(unittest.defaultTestLoader.loadTestsFromName("scripts.test_coating_mpm_stage3b0_r3")))
    part = [t for i, t in enumerate(tests) if i % n == k]
    t0 = time.time()
    r = unittest.TextTestRunner(verbosity=0, stream=sys.stderr).run(unittest.TestSuite(part))
    import numpy
    print(f"PART {k}/{n} python {sys.version.split()[0]} numpy {numpy.__version__} listed {len(tests)} run {r.testsRun} fail {len(r.failures)} error {len(r.errors)} skip {len(r.skipped)} {time.time()-t0:.0f}s")
    for t, _ in r.failures + r.errors:
        print("BAD", t.id())


if __name__ == "__main__":      # the pool's children import this file again (forkserver / spawn, Python 3.14)
    main()
