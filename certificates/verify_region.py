"""Existence, one attracting rest state and the sign of erosion on a BOX OF PRIMITIVES near zero response. Uses verify_difference.py.

Usage: python certificates/verify_region.py [--json FILE]
Every primitive p in {g, delta, kappa, rho, a, d, k, h, b, q} x {1, 2} may move independently: p = p0 (1 + eps_p tau_p), |tau_p| <= 1.
The responses are beta_j = b_j + w_j tau_j. The proof is the one of Theorem 5(a) with all moving parameters as extra variables without
transport; the discount rate enters A only at its centre value, and rho(tau) - rho_0 goes into B. K^-1(tau) is an enclosed series.
The polynomial pair is computed here in plain floating point. Its quality is then bounded, so an inaccurate one is refused.
"""
import argparse, itertools, json, math, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from verify_difference import (Cell, EPS, I, Poly, Q, TINY, Tile, UP, add, coord, const, dn, exp1, exp_poly, fl, param, peak, second,
                               simplex_max, steep, uniq, unit, uq)

NAMES = ('growth', 'delta', 'kappa', 'discount', 'a', 'damage', 'cost', 'h', 'b', 'q')
BASE = dict(growth=['3/25', '1/10'], delta=['2/25', '7/100'], kappa=['1/2', '1/2'], discount=['1/5', '1/5'], a=['4/5', '4/5'],
            damage=['1/2', '1/2'], cost=['1', '1'], h=['1/20', '1/20'], b=['1/5', '1/5'], q=['3/20', '3/20'])

