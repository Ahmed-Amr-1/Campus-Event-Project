import sys
from pathlib import Path
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import test_signup

suite = unittest.defaultTestLoader.discover(str(Path(__file__).parent), pattern="test_*.py")
for name in dir(test_signup):
    if name.startswith("test_"):
        suite.addTest(unittest.FunctionTestCase(getattr(test_signup,name)))
if not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful():
    raise SystemExit(1)
