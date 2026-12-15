"""Run four cross-platform controls and expose only platform-neutral test metadata."""
import json
import platform
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, "scripts")
import test_suyoung_3d_wave1h as t
import suyoung_3d_wave1h as w

sys.stdout.reconfigure(newline="\n")
suite = unittest.TestSuite()
for cls in (t.TestRegistryAndProducerCLI, t.TestTau2WrapperCpuSmall, t.TestCli):
    for case in unittest.defaultTestLoader.loadTestsFromTestCase(cls):
        if case._testMethodName[5:7] in ("01", "02", "06", "17"):
            suite.addTest(case)
results = unittest.TestResult()
suite.run(results)
print(json.dumps(dict(platform=sys.platform, python=platform.python_version(), numpy=np.__version__,
                      posix_root_is_absolute=Path("/abs/out").is_absolute(), resource_available=w.resource is not None,
                      tests=results.testsRun, failures=[case._testMethodName for case,_ in results.failures],
                      errors=[case._testMethodName for case,_ in results.errors]), sort_keys=True))
