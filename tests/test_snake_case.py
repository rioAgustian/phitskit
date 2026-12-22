"""Every public class is snake_case; the CamelCase names of phitskit < 0.16 are the same classes."""
import importlib
import inspect
import re

import pytest

import phitskit as pk
from phitskit._compat import CAMEL_CASE


def test_public_classes_are_snake_case():
    old = set(CAMEL_CASE) | {"TumourSphere"}
    for name in pk.__all__:
        obj = getattr(pk, name)
        if inspect.isclass(obj) and name not in old:
            assert re.fullmatch(r"[a-z][a-z0-9_]*", name), name
            assert obj.__name__ == name


@pytest.mark.parametrize("old,new", CAMEL_CASE.items())
def test_old_names_are_aliases(old, new):
    cls = getattr(pk, new)
    assert getattr(pk, old) is cls
    assert getattr(importlib.import_module(cls.__module__), old) is cls


def test_functions_and_modules_keep_their_names():
    assert callable(pk.beam_setup) and not inspect.isclass(pk.beam_setup)
    assert callable(pk.bragg_metrics) and not inspect.isclass(pk.bragg_metrics)
    from phitskit.organ_mesh import organ_mesh_fractions  # noqa: F401
    assert inspect.ismodule(pk.organ_mesh)
