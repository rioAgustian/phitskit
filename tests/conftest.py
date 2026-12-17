"""Shared test set-up."""
import os
import sys

import pytest


@pytest.fixture(autouse=True)
def _fake_phits_uses_this_python(monkeypatch):
    """The fake PHITS (tests/fake_phits/bin/phits.sh) starts with ``#!/usr/bin/env python3``.
    Put the interpreter running the tests first on PATH, so the fake finds numpy even when
    the ``python3`` on PATH is another installation (a venv, conda, a system Python)."""
    monkeypatch.setenv("PATH", os.path.dirname(sys.executable) + os.pathsep + os.environ.get("PATH", ""))