class Setup:
    def __init__(o, beta, width, eps, center, R, D=6, NB=(3, 1, 0)):
        """eps: name -> relative half width (Fraction). NB: largest beta degree carried with 0, 1, 2 primitive factors (-1: none)."""
        o.beta, o.width, o.c, o.R, o.D, o.NB = [Q(x) for x in beta], [Q(x) for x in width], [Q(x) for x in center], [Q(x) for x in R], D, NB
        o.p0 = {n: [Q(x) for x in BASE[n]] for n in NAMES}; o.eps = {n: Q(eps.get(n, 0)) for n in NAMES}
        o.var = {}
        for n in NAMES:
            for i in range(2):
                if o.eps[n]: o.var[n, i] = 2+len(o.var)
        nt = o.nt = 2+len(o.var)
        T = []
        for np_ in range(len(NB)):
            if NB[np_] < 0: continue
            for prim in itertools.combinations_with_replacement(range(2, nt), np_):
                for a in range(NB[np_]+1):
                    for b in range(NB[np_]+1-a):
                        e = [0]*nt; e[0], e[1] = a, b
                        for v in prim: e[v] += 1
                        T.append(e)
        o.T = np.array(T, int); o.S = np.array([e for e in itertools.product(range(D+1), repeat=4) if sum(e) <= D], int)
        o.wS = {tuple(e): n for n, e in enumerate(o.S.tolist())}; o.wT = {tuple(e): n for n, e in enumerate(o.T.tolist())}
        dg = o.S.sum(1); I_, J_, K_ = [], [], []
        for n, e in enumerate(o.S):
            m = np.flatnonzero(dg <= D-dg[n]); I_.append(np.full(len(m), n)); J_.append(m); K_ += [o.wS[tuple(x)] for x in (o.S[m]+e).tolist()]
        o.I, o.J, o.Kx = np.concatenate(I_), np.concatenate(J_), np.array(K_)
        o.tt = [(a, b, o.wT[t]) for a in range(len(T)) for b in range(len(T)) if (t := tuple((o.T[a]+o.T[b]).tolist())) in o.wT]
        o.ttd = {}
        for a, b, k in o.tt: o.ttd.setdefault(a, []).append((b, k))
    # ---- truncated series, plain floats (search only)
    def tm(o, x, y):
        out = np.zeros((len(o.S), len(o.T))); nx, ny = np.abs(x).any(0), np.abs(y).any(0); g = {}
        for a in np.flatnonzero(nx):
            xa = x[o.I, a]
            for b, k in o.ttd.get(int(a), ()):
                if ny[b]: out[:, k] += np.bincount(o.Kx, xa*y[o.J, b], minlength=len(o.S))
        return out
    def one(o, v=1.0):
        x = np.zeros((len(o.S), len(o.T))); x[0, 0] = v; assert not o.S[0].any() and not o.T[0].any(); return x
    def par(o, n, i):
        x = o.one(float(o.p0[n][i]))
        if (n, i) in o.var:
            e = [0]*o.nt; e[o.var[n, i]] = 1; x[0, o.wT[tuple(e)]] = float(o.p0[n][i]*o.eps[n])
        return x
    def bet(o, j):
        x = o.one(float(o.beta[j])); e = [0]*o.nt; e[j] = 1
        if o.width[j]: x[0, o.wT[tuple(e)]] = float(o.width[j])
        return x
    def st(o, v):
        x = o.one(float(o.c[v])); e = [0]*4; e[v] = 1; x[o.wS[tuple(e)], 0] = float(o.R[v]); return x
    def d(o, x, v):
        y = np.zeros_like(x)
        for n, e in enumerate(o.S.tolist()):
            if e[v]: f = list(e); f[v] -= 1; y[o.wS[tuple(f)]] = x[n]*e[v]/float(o.R[v])
        return y
    def solve(o, tol=1e-13, steps=200, start=None, log=False):
        m = o.tm; p = {(n, i): o.par(n, i) for n in NAMES for i in range(2)}; z = [o.st(v) for v in range(4)]; one = o.one(); idle = [one-z[0], one-z[1]]
        det = m(p['cost', 0], p['cost', 1])-m(p['q', 0], p['q', 1]); inv = o.one(1/det[0, 0])
        for _ in range(5): inv = m(inv, 2*one-m(det, inv))
        K = [[m(inv, p['cost', 1]), m(inv, p['q', 0])], [m(inv, p['q', 1]), m(inv, p['cost', 0])]]
        ex = []
        for i in range(2):
            y = m(o.bet(i), z[2+i]); c0 = y[0, 0]; y = y-o.one(c0); t = one.copy(); s = one.copy()
            for n in range(1, 14): t = m(t, y)/n; s = s+t
            ex.append(s*math.exp(c0))
        Fr = [m(m(p['growth', i], ex[i]), idle[i])-m(p['delta', i], z[i]) for i in range(2)]
        am = [m(p['a', i], idle[i]) for i in range(2)]; dm = [m(p['damage', i], idle[1-i]) for i in range(2)]
        fix = [-.5*m(p['h', i], m(z[3-i], z[3-i]))+m(p['b', i], z[1-i]) for i in range(2)]
        P = start or [np.zeros_like(one), np.zeros_like(one)]; best = None
        rho0 = [float(x) for x in o.p0['discount']]
        lin = [o.wS[tuple(int(a == v) for a in range(4))] for v in range(4)]; last = None
        for it in range(steps):
            g = [[o.d(P[i], v) for v in range(4)] for i in range(2)]
            dem = [am[i]+m(p['kappa', i], g[i][2+i]) for i in range(2)]; u = [m(K[i][0], dem[0])+m(K[i][1], dem[1]) for i in range(2)]
            F = Fr+[m(p['kappa', i], u[i]-z[2+i]) for i in range(2)]
            mu = [-F[v][lin[v], 0]/float(o.R[v]) for v in range(4)]; tot = 0
            E = []
            for i in range(2):
                j = 1-i
                e = m(p['discount', i], P[i])-.5*m(p['cost', i], m(u[i], u[i]))-m(u[j], m(p['kappa', j], g[i][2+j])-dm[i])-fix[i]
                for v in range(2): e = e-m(Fr[v], g[i][v])+m(p['kappa', v], m(z[2+v], g[i][2+v]))
                E.append(e); tot += np.abs(e).sum()
            if log and it % 10 == 0: print('   it', it, 'truncated residual %.2e' % tot, flush=True)
            if tot < tol or (last is not None and it > 30 and tot > .97*last): break
            last = tot
            P = [P[i]-E[i]/(rho0[i]+o.S@np.array(mu))[:, None] for i in range(2)]
        o.P = [Poly(o.S, o.T, x, 0.0) for x in P]; o.it = it; return tot

    # ---- rigorous part
    def keep(o, t):
        b = t[:, :2].sum(1); n = t[:, 2:].sum(1); lim = np.array([x+1 if x >= 0 else -1 for x in o.NB]+[-1]*60)
        return b <= lim[n]
    def mul(o, p, q):
        """Product; parameter orders beyond the carried ones go into err by norm."""
        cp, cq = np.abs(p.C).sum(0)*UP, np.abs(q.C).sum(0)*UP; pairs = (p.t[:, None]+q.t[None]).reshape(-1, o.nt); ok = o.keep(pairs).reshape(len(cp), len(cq)) & np.outer(cp > 0, cq > 0)
        lump = float(cp@((~ok)@cq))*UP
        a = (p.s[:, None]+q.s[None]).reshape(-1, 4); s, si = uniq(a); ia, ib = np.nonzero(ok)
        if len(ia) == 0: return Poly(np.zeros((1, 4), int), np.zeros((1, o.nt), int), np.zeros((1, 1)), lump+p.err*q.n()+q.err*p.n())
        t, ti = uniq(p.t[ia]+q.t[ib]); C = np.zeros((len(t), len(s)))
        for a_, b_, k in zip(ia, ib, ti): C[k] += np.bincount(si, (p.C[:, a_][:, None]*q.C[:, b_][None]).ravel(), minlength=len(s))
        x, y = p.n(), q.n(); N = min(p.C.size, q.C.size)+len(ia)+4
        return Poly(s, t, C.T, (N*2*EPS*x*y+p.err*y+q.err*x+lump)*UP+TINY)
    def ppar(o, n, i):
        return param(o.p0[n][i], o.p0[n][i]*o.eps[n], o.var[n, i], o.nt) if (n, i) in o.var else const(o.p0[n][i], o.nt)
    def prove(o, box, reach=8.0):
        nt, m = o.nt, o.mul; p = {(n, i): o.ppar(n, i) for n in NAMES for i in range(2)}; z = [coord(v, o.c[v], o.R[v], nt) for v in range(4)]
        one = const(1, nt); idle = [add([one, -z[i]]) for i in range(2)]; P = o.P
        d0 = o.p0['cost'][0]*o.p0['cost'][1]-o.p0['q'][0]*o.p0['q'][1]
        x = add([m(p['cost', 0], p['cost', 1]), -m(p['q', 0], p['q', 1])]).scale(1/d0); x = add([x, -one]); nx = x.n(); assert nx < .9
        term, inv = one, one
        for n in range(1, 12): term = -m(term, x); inv = add([inv, term])
        inv.err += nx**12/(1-nx)*UP; inv = inv.scale(1/d0)
        K = [[m(inv, p['cost', 1]), m(inv, p['q', 0])], [m(inv, p['q', 1]), m(inv, p['cost', 0])]]
        g = [[P[i].diff(v).scale(1/o.R[v]) for v in range(4)] for i in range(2)]
        dem = [add([m(p['a', i], idle[i]), m(p['kappa', i], g[i][2+i])]) for i in range(2)]
        u = o.u = [add([m(K[i][0], dem[0]), m(K[i][1], dem[1])]) for i in range(2)]
        ex = [exp_poly(o.beta[i], o.width[i], o.c[2+i], o.R[2+i], 2+i, i, nt) for i in range(2)]
        Fr = [add([m(p['growth', i], m(ex[i], idle[i])), -m(p['delta', i], z[i])]) for i in range(2)]
        o.cross = [add([m(p['q', i], u[i]), -m(p['damage', i], idle[1-i]), m(p['kappa', 1-i], g[i][3-i])]) for i in range(2)]
        E = []
        for i in range(2):
            j = 1-i; lin = add([-m(p['damage', i], idle[j]), m(p['kappa', j], g[i][2+j])])
            H = [m(p['cost', i], m(u[i], u[i])).scale(Q(1, 2)), m(u[j], lin), m(p['h', i], m(z[2+j], z[2+j])).scale(Q(-1, 2)), m(p['b', i], z[j])]
            H += [m(Fr[l], g[i][l]) for l in range(2)]+[-m(p['kappa', l], m(z[2+l], g[i][2+l])) for l in range(2)]
            E.append(add([m(p['discount', i], P[i])]+[-h for h in H]))
        o.res = sum(e.n() for e in E)*UP
        F = Fr+[m(p['kappa', i], add([u[i], -z[2+i]])) for i in range(2)]; mu, G = [], []
        for l, f in enumerate(F):
            f = f.scale(1/o.R[l]); r = np.flatnonzero((f.s == np.eye(4, dtype=int)[l]).all(1))[0]; k = np.flatnonzero((f.t == 0).all(1))[0]
            v = dn(-f.C[r, k]-f.err); assert v > 0; mu.append(v); C = f.C.copy(); C[r, k] = 0; G.append(Poly(f.s, f.t, C, 3*f.err*UP))
        o.mu = mu; KK = [[m(K[a][k], p['kappa', k]) for k in range(2)] for a in range(2)]; o.KK = KK
        S = [[m(o.cross[i], KK[1-i][k]).scale(1/o.R[2+k]) for k in range(2)] for i in range(2)]
        o.dr = [float(o.p0['discount'][i]*o.eps['discount'])*UP for i in range(2)]; o.g = dict(discount=o.p0['discount'])
        o.norms(G, S, reach)
        pipe = [1/(float(o.R[2+k])*mu[2+k])*UP for k in range(2)]; nK = [[KK[a][k].n() for k in range(2)] for a in range(2)]; o.nK = nK
        o.move = [max(nK[a][k]*pipe[k] for k in range(2))*UP for a in range(2)]
        o.q = (sum(p['cost', i].n()*o.move[i]**2/2 for i in range(2))+max(p['kappa', 1-i].n()*o.move[1-i]*pipe[1-i] for i in range(2)))*UP
        o.kappa = 4*o.q*o.gain**2*o.res*UP
        if not o.kappa < 1: return False
        o.s = min(2*o.res, 2*o.res/(1+math.sqrt(1-o.kappa))*UP); o.slope = o.gain*o.s*UP; o.err_u = [x*o.slope*UP for x in o.move]
        # box
        o.box = [(Q(a), Q(b)) for a, b in box]; e = o.eps
        for i in range(2):
            lo, hi = o.box[i]; b = [o.beta[i]-o.width[i], o.beta[i]+o.width[i]]; gg = [o.p0['growth'][i]*(1+s*e['growth']) for s in (-1, 1)]; dd = [o.p0['delta'][i]*(1+s*e['delta']) for s in (-1, 1)]
            assert gg[0]*(1-lo)*Q(exp1(fl(min(Q(0), b[0]), -1), -1)) > dd[1]*lo and dd[0]*hi > gg[1]*(1-hi)*Q(exp1(fl(max(Q(0), b[1]), 1), 1)), 'box not invariant'
        assert all(o.c[l]-o.R[l] < o.box[l][0] and o.box[l][1] < o.c[l]+o.R[l] for l in range(4)), 'box outside polydisc'
        o.du = [Wide(x) for x in u]; X = [unit(o, l, I(*o.box[l])) for l in range(4)]+[(-1., 1.)]*2
        o.margin = min(min(dn(r.lo-o.err_u[i]*UP), dn(1-uq(r.hi+o.err_u[i]*UP))) for i in range(2) for r in [o.du[i](X)])
        return o.margin > 0
    def norms(o, G, S, reach):
        rho = [fl(x, -1) for x in o.p0['discount']]; mu = np.array(o.mu); fold = lambda p: Cell.folded(o, p)
        G = [fold(p) for p in G]; S = [[fold(S[i][k]) for k in range(2)] for i in range(2)]; r = o.dr
        nG = [(float(a.sum())+z)*UP for _, a, z in G]; nS = [[(float(S[i][k][1].sum())+S[i][k][2])*UP for k in range(2)] for i in range(2)]
        L = np.array([[nG[l]+((nS[0][k]+nS[1][k]) if l == 2+k else 0) for l in range(4)] for k in range(2)])*UP
        om = [max(float((L[k]/mu).max()), r[k]/rho[k])*UP for k in range(2)]; one = max(om); o.one, o.two = one, math.inf
        gains = [1/(1-one)*UP] if one < 1 else []
        if one > .6:                                   # two applications, with the extra term r_k (discount variation) that keeps the monomial
            lim = [int(reach/x*UP)+1 for x in mu]; e = np.stack(np.meshgrid(*[np.arange(n+1) for n in lim[:3]], indexing='ij'), -1).reshape(-1, 3).astype(float); e = e[e@mu[:3] <= reach*UP]
            e = np.concatenate([np.c_[e, np.full(len(e), float(n))] for n in range(lim[3]+1)]); e = e[e@mu <= reach*UP]
            def second(item, i, f):
                s, a, z = item; n0, d0 = f@L[i]+r[i], rho[i]+f@mu; tot = np.zeros(len(f))+z*om[i]; sn, sd = s@L[i], s@mu
                for q0 in range(0, len(a), 64): tot += ((n0[:, None]+sn[None, q0:q0+64])/(d0[:, None]+sd[None, q0:q0+64]))@a[q0:q0+64]
                return tot
            two = 0.0
            for k in range(2):
                col = r[k]*(e@L[k]+r[k])/(rho[k]+e@mu)
                for l in range(4):
                    h = e[:, l] > 0; f = e[h].copy(); f[:, l] -= 1; v = second(G[l], k, f)
                    if l == 2+k: v = v+second(S[0][k], 0, f)+second(S[1][k], 1, f)
                    col[h] += e[h, l]*v
                two = max(two, float((col/(rho[k]+e@mu)).max())*UP)
                H, c = np.zeros((4, 4)), np.zeros(4); c0 = r[k]*om[k]/(rho[k]+reach)
                for l in range(4):
                    for i, item in [(k, G[l])]+([(0, S[0][k]), (1, S[1][k])] if l == 2+k else []):
                        s, a, z = item; w = float(a.sum())*UP; st = max(1., (rho[k]+reach)/(rho[i]+reach)*UP); dd = rho[i]+reach-mu[l]
                        assert dd > 0, 'the table of exponents is too short for the bound beyond it'
                        V0 = float(a@(s@L[i]))*UP; V1 = w*max(0., om[i]*mu[l]-L[i][l]*(1-1e-12))*UP
                        sl = w+(V1-V0)/(om[i]*dd)*UP if V1 >= V0 else max(0., w*UP-(V0-V1)/(om[i]*dd)*(1-1e-9))
                        c[l] += (V0/dd+z*om[i]+sl*r[i]/(rho[i]+reach))/mu[l]*UP; H[l] += sl/mu[l]*st*L[i]/mu*UP
                M = (H+H.T)/2+(c[:, None]+c[None])/2+c0; two = max(two, simplex_max(M*UP))
            o.two = two*UP
            if o.two < 1: gains.append((1+one)/(1-o.two)*UP)
        o.gain = min(gains) if gains else math.inf


