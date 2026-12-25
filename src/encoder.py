"""T3, T4: a small neural encoder. It learns on tablets torn by the computer that two parts belong together (van den Oord and others 2018, InfoNCE).

Usage: encoder.py all | surviving [steps]  ->  work/encoder-<text>.npz
  all        signs as they stand in the snapshot, with the signs that editors restored
  surviving  restored signs are blanked, in training and in search
Needs PyTorch (requirements-encoder.txt). About 20 minutes on a laptop graphics card, hours without one. Fragments of the held-out half with a known join
are never used for training."""

import collections, json, math, pickle, random, sys, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as fn
from common import WORK, load, sign_lines

SEED, STEPS, BATCH, LONG = 1, 2400, 256, 192
DEV = "mps" if torch.backends.mps.is_available() else "cuda" if torch.cuda.is_available() else "cpu"


def texts(which):
    F = load()
    if which == "all":
        return {i: sign_lines(F[i]) for i in sorted(F)}
    P = pickle.load(open(WORK / "parse.pkl", "rb"))
    line = lambda x: [g if st < 2 else "X" for r, s, st, *_ in x["toks"] if r != "..." for g in s or ()]
    return {i: [l for l in (line(x) for x in P[i] if "toks" in x) if l] for i in sorted(F)}


size = lambda lines: sum(g != "X" for l in lines for g in l)


def tear(d, rng):
    """A break across, along or at a corner; then each part crumbles at random."""

    def crumble(p):
        if len(p) > 4 and rng.random() < 0.7:
            w = rng.randrange(3, len(p) + 1)
            s = rng.randrange(0, len(p) - w + 1)
            p = p[s : s + w]
        if rng.random() < 0.5:
            q = rng.uniform(0, 0.4)
            r = rng.random() < 0.5
            p = [(l[round(len(l) * q) :] if r else l[: len(l) - round(len(l) * q)]) for l in p]
        return p

    for _ in range(8):
        m, n = rng.random(), len(d)
        if m < 0.4 and n >= 6:
            c = rng.randrange(2, n - 2)
            gap = rng.choice((0, 0, 1, 2, 4))
            a, b = d[:c], d[c + gap :]
        elif m < 0.8:
            x, slope = rng.uniform(0.25, 0.75), rng.uniform(-0.02, 0.02)
            a, b = [], []
            for k, l in enumerate(d):
                c = round(len(l) * min(0.95, max(0.05, x + slope * k + rng.uniform(-0.08, 0.08))))
                a.append(l[:c])
                b.append(l[c:])
        else:
            c, w = rng.randrange(0, n), rng.randrange(3, 25)
            a, b = d[c : c + w], d[:c] + d[c + w :]
        a, b = crumble(a), crumble(b)
        if size(a) >= 6 and size(b) >= 6:
            return (a, b) if rng.random() < 0.5 else (b, a)


class Encoder(nn.Module):
    def __init__(s, words, d=320, heads=5, layers=4):
        super().__init__()
        s.e, s.p = nn.Embedding(words, d, padding_idx=0), nn.Embedding(LONG + 1, d)
        layer = nn.TransformerEncoderLayer(d, heads, d * 3, 0.1, "gelu", batch_first=True, norm_first=True)
        s.t = nn.TransformerEncoder(layer, layers, enable_nested_tensor=False)
        s.o = nn.Linear(d, 256)

    def forward(s, x):
        m = x == 0
        y = s.t(s.e(x) + s.p(torch.arange(x.shape[1], device=x.device)), src_key_padding_mask=m)
        y = y.masked_fill(m[..., None], 0).sum(1) / (~m).sum(1, keepdim=True)
        return fn.normalize(s.o(y), dim=-1)


def pad(xs):
    n = -(-max(map(len, xs)) // 32) * 32
    return torch.tensor([x + [0] * (n - len(x)) for x in xs], device=DEV)


def heldout():
    """Fragments tied to a pair of the held-out half."""
    P = json.load(open(WORK / "pairs.json"))
    par = {}

    def find(x):
        par.setdefault(x, x)
        while par[x] != x:
            x = par[x]
        return x

    for a, b in P["all_known"]:
        par[find(a)] = find(b)
    roots = {find(p["a"]) for p in P["pairs"] if p["split"] == "test"}
    return {x for x in par if find(x) in roots}


def main(which, steps):
    torch.manual_seed(SEED)
    rng, t0 = random.Random(SEED), time.time()
    docs = texts(which)
    ids = list(docs)
    n = collections.Counter(g for d in docs.values() for l in d for g in l)
    voc = {g: k + 4 for k, g in enumerate(sorted(g for g, c in n.items() if c >= 3))}  # 0 padding, 1 rare sign, 2 end of line, 3 start
    held = heldout()
    train = [i for i in ids if size(docs[i]) >= 40 and i not in held]

    def code(lines):
        out = [3]
        for l in lines:
            out += [voc.get(g, 1) for g in l if g != "X"] + [2]
        if len(out) > LONG:
            s = rng.randrange(1, len(out) - LONG + 2)
            out = [3] + out[s : s + LONG - 1]
        return out

    net = Encoder(len(voc) + 4).to(DEV)
    tau = nn.Parameter(torch.tensor(math.log(1 / 0.07), device=DEV))
    opt = torch.optim.AdamW([*net.parameters(), tau], 5e-4, weight_decay=0.05)
    lr = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1, s / 200) * 0.5 * (1 + math.cos(math.pi * s / steps)))
    print(which, "text;", len(train), "tablets to learn from,", len(voc), "signs, on", DEV, flush=True)
    net.train()
    for s in range(steps):
        pr = [t for t in (tear(docs[i], rng) for i in rng.sample(train, BATCH)) if t]
        a, b = net(pad([code(x) for x, _ in pr])), net(pad([code(y) for _, y in pr]))
        z = a @ b.T * tau.exp().clamp(max=100)
        y = torch.arange(len(pr), device=DEV)
        loss = (fn.cross_entropy(z, y) + fn.cross_entropy(z.T, y)) / 2
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(net.parameters(), 1.0)
        opt.step()
        lr.step()
        if s % 300 == 0 or s == steps - 1:
            print(f"  step {s}, loss {loss.item():.3f}, {time.time() - t0:.0f} s", flush=True)
    net.eval()
    W, own = [], []  # long tablets are read in several windows; the best window counts
    for k, i in enumerate(ids):
        x = [voc.get(g, 1) if g != "\n" else 2 for l in docs[i] for g in [*(g for g in l if g != "X"), "\n"]]
        for st in range(0, max(1, len(x) - 32), LONG - 64):
            W.append([3] + x[st : st + LONG - 1])
            own.append(k)
    o, out = np.argsort([len(w) for w in W]), np.zeros((len(W), 256), "f4")
    with torch.no_grad():
        for c in range(0, len(o), 512):
            j = o[c : c + 512]
            out[j] = net(pad([W[q] for q in j])).cpu().numpy()
    np.savez(WORK / f"encoder-{which}.npz", v=out, own=np.array(own), ids=np.array(ids))
    print("windows", len(W), round(time.time() - t0), "s")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else STEPS)
