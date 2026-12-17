"""Deprecated British spellings (phitskit <= 0.11.0) kept as aliases of the American names.

phitskit uses American spelling from 0.12.0 (``tumor``, ``center``, ``color``). The old names
still work for a while and emit a :class:`DeprecationWarning`.
"""
from __future__ import annotations

import functools
import warnings


def _warn(old, new, stacklevel=3):
    warnings.warn(f"'{old}' is deprecated, use '{new}' (phitskit uses American spelling "
                  "since 0.12.0)", DeprecationWarning, stacklevel=stacklevel)


def renamed_kwargs(**old_to_new):
    """Accept old keyword names (``tumour=``) for the new ones (``tumor=``), with a warning."""
    def deco(func):
        @functools.wraps(func)
        def wrapper(*args, **kw):
            for old, new in old_to_new.items():
                if old in kw:
                    if new in kw:
                        raise TypeError(f"{func.__name__}() got both '{old}' and '{new}'")
                    _warn(f"{old}=", f"{new}=")
                    kw[new] = kw.pop(old)
            return func(*args, **kw)
        return wrapper
    return deco


def renamed_attribute(new: str, old: str):
    """A property ``old`` that reads (and, where allowed, writes) the attribute ``new``."""
    def fget(self):
        _warn(old, new)
        return getattr(self, new)

    def fset(self, value):
        _warn(old, new)
        object.__setattr__(self, new, value)

    return property(fget, fset, doc=f"Deprecated alias of ``{new}``.")


def deprecate_fields(cls, **old_to_new):
    """Give a (data)class the old field names as constructor keywords and attributes."""
    cls.__init__ = renamed_kwargs(**old_to_new)(cls.__init__)
    for old, new in old_to_new.items():
        setattr(cls, old, renamed_attribute(new, old))
    return cls


def deprecated_class(new_cls, old_name: str):
    """A subclass under the old name that warns when it is created."""
    def __init__(self, *args, **kw):
        _warn(old_name, new_cls.__name__)
        new_cls.__init__(self, *args, **kw)

    return type(old_name, (new_cls,), {"__init__": __init__, "__doc__":
                                       f"Deprecated alias of :class:`{new_cls.__name__}`.",
                                       "__module__": new_cls.__module__})
