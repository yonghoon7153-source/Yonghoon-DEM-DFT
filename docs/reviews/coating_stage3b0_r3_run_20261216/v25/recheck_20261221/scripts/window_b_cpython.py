"""Recheck 12-21: can a real signal land between a Python callee's return and the next attribute store in the caller
(the core tracker's window (b): `out = real(...)` / `tr.returned = True`)?  A SIGALRM handler raises; ITIMER_REAL fires
at random sub-20-microsecond delays while a wrapper of the same shape is called in a loop.  Counts where the exception
surfaced.  Run only inside `unshare -pf --mount-proc` (the timer signals this process only; no kill)."""
import random, signal, sys


class Sig(BaseException):
    pass


def handler(s, f):
    raise Sig()


class Tr:
    __slots__ = ("returned", "k")


def leaf(n):
    s = 0
    for i in range(n):
        s += i
    return s


def core(tr, n):
    tr.k = 1
    x = 0
    for i in range(n):
        x += i * i
    tr.k = 2
    return leaf(20)


def wrapper(tr, n):
    tr.returned = False
    tr.k = 0
    out = core(tr, n)
    tr.returned = True
    return out


def wrapper_ex(tr, n):
    """The core tracker's shape: a star-args call (CALL_FUNCTION_EX), then the attribute store."""
    args, kwargs = (tr, n), {}
    tr.returned = False
    tr.k = 0
    out = core(*args, **kwargs)
    tr.returned = True
    return out


def main(n_trials, seed, shape):
    fn = wrapper_ex if shape == 'ex' else wrapper
    random.seed(seed)
    signal.signal(signal.SIGALRM, handler)
    counts = {}
    for _ in range(n_trials):
        tr = Tr()
        tr.returned, tr.k = False, 0
        try:
            signal.setitimer(signal.ITIMER_REAL, random.uniform(1e-6, 2e-5))
            while True:
                fn(tr, 40)
        except Sig as e:
            tb, frames = e.__traceback__, []
            while tb is not None:
                frames.append((tb.tb_frame.f_code.co_name, tb.tb_lineno))
                tb = tb.tb_next
            if frames and frames[-1][0] == "handler":
                frames.pop()
            inner = frames[-1]
            if inner[0] in ("wrapper", "wrapper_ex") and tr.k == 2 and not tr.returned:
                key = "WINDOW_B (callee returned, mark not set)"
            elif inner[0] in ("wrapper", "wrapper_ex"):
                key = f"wrapper other (k={tr.k}, returned={tr.returned})"
            else:
                key = f"inside {inner[0]}"
            counts[key] = counts.get(key, 0) + 1
    signal.setitimer(signal.ITIMER_REAL, 0)
    print(sys.version.split()[0], shape, n_trials, sorted(counts.items()))


main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else 'plain')
