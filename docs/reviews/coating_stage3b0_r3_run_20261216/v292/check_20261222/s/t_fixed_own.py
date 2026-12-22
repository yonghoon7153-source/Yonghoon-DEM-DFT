"""The change's own runner tests with the runner copy that has the two small fixes.  argv: test number prefixes"""
from c291 import *
import unittest
T.RUNNER = C / "runner_fixed.sh"
want = sys.argv[1:]; suite = unittest.TestSuite()
for name, cls in vars(T).items():
    if isinstance(cls, type) and issubclass(cls, unittest.TestCase):
        for m in dir(cls):
            if any(m.startswith(f"test_{w}_") for w in want): suite.addTest(cls(m))
r = unittest.TextTestRunner(verbosity=1).run(suite); print("runner:", T.RUNNER.name, "tests", r.testsRun, "failures", len(r.failures), "errors", len(r.errors)); sys.exit(not r.wasSuccessful())
