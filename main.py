import os

# The harness mounts the case at /input and /output in a container, and passes
# the same mounts as MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR on the process
# driver (grader/sandbox/types.ts containerMountEnv). Read the variables with
# the container paths as fallback so the entry works under either driver.
IN_DIR = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    names = os.listdir(IN_DIR)
    in_path = os.path.join(IN_DIR, names[0])
    with open(in_path, "rb") as f:
        data = f.read()
    toks = data.split()
    n = int(toks[0])
    if n == 1:
        ans = 0
    else:
        m = int(toks[1])
        if m < n - 1:
            ans = -1
        else:
            # Pack each edge into one int: weight in the high bits, then u, then v.
            # Sorting ints beats sorting tuples, and the pack/unpack is exact:
            # weights are < 2**62, vertices < 2**bits.
            bits = (n - 1).bit_length()
            if bits < 1:
                bits = 1
            shift = 2 * bits
            mask = (1 << bits) - 1
            it = iter(toks)
            next(it)
            next(it)
            keys = [(int(c) << shift) | (int(a) << bits) | int(b)
                    for a, b, c in zip(it, it, it)]
            keys.sort()
            parent = list(range(n))
            size = [1] * n
            par = parent
            sz = size
            total = 0
            taken = 0
            need = n - 1
            for k in keys:
                w = k >> shift
                u = (k >> bits) & mask
                v = k & mask
                a = u
                while par[a] != a:
                    par[a] = par[par[a]]
                    a = par[a]
                b = v
                while par[b] != b:
                    par[b] = par[par[b]]
                    b = par[b]
                if a != b:
                    if sz[a] < sz[b]:
                        a, b = b, a
                    par[b] = a
                    sz[a] += sz[b]
                    total += w
                    taken += 1
                    if taken == need:
                        break
            ans = total if taken == need else -1
    stem = os.path.splitext(names[0])[0]
    with open(os.path.join(OUT_DIR, stem + ".out"), "w") as f:
        f.write(str(ans))
        f.write("\n")


main()
