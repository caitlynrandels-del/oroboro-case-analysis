"""Binary + condense analysis (REPRESENTATIONAL TRANSFORM, NOT EVIDENCE). See ling.py for the exact rules."""
import re, random, json, os, numpy as np
import ling
def reference_prose():
    wiki = open("/workspace/ramsey/wiki.txt").read(); a = wiki.index("> Mr. Ramsey, Listen carefully!"); b = wiki.index("S.B.T.C", a) + 7
    wiki2 = wiki[:a] + wiki[b:]; wolf = open("/workspace/ramsey/wolf.txt").read()
    clean = lambda t: re.sub(r"\[\d+\]|\s+", " ", re.sub(r"[#>*_`]", "", t)).strip()
    return dict(wikipedia_prose=clean(wiki2), court_order_prose=clean(wolf))
def ramsey_note(case, seed=20261128):
    note = case.note_text; whole = ling.stats(note); refs = reference_prose(); rng = random.Random(seed); L = len(note)
    ref_stats = {}
    for k, t in refs.items():
        rows = []
        for _ in range(12):
            a = rng.randrange(0, len(t) - L); rows.append(ling.stats(t[a:a + L]))
        ref_stats[k] = {m: (float(np.mean([r[m] for r in rows])), float(np.std([r[m] for r in rows])), float(np.min([r[m] for r in rows])), float(np.max([r[m] for r in rows]))) for m in ("rho_R", "rho_Z", "LZn", "case_rate", "ones")}
    null = ling.shuffle_null(note, seed, 40)
    nz = {m: (whole[m] - null[:, k].mean()) / null[:, k].std() for k, m in ((0, "LZn"), (1, "rho_Z"))}
    # shuffle null for case-plane transitions
    ch = list(note); cr = []
    for _ in range(300):
        rng.shuffle(ch); s = "".join(ch); cs_ = [(ord(x) >> 5) & 1 for x in s]; cr.append(sum(cs_[j] != cs_[j + 1] for j in range(len(cs_) - 1)) / (len(cs_) - 1))
    case_z = (whole["case_rate"] - np.mean(cr)) / np.std(cr)
    sl = ling.sliding(note, 120, 60); sl_ref = {k: [ling.stats(t[a:a + 120])["rho_Z"] for a in range(0, 120 * 60, 120 * 3)][:60] for k, t in refs.items()}
    sents = [dict(id=f"N.{j + 1:02d}", text=s, **{k: v for k, v in ling.stats(s).items() if k in ("chars", "bits", "rho_R", "rho_Z", "LZn", "case_rate")}) for j, s in enumerate(case.note_sentences)]
    # bit-planes of the whole note
    b = ling.to_bits(note); n = len(note.encode()); planes = []
    for k in range(8):
        seq = "".join(b[8 * j + k] for j in range(n)); planes.append(dict(plane=k, ones=seq.count("1") / n, runs=len(ling.runs(seq)), rho_R=ling.rle_len(seq) / n))
    # repeated word 3-grams (non-binary cross-check)
    words = re.findall(r"[A-Za-z']+", note.lower()); tri = {}
    for i in range(len(words) - 2): tri.setdefault(" ".join(words[i:i + 3]), 0); tri[" ".join(words[i:i + 3])] += 1
    rep = sorted([(k, v) for k, v in tri.items() if v > 1], key=lambda x: -x[1])[:8]
    low = sorted(sl, key=lambda r: r[2])[:4]
    # NCD between note sentences: nearest pairs
    sn = case.note_sentences; pairs = []
    for i in range(len(sn)):
        for j in range(i + 1, len(sn)):
            if len(sn[i]) > 25 and len(sn[j]) > 25: pairs.append((ling.ncd(sn[i], sn[j]), i + 1, j + 1))
    pairs.sort()
    return dict(whole=whole, refs=ref_stats, shuffle_null=dict(LZn=(float(null[:, 0].mean()), float(null[:, 0].std())), rho_Z=(float(null[:, 1].mean()), float(null[:, 1].std())), case_rate=(float(np.mean(cr)), float(np.std(cr)))),
                z=dict(nz, case_rate=float(case_z)), windows=[dict(a=r[0], text=r[1], rho_Z=r[2], LZn=r[3], case_rate=r[4]) for r in sl], sentences=sents, planes=planes, repeated_3grams=rep,
                lowest_windows=[dict(a=r[0], text=r[1], rho_Z=r[2]) for r in low], ncd_pairs=[dict(ncd=p[0], i=p[1], j=p[2]) for p in pairs[:6]], note_len=len(note))
def peterson_quotes(case, co=None, ids=None):
    groups = {}
    for i, t in zip(case.ids, case.text):
        if t: groups.setdefault(case.node[i]["role"] if "role" in case.node[i] else "?", []).append((i, t))
    out = {}
    for g, lst in groups.items():
        txt = " ".join(t for _, t in lst); s = ling.stats(txt); out[g] = dict(n=len(lst), chars=s["chars"], rho_Z=s["rho_Z"], LZn=s["LZn"], case_rate=s["case_rate"], rho_R=s["rho_R"])
    # per-quote stats and NCD matrix
    qi = [(i, t) for i, t in zip(case.ids, case.text) if t]; per = {i: ling.stats(t) for i, t in qi}
    M = np.zeros((len(qi), len(qi)))
    for a in range(len(qi)):
        for b in range(a + 1, len(qi)): M[a, b] = M[b, a] = ling.ncd(qi[a][1], qi[b][1])
    return dict(groups=out, per=per, ncd=M, qids=[i for i, _ in qi], qtexts=[t for _, t in qi])
