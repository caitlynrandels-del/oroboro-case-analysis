"""Linguistic -> math by BINARY + CONDENSE. REPRESENTATIONAL TRANSFORM, NOT EVIDENCE.
Exact rules (all deterministic):
  B  : text -> UTF-8 bytes -> 8 bits per byte, MSB first  (bit-string B, |B| = 8 * bytes)
  R  : run-length condense: split B into maximal runs of equal bits; code = 1 bit (value of first bit) + sum over runs of Elias-gamma length
       (2*floor(log2 n)+1 bits for a run of n).  rho_R = |R| / |B|.
  Z  : DEFLATE condense: pack B back into bytes (identical to the text bytes), zlib level 9;  rho_Z = 8*len(zlib) / |B|.
  LZ : Lempel-Ziv (1976) phrase count c(B) by the Kaspar-Schuster algorithm; normalised  LZn = c * log2(|B|) / |B|.
  P_k: bit-plane k (k = 0 MSB ... 7 LSB) = the length-n sequence of bit k across characters. Plane 2 (0x20) is the letter-case/space flag
       for ASCII letters (0 = upper-case letter, 1 = lower-case/space/digit); its transition rate counts case changes.
  NCD(x,y) = (Z(xy) - min(Z(x),Z(y))) / max(Z(x),Z(y)), Z in bytes (Cilibrasi-Vitanyi normalised compression distance).
These measure surface repetition and formatting structure of the character string. They do not measure meaning, authorship or intent."""
import zlib, math, random
import numpy as np
def to_bits(text): return "".join(f"{b:08b}" for b in text.encode("utf-8"))
def pack(bits):
    bits += "0" * (-len(bits) % 8); return bytes(int(bits[i:i + 8], 2) for i in range(0, len(bits), 8))
def runs(bits):
    out = []; cur = bits[0]; n = 0
    for b in bits:
        if b == cur: n += 1
        else: out.append(n); cur = b; n = 1
    out.append(n); return out
def gamma_len(n): return 2 * int(math.floor(math.log2(n))) + 1
def rle_len(bits): return 1 + sum(gamma_len(n) for n in runs(bits))
def zlen(text): return len(zlib.compress(text.encode("utf-8"), 9))
def lz76(s):
    n = len(s); i, k, l = 0, 1, 1; k_max = 1; c = 1
    while True:
        if s[i + k - 1] == s[l + k - 1]:
            k += 1
            if l + k > n: c += 1; break
        else:
            k_max = max(k, k_max); i += 1
            if i == l:
                c += 1; l += k_max
                if l + 1 > n: break
                i = 0; k = 1; k_max = 1
            else: k = 1
    return c
def stats(text):
    b = to_bits(text); n = len(b)
    r = rle_len(b); z = 8 * zlen(text); c = lz76(b)
    case = [int(b[8 * j + 2]) for j in range(len(text.encode("utf-8")))]
    trans = sum(case[j] != case[j + 1] for j in range(len(case) - 1))
    return dict(chars=len(text), bits=n, ones=b.count("1") / n, runs=len(runs(b)), rho_R=r / n, rho_Z=z / n, LZ=c, LZn=c * math.log2(n) / n,
                case_transitions=trans, case_rate=trans / max(1, len(case) - 1))
def ncd(x, y):
    zx, zy, zxy = zlen(x), zlen(y), zlen(x + " " + y); return (zxy - min(zx, zy)) / max(zx, zy)
def shuffle_null(text, seed, n=200):
    rng = random.Random(seed); ch = list(text); out = []
    for _ in range(n):
        rng.shuffle(ch); s = "".join(ch); out.append((lz76(to_bits(s)) * math.log2(8 * len(s.encode())) / (8 * len(s.encode())), 8 * zlen(s) / (8 * len(s.encode()))))
    return np.array(out)
def sliding(text, win_chars=64, step=32):
    rows = []
    for a in range(0, max(1, len(text) - win_chars + 1), step):
        seg = text[a:a + win_chars]; s = stats(seg); rows.append((a, seg, s["rho_Z"], s["LZn"], s["case_rate"]))
    return rows
