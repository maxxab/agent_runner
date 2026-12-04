"""Keep unittest from running imported TestCases more than once."""
from collections import Counter
import inspect
from pathlib import Path
import unittest


def case_keys(suite):
    for entry in suite:
        if isinstance(entry, unittest.TestSuite):
            yield from case_keys(entry)
        else:
            case_class = type(entry)
            yield (Path(inspect.getfile(case_class)).resolve(),
                   case_class.__qualname__, entry.id().rsplit('.', 1)[-1])


class DiscoveryTests(unittest.TestCase):
    def test_each_case_is_discovered_once(self):
        loader = unittest.TestLoader()
        suite = loader.discover(str(Path(__file__).resolve().parent))
        self.assertFalse(loader.errors, '\n'.join(loader.errors))
        duplicates = [f'{path.name}:{cls}.{method} ({count} times)'
                      for (path, cls, method), count in Counter(case_keys(suite)).items()
                      if count > 1]
        self.assertFalse(duplicates, '\n'.join(duplicates))