class Wide:
    """Range on a box in state and responses; the primitives fill [-1,1]. extra: added l1 error."""
    def __init__(d, p, extra=0.0):
        d.p = p; d.err = p.err+extra; d.norm = float(np.abs(p.C).sum())*UP
        prim, d.ip = uniq(p.t[:, 2:]); d.np = len(prim); d.zero = int(np.flatnonzero((prim == 0).all(1))[0]) if (prim == 0).all(1).any() else None
        n = [int(x)+1 for x in p.s.max(0)]+[int(x)+1 for x in p.t[:, :2].max(0)]
        d.c = np.zeros(n+[d.np]); S = np.repeat(p.s, len(p.t), 0); T = np.tile(np.c_[p.t[:, :2], d.ip], (len(p.s), 1)); np.add.at(d.c, tuple(np.c_[S, T].T), p.C.ravel())
    def __call__(d, box):
        c = d.c
        for v in (4, 5, 0, 1, 2, 3):
            lo, hi = box[v]; m = .5*(lo+hi); h = uq(uq(max(hi-m, m-lo))); assert abs(m)+h <= 1+1e-12
            n = c.shape[v]; A = np.array([[math.comb(p, j)*m**(p-j)*h**j if j <= p else 0. for j in range(n)] for p in range(n)]); c = np.moveaxis(np.tensordot(A, c, axes=(0, v)), 0, v)
        mean = float(c[0, 0, 0, 0, 0, 0, d.zero]) if d.zero is not None else 0.; rad = (float(np.abs(c).sum())-abs(mean))*UP+1e-12*d.norm+d.err*(1+1e-6)
        rad = max(rad, 0.)+1e-15*abs(mean); return I(dn(mean-rad), uq(mean+rad))

