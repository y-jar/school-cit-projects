"""conftest.py - make the project root importable for pytest.

Jar
CIT 244: Python II, week 10

BUILD ROLE: keep tests runnable from the wk10 root without installing the
package. No production code imports this file.
DELIVER ROLE: part of the reproduction evidence for the pytest command.
"""

# version: 0.1

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
