import os
from math import gcd

# small primes by a tiny sieve
_lim = 1000
_sieve = bytearray(b"\x01") * _lim
_sieve[0:2] = b"\x00\x00"
for _i in range(2, 32):
    if _sieve[_i]:
        _sieve[_i*_i:_lim:_i] = b"\x00" * ((_lim - 1 - _i*_i)//_i + 1)
SMALL = [i for i in range(_lim) if _sieve[i]]

def is_prime(n):
    # caller has already stripped every prime factor below 1000
    if n < 2:
        return False
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    # deterministic for n < 2^64
    for a in (2, 325, 9375, 28178, 450775, 9780504, 1795265022):
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True

def rho(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        m = 128
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1

def sigma(n):
    if n == 1:
        return 1
    fac = {}
    stack = [n]
    while stack:
        x = stack.pop()
        if x == 1:
            continue
        # strip small factors first; cheap and helps smooth inputs a lot
        for p in SMALL:
            if p * p > x:
                break
            if x % p == 0:
                e = 0
                while x % p == 0:
                    x //= p
                    e += 1
                fac[p] = fac.get(p, 0) + e
                if x == 1:
                    break
        if x == 1:
            continue
        if is_prime(x):
            fac[x] = fac.get(x, 0) + 1
        else:
            d = rho(x)
            stack.append(d)
            stack.append(x // d)
    out = 1
    for p, e in fac.items():
        out *= (pow(p, e + 1) - 1) // (p - 1)
    return out

def main():
    inp = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(inp)[0]
    with open(os.path.join(inp, name), "rb") as f:
        data = f.read().split()
    nums = list(map(int, data[1:1 + int(data[0])])) if data else []
    cache = {}
    lines = []
    for n in nums:
        v = cache.get(n)
        if v is None:
            v = sigma(n)
            cache[n] = v
        lines.append(str(v))
    os.makedirs(outd, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(outd, out_name), "w") as f:
        f.write("\n".join(lines) + ("\n" if lines else ""))

main()