class RTile(Tile):
    """Tile over responses beta (Fractions) and ALL primitives of the box."""
    def __init__(o, c, beta):
        o.o = c; Tile.__init__(o, _View(c), beta)
    def unknown(o, i, x, v=None):
        c = o.c; t = [max(abs(a), abs(b)) for a, b in x]; out = 0.
        for k in range(2):
            s = 2+k; f = o.o.nK[i][k]/float(c.R[s])*UP; ts = min(t[s], 1.)
            if v is None: val = peak(o.rho, [c.mu[s]], [ts], None) if ts < .995 else 1/c.mu[s]*UP
            elif v >= 4: val = (peak(o.rho, [c.mu[s]], [ts], None) if ts < .995 else 1/c.mu[s]*UP)*steep(t[v])
            elif v == s: val = second(o.rho, c.mu[s], ts)
            else: val = peak(o.rho, [c.mu[s], c.mu[v]], [ts, t[v]], None) if ts < .995 else 1/c.mu[s]*steep(t[v])*UP
            out = max(out, f*val)
        return out*o.o.slope*UP

class _View:
    """What Tile needs: intervals for the primitives over the whole box."""
    def __init__(w, c):
        w.beta, w.width, w.c, w.R, w.mu, w.box, w.slope = c.beta, c.width, c.c, c.R, c.mu, c.box, c.slope
        w.g = {n: [I(c.p0[n][i]*(1-c.eps[n]), c.p0[n][i]*(1+c.eps[n])) for i in range(2)] for n in NAMES}; w.g['discount'] = c.p0['discount']
        w.D = c.du
        if not hasattr(c, 'ddu'):
            c.ddu = {}
            for i in range(2):
                p = c.u[i]; known = Poly(p.s, p.t, p.C, 0.0); deg = int(max(p.s.max(), p.t.max()))+1
                # p.err contains discarded parameter orders of polynomials in the state of degree <= deg*3; see text: bounded through steep()
                for v in range(6): c.ddu[i, v] = Wide(known.diff(v) if v < 4 else known.dtau(v-4))
        w.dD = _D(c)
