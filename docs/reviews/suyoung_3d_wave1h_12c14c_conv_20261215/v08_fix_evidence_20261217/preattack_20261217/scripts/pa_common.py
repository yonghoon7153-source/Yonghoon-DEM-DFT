"""Pre-attack helpers (independent; run with cwd = a copy tree root).  Synthetic fixtures only (test helpers)."""
import io, json, sys, traceback
from contextlib import redirect_stdout, redirect_stderr
from copy import deepcopy
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, "scripts")
import numpy as np
import suyoung_3d_wave1h as h
import suyoung_3d_wave1g as g
import test_suyoung_3d_wave1h as t

CALLS: list = []


class TextCount(str):           # Codex shape: a text whose class attribute says int
    __class__ = int


class ReadCount(TextCount):
    def __int__(self):
        CALLS.append("int")
        return int(Decimal(str.__str__(self)))

    def __float__(self):
        CALLS.append("float")
        return float(str.__str__(self))


class TextMap(str):             # a text whose class attribute says dict
    __class__ = dict


class Record(TextMap):          # ... with the mapping methods of a body dict
    body: dict = {}

    def get(self, k, *a):
        CALLS.append("get")
        return self.body.get(k, *a)

    def __getitem__(self, k):
        CALLS.append("getitem")
        return self.body[k]

    def __contains__(self, k):
        CALLS.append("contains")
        return k in self.body

    def items(self):
        CALLS.append("items")
        return self.body.items()

    def keys(self):
        CALLS.append("keys")
        return self.body.keys()

    def values(self):
        CALLS.append("values")
        return self.body.values()

    def __iter__(self):
        CALLS.append("iter")
        return iter(self.body)

    def __len__(self):
        CALLS.append("len")
        return len(self.body)


def record(body, text="carrier"):
    r = Record(text)
    r.body = body
    return r


class SpyMap(str):              # __class__ as a counting property
    @property
    def __class__(self):
        CALLS.append("class")
        return dict


class Spy(str):                 # every attribute lookup counted
    def __getattribute__(self, n):
        CALLS.append("ga:" + n)
        return str.__getattribute__(self, n)


class KeyText(str):             # a key whose hash / eq are its own
    def __hash__(self):
        CALLS.append("hash")
        return str.__hash__(self)

    def __eq__(self, o):
        CALLS.append("eq")
        return str.__eq__(self, o)

    def __ne__(self, o):
        CALLS.append("ne")
        return str.__ne__(self, o)


class FmtText(str):             # its own str / format / repr give another text
    def __str__(self):
        CALLS.append("str")
        return "OTHER"

    def __format__(self, spec):
        CALLS.append("format")
        return "OTHER"

    def __repr__(self):
        CALLS.append("repr")
        return "'OTHER'"


class NoBaseMeta(type):          # a metaclass whose mro() leaves the builtin base out
    def mro(cls):
        return [cls, object]


class MroText(str, metaclass=NoBaseMeta):
    pass


class MroDict(dict, metaclass=NoBaseMeta):
    pass


class DictSub(dict):
    def get(self, k, d=None):
        CALLS.append("dget")
        return dict.get(self, k, d)

    def __getitem__(self, k):
        CALLS.append("dgetitem")
        return dict.__getitem__(self, k)


class ListSub(list):
    def __iter__(self):
        CALLS.append("liter")
        return list.__iter__(self)


class Root:                      # no dict at all; __class__ a counting property
    @property
    def __class__(self):
        CALLS.append("class")
        return dict


class GA:                        # every attribute lookup counted (no dict)
    def __getattribute__(self, n):
        CALLS.append("ga:" + n)
        return object.__getattribute__(self, n)


def log(name, **kw):
    print(json.dumps(dict(case=name, **kw), sort_keys=True, default=repr), flush=True)


def capture():
    """Run the CLI once on the official synthetic fixture; return the evaluate (args, kw) and the binding calls."""
    import tempfile
    root = Path(tempfile.mkdtemp(prefix="pa_", dir="/tmp/claude-0/s/185331330936/scratchpad/w1h_v08_preattack_out/tmp"))
    av, pins, paths = t._cli_full_setup(h, root)
    p1 = patch.object(h, "WAVE1H_REUSE_12C", pins)
    p2 = patch.object(g, "probe_live_ram_budget", return_value=t.RAM)
    p1.start(); p2.start()
    with patch.object(h, "evaluate_w1h_refine_12c_14c", wraps=h.evaluate_w1h_refine_12c_14c) as ev, \
         patch.object(h, "check_reuse_binding_w1h", wraps=h.check_reuse_binding_w1h) as bd, \
         redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        rc = h.main(av)
    assert rc == 0, rc
    args, kw = ev.call_args
    bcalls = [(a, k) for a, k in bd.call_args_list]
    return root, av, pins, paths, args, kw, bcalls


def frames(ex):
    return [(Path(f.filename).name, f.lineno, f.name) for f in traceback.extract_tb(ex.__traceback__) if "suyoung" in f.filename]


def summary(y, sink):
    return dict(m=y["mechanical_verdict"], t=y["transport_verdict"], both=y["both_go"], scope=y.get("check_scope"),
                withheld=y.get("numbers_withheld"), tech=y["tech_reasons"],
                unload=sink.get("unload_fv_status"), completion=sink.get("completion_class"),
                detail_tech=sink.get("tech_reasons"),
                published_delta=(y.get("seeds", {}).get("s101", {}).get("d_phi_deformed_j_load") is not None))


def run_eval(name, args, kw, **extra):
    CALLS.clear()
    sink = {}
    try:
        y = h.evaluate_w1h_refine_12c_14c(*args, **dict(kw, detail_sink=sink))
        s = summary(y, sink)
        log(name, calls=list(CALLS), **s, **extra)
        return y, sink
    except Exception as ex:  # noqa: BLE001
        log(name, exception=type(ex).__name__, msg=str(ex)[:160], calls=list(CALLS), frames=frames(ex), **extra)
        return None, None


def run_binding(name, a, k, **extra):
    CALLS.clear()
    try:
        r = h.check_reuse_binding_w1h(*a, **k)
        log(name, status=r["status"], reasons=r["reasons"], calls=list(CALLS), **extra)
        return r
    except Exception as ex:  # noqa: BLE001
        log(name, exception=type(ex).__name__, msg=str(ex)[:160], calls=list(CALLS), frames=frames(ex), **extra)
        return None
