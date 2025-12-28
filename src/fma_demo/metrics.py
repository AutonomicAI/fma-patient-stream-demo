
import time

def timed(fn, *args):
    t0 = time.time()
    out = fn(*args)
    return out, time.time() - t0