class _D(dict):
    """Known derivative plus the derivative of the discarded remainder (l1 error p.err, analytic in the polydisc) by n t^(n-1)."""
    def __init__(w, c): w.k = c
    def __getitem__(w, key):
        i, v = key; c = w.k
        def f(x):
            r = c.ddu[i, v](x); e = c.u[i].err*steep(max(map(abs, x[v]))); return I(dn(r.lo-e*UP), uq(r.hi+e*UP))
        return f


# Center and radii of the polydisc: those of the project's certificate at zero response.
CENTER = ['315131/524288', '616963/1048576', '383607/1048576', '201687/524288']
RADII = ['379281/1048576', '374863/1048576', '1285723/1048576', '1261967/1048576']
MONEY = ('a', 'damage', 'cost', 'q', 'discount')
REGIONS = [dict(name='all twenty primitives, 2.5 percent', eps=Q(1, 40), names=NAMES, half=Q(3, 20), orders=(3, 1, 1)),
           dict(name='gains, harms, costs, complementarity and discounting, 5 percent', eps=Q(1, 20), names=MONEY, half=Q(3, 20), orders=(3, 2, 1, 0))]
SIGNS = ('dlnL_0_0', 'dlnL_1_1')


class Refused(Exception):
    pass


def region(name, eps, names, half, orders, tile=Q(3, 4)):
    """Certified on responses up to tile*half in size and capabilities from .25 to just above the rest point."""
    if not __debug__:
        raise Refused('the inequalities are assert statements: do not run with python -O')
    s = Setup((0, 0), (half, half), {n: eps for n in names}, CENTER, RADII, 6, orders)
    s.solve()
    top = []
    for i in range(2):
        g = Q(BASE['growth'][i])*(1+(eps if 'growth' in names else 0))*Q(exp1(fl(half, 1), 1))
        d = Q(BASE['delta'][i])*(1-(eps if 'delta' in names else 0))
        top.append(Q(math.ceil(256*float(g/(g+d)+Q(1, 500))), 256))
    try:
        if not s.prove([(Q(1, 4), top[0]), (Q(1, 4), top[1]), (0, 1), (0, 1)]):
            raise Refused(f'{name}: 4 q G^2 E = {s.kappa:.3f}')
        t = RTile(s, [(-tile*half, tile*half)]*2)
        t.squeeze(); rate = t.rate(); d = {'_'.join(map(str, k)): v for k, v in t.derivatives().items() if isinstance(k, tuple)}
    except AssertionError as why:
        raise Refused(f'{name}: {why}')
    if rate <= 0 or not all(d[k].hi < 0 for k in SIGNS):
        raise Refused(f'{name}: sign or contraction not shown')
    return dict(name=name, primitives=len(names)*2, relative_move=float(eps), largest_response=float(tile*half), contraction=s.kappa, action_margin=s.margin, contraction_rate=rate,
                erosion={k: [d[k].lo, d[k].hi] for k in SIGNS})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('--json')
    a = ap.parse_args(argv)
    result = dict(passed=True, regions=[region(**r) for r in REGIONS])
    print(json.dumps(result, indent=1))
    if a.json:
        json.dump(result, open(a.json, 'w'), indent=1)


if __name__ == '__main__':
    try:
        main()
    except Refused as why:
        print(json.dumps(dict(passed=False, refused=str(why))))
        raise SystemExit(1)
