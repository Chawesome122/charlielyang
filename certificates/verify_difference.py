#!/usr/bin/env python3
"""Independent verifier for the signs on the response square, including the ORDINARY DIFFERENCE of the two retained shares.

    python3 verify_difference.py response_square.json.gz [--json OUT] [--only K ...] [--depth N]

Shares no code with verify_certificate.py, verify_connection.py or verify_rest.py. Needs NumPy only.
For each cell it (1) re-proves the exact equilibrium (Theorem 5(a)) for the pinned polynomials, (2) encloses the closed loop, proves one
attracting rest state (Theorem 5(b)), and (3) signs, for every response pair in the tile, with K_i = L_i(rest)/L_i(start):
    d ln L_i/d beta_j, d ln K_i/d beta_j (all i, j),  d(ln K_1 - ln K_2)/d beta_j,  d(K_1 - K_2)/d beta_j,
    and at the start z* the derivatives of actions and values.
What makes the bounds tighter than those of verify_rest.py:
  * the residual is formed without truncation, through the identity a_i m_i u_i + kappa_i u_i dP_i/ds_i + q_i u_i u_j = k_i u_i^2;
  * the fixed point S satisfies ||S|| <= 2||E||/(1+sqrt(1-4qG^2||E||)), not only 2||E||;
  * the unknown part w obeys sum (rho+mu.e)|w_e| <= G||S||, and this weighted sum is used directly for each derivative of the policy
    on the actual box: |d_x d_s w| <= G||S|| sup_e [e_s t_s^(e_s-1) e_x t_x^(e_x-1)/(rho+mu_s e_s+mu_x e_x)].
Arithmetic: IEEE double precision with rounding bounds added to every error term; interval ends are moved outward.
A tile that is not decided is split; each part is re-proved on a smaller parameter polydisc around the same polynomial, and a
uniqueness ball shows that this gives the same equilibrium.
"""
import argparse, sys, time
import gzip, json, math
from fractions import Fraction as Q
import numpy as np

EPS = 2.0**-53
UP = 1 + 1e-9                 # covers fewer than 4e6 roundings of nonnegative sums, used on nonnegative bounds only
TINY = 1e-280


# ---------------------------------------------------------------- scalar intervals
def dn(x): return math.nextafter(x, -math.inf)
def uq(x): return math.nextafter(x, math.inf)

def fl(q, way):
    """Float below (way<0) or above (way>0) a rational."""
    x = float(q)
    if way < 0 and Q(x) > q: x = dn(x)
    if way > 0 and Q(x) < q: x = uq(x)
    return x

class I:
    __slots__ = ('lo', 'hi')
    def __init__(s, lo, hi=None):
        hi = lo if hi is None else hi
        s.lo = fl(lo, -1) if isinstance(lo, (Q, int)) else lo
        s.hi = fl(hi, 1) if isinstance(hi, (Q, int)) else hi
        assert s.lo <= s.hi, (s.lo, s.hi)
    def __add__(s, o): o = I.of(o); return I(dn(s.lo + o.lo), uq(s.hi + o.hi))
    __radd__ = __add__
    def __neg__(s): return I(-s.hi, -s.lo)
    def __sub__(s, o): return s + (-I.of(o))
    def __rsub__(s, o): return I.of(o) - s
    def __mul__(s, o):
        o = I.of(o); p = (s.lo*o.lo, s.lo*o.hi, s.hi*o.lo, s.hi*o.hi); return I(dn(min(p)), uq(max(p)))
    __rmul__ = __mul__
    def __truediv__(s, o):
        o = I.of(o); assert o.lo > 0 or o.hi < 0, 'division by zero interval'
        p = (s.lo/o.lo, s.lo/o.hi, s.hi/o.lo, s.hi/o.hi); return I(dn(min(p)), uq(max(p)))
    def __rtruediv__(s, o): return I.of(o) / s
    @staticmethod
    def of(x): return x if isinstance(x, I) else I(Q(x))
    def mag(s): return max(abs(s.lo), abs(s.hi))
    def meet(s, lo, hi): return I(max(s.lo, lo), min(s.hi, hi))
    def __repr__(s): return f'[{s.lo:.6f},{s.hi:.6f}]'

_ex = {}
def exp1(x, way):
    """Directed bound of exp at a float, |x|<=4, by a rational Taylor sum with remainder."""
    if (x, way) in _ex: return _ex[x, way]
    q = Q(x); assert abs(q) <= 4
    t, tot = Q(1), Q(1)
    for k in range(1, 36):
        t = t*q/k
        t = Q(t.numerator*2**160//t.denominator, 2**160) if t.denominator.bit_length() > 160 else t
        tot += t
    rem = Q(1, 2**80)         # 4^36/36! * 2 < 2^-60 only for |x|=4; bound computed below
    rem = Q(4)**0 * abs(q)**36/math.factorial(36)*Q(37)/(37-abs(q)) + 40*Q(1, 2**155)*Q(4)**0*64
    r = fl(tot + way*rem, way)
    _ex[x, way] = r
    return r
def iexp(x): return I(exp1(x.lo, -1), exp1(x.hi, 1))


# ---------------------------------------------------------------- polynomials with an l1 error
class Poly:
    """C[n, m]: coefficient of eta^s[n] tau^t[m]."""
    __slots__ = ('s', 't', 'C', 'err')
    def __init__(p, s, t, C, err=0.0): p.s, p.t, p.C, p.err = s, t, C, float(err)
    def n(p): return float(np.abs(p.C).sum())*UP + p.err + TINY
    def scale(p, r):
        r = Q(r); c = p.C*float(r); return Poly(p.s, p.t, c, (p.err*abs(float(r)) + 4*EPS*float(np.abs(c).sum()))*UP + TINY)
    def __neg__(p): return Poly(p.s, p.t, -p.C, p.err)
    def __add__(p, o): return add([p, o])
    def __sub__(p, o): return add([p, -o])
    def __mul__(p, o): return mul(p, o)
    def diff(p, v):
        """Derivative in eta_v (v<4) of a polynomial that is known exactly."""
        assert p.err == 0
        keep = p.s[:, v] > 0
        s = p.s[keep].copy(); f = s[:, v].astype(float); s[:, v] -= 1
        C = p.C[keep]*f[:, None]
        return Poly(s, p.t, C, 2*EPS*float(np.abs(C).sum())*UP)
    def dtau(p, j):
        assert p.err == 0
        keep = p.t[:, j] > 0
        t = p.t[keep].copy(); f = t[:, j].astype(float); t[:, j] -= 1
        C = p.C[:, keep]*f[None]
        return Poly(p.s, t, C, 2*EPS*float(np.abs(C).sum())*UP)

def const(x, nt):
    x = Q(x); return Poly(np.zeros((1, 4), int), np.zeros((1, nt), int), np.array([[float(x)]]), abs(float(x))*2*EPS)
def coord(v, c, R, nt):
    """c + R eta_v."""
    s = np.zeros((2, 4), int); s[1, v] = 1
    return Poly(s, np.zeros((1, nt), int), np.array([[float(c)], [float(R)]]), 2*EPS*(abs(float(c)) + abs(float(R))))
def param(c, w, j, nt):
    """c + w tau_j."""
    t = np.zeros((2, nt), int); t[1, j] = 1
    return Poly(np.zeros((1, 4), int), t, np.array([[float(c), float(w)]]), 2*EPS*(abs(float(c)) + abs(float(w))))

def uniq(e):
    """Distinct rows with inverse, through an integer key."""
    k = np.zeros(len(e), np.int64)
    for v in range(e.shape[1]): k = k*int(e[:, v].max(initial=0) + 1) + e[:, v]
    _, first, inv = np.unique(k, return_index=True, return_inverse=True)
    return e[first], inv

def add(ps):
    s, si = uniq(np.concatenate([p.s for p in ps])); t, ti = uniq(np.concatenate([p.t for p in ps]))
    C = np.zeros((len(s), len(t))); a = b = 0; tot = 0.0
    for p in ps:
        C[np.ix_(si[a:a+len(p.s)], ti[b:b+len(p.t)])] += p.C; a += len(p.s); b += len(p.t); tot += float(np.abs(p.C).sum())
    return Poly(s, t, C, (sum(p.err for p in ps) + (len(ps)+1)*EPS*tot)*UP + TINY)

def mul(p, o):
    a = (p.s[:, None] + o.s[None]).reshape(-1, 4); b = (p.t[:, None] + o.t[None]).reshape(-1, p.t.shape[1])
    s, si = uniq(a); t, ti = uniq(b)
    na, nb, ma, mb = len(p.s), len(o.s), len(p.t), len(o.t)
    out = np.zeros(len(s)*len(t)); si = si.reshape(na, nb); ti = ti.reshape(ma, mb)
    # one parameter pair at a time: state convolution by bincount
    for i in range(ma):
        x = p.C[:, i]
        if not x.any(): continue
        for j in range(mb):
            y = o.C[:, j]
            if not y.any(): continue
            out[ti[i, j]::len(t)] += np.bincount(si.ravel(), (x[:, None]*y[None]).ravel(), minlength=len(s))
    N = min(na*ma, nb*mb) + ma*mb + 4
    x, y = p.n(), o.n()
    return Poly(s, t, out.reshape(len(s), len(t)), (N*2*EPS*x*y + p.err*y + o.err*x)*UP + TINY)

def exp_poly(b, w, c, R, v, j, nt, top=44):
    """exp((b + w tau_j)(c + R eta_v)) with exact rational coefficients up to order `top`, then rounded."""
    b, w, c, R = map(Q, (b, w, c, R))
    pw = lambda x: [x**k for k in range(top+1)]
    B, W, Cc, Rr = pw(b), pw(w), pw(c), pw(R)
    keep = 22
    C = np.zeros((keep, keep)); err = 0.0
    fact = [math.factorial(k) for k in range(top+1)]
    fB, fW, fC, fR = ([float(x) for x in y] for y in (B, W, Cc, Rr))
    for m in range(top+1):
        for n in range(top+1):
            if m >= keep or n >= keep:                # absolute majorant of the dropped coefficient
                err += sum(math.comb(N, n)*abs(fB[N-n])*abs(fW[n])*math.comb(N, m)*abs(fC[N-m])*fR[m]/fact[N] for N in range(max(m, n), top+1))
            else:
                C[m, n] = float(sum((math.comb(N, n)*B[N-n]*W[n]*math.comb(N, m)*Cc[N-m]*Rr[m]/fact[N] for N in range(max(m, n), top+1)), Q(0)))
    x = float((abs(b)+abs(w))*(abs(c)+R))
    err += 2*x**(top+1)/fact[top]                     # orders above top
    small = np.abs(C) < 1e-19
    err += float(np.abs(C[small]).sum()); C[small] = 0
    M = int(np.max(np.nonzero(C.any(1))[0]))+1; Nn = int(np.max(np.nonzero(C.any(0))[0]))+1
    C = C[:M, :Nn]
    s = np.zeros((M, 4), int); s[:, v] = np.arange(M); t = np.zeros((Nn, nt), int); t[:, j] = np.arange(Nn)
    return Poly(s, t, C, (err + 2*EPS*float(np.abs(C).sum()))*1.0001 + TINY)


# ---------------------------------------------------------------- the game linearized about a polynomial pair
class Cell:
    """g: dict of parameter pairs (Fractions); beta center, beta half widths of the parameter polydisc; P: exact float polys."""
    def __init__(o, g, beta, width, center, R, P):
        o.g, o.beta, o.width, o.c, o.R, o.P = g, beta, width, center, R, P
        nt = o.nt = 2
        k, q, ka = g['cost'], g['q'], g['kappa']
        det = k[0]*k[1] - q[0]*q[1]; assert det > 0
        o.K = [[k[1]/det, q[0]/det], [q[1]/det, k[0]/det]]
        z = [coord(v, center[v], R[v], nt) for v in range(4)]
        one = const(1, nt); m = [add([one, -z[i]]) for i in range(2)]
        dP = o.dP = [[P[i].diff(v).scale(1/R[v]) for v in range(4)] for i in range(2)]
        dem = [add([m[i].scale(g['a'][i]), dP[i][2+i].scale(ka[i])]) for i in range(2)]
        u = o.u = [add([dem[0].scale(o.K[i][0]), dem[1].scale(o.K[i][1])]) for i in range(2)]
        ex = [exp_poly(beta[i], width[i], center[2+i], R[2+i], 2+i, i, nt) for i in range(2)]
        Fr = [add([(ex[i]*m[i]).scale(g['growth'][i]), z[i].scale(-g['delta'][i])]) for i in range(2)]
        o.Fr = Fr
        # C_i = q_i u_i - d_i m_j + kappa_j dP_i/ds_j
        o.cross = [add([u[i].scale(q[i]), m[1-i].scale(-g['damage'][i]), dP[i][3-i].scale(ka[1-i])]) for i in range(2)]
        # Residual through the first-order condition: a_i m_i u_i + kappa_i u_i dP_i/ds_i + q_i u_i u_j = k_i u_i^2 (exact identity)
        o.E = []
        for i in range(2):
            j = 1-i
            lin = add([m[j].scale(-g['damage'][i]), dP[i][2+j].scale(ka[j])])
            H = [(u[i]*u[i]).scale(k[i]/2), u[j]*lin, (z[2+j]*z[2+j]).scale(-g['h'][i]/2), z[j].scale(g['b'][i])]
            H += [Fr[l]*dP[i][l] for l in range(2)] + [(z[2+l]*dP[i][2+l]).scale(-ka[l]) for l in range(2)]
            o.E.append(add([P[i].scale(g['discount'][i])] + [-x for x in H]))
        o.res = sum(x.n() for x in o.E)*UP
        # mu_l and G_l = F_l/R_l + mu_l eta_l
        Fs = [add([u[i], -z[2+i]]).scale(ka[i]) for i in range(2)]
        o.mu, o.G = [], []
        for l, F in enumerate(Fr + Fs):
            F = F.scale(1/R[l])
            row = np.flatnonzero((F.s == np.eye(4, dtype=int)[l]).all(1))[0]; col = np.flatnonzero((F.t == 0).all(1))[0]
            mu = -F.C[row, col] - F.err; assert mu > 0
            o.mu.append(dn(mu))
            C = F.C.copy(); C[row, col] = 0            # G has own coefficient -(true) + mu, at most 2 err; covered by err doubling
            o.G.append(Poly(F.s, F.t, C, 3*F.err*UP))
        o.S = [[o.cross[i].scale(abs(o.K[1-i][k])*ka[k]/R[2+k]) for k in range(2)] for i in range(2)]

    def folded(o, p, tol=1e-9):
        """State monomials with coefficients summed over the parameters; small ones go into the unplaced part."""
        a = np.abs(p.C).sum(1)*UP
        big = a > tol
        return p.s[big].astype(float), a[big], (float(a[~big].sum()) + p.err)*UP + TINY

    def inverse(o, reach=8.0, target=None):
        """Bounds for ||T||, ||T^2|| with T = B A^-1, and ||A L^-1||."""
        rho = [fl(x, -1) for x in o.g['discount']]; mu = np.array(o.mu)
        G = [o.folded(p) for p in o.G]; S = [[o.folded(o.S[i][k]) for k in range(2)] for i in range(2)]
        nG = [(float(a.sum())+z)*UP for _, a, z in G]; nS = [[(float(S[i][k][1].sum())+S[i][k][2])*UP for k in range(2)] for i in range(2)]
        L = np.array([[nG[l] + ((nS[0][k]+nS[1][k]) if l == 2+k else 0) for l in range(4)] for k in range(2)])*UP      # L[k][l]
        om = [float((L[k]/mu).max())*UP for k in range(2)]; one = max(om)
        o.L, o.nG, o.nS = L, nG, nS
        # small |e|: enumeration of mu.e <= reach
        lim = [int(reach/x*UP)+1 for x in mu]
        e = np.stack(np.meshgrid(*[np.arange(n+1) for n in lim[:3]], indexing='ij'), -1).reshape(-1, 3).astype(float)
        e = e[e@mu[:3] <= reach*UP]
        parts = [np.c_[e, np.full(len(e), float(n))] for n in range(lim[3]+1)]
        e = np.concatenate(parts); e = e[e@mu <= reach*UP]; e = e[e.sum(1) > 0]
        o.enumerated = len(e)
        ratio = lambda i, f: (f@L[i])/(rho[i] + f@mu)
        def second(item, i, f):
            """sum_m |coefficient_m| a_i(f+m) + unplaced * omega_i, on an array f of exponents."""
            s, a, z = item
            n0, d0 = f@L[i], rho[i] + f@mu
            tot = np.zeros(len(f)) + z*om[i]
            sn, sd = s@L[i], s@mu
            for q0 in range(0, len(a), 64):
                tot += ((n0[:, None]+sn[None, q0:q0+64])/(d0[:, None]+sd[None, q0:q0+64]))@a[q0:q0+64]
            return tot
        small = 0.0
        for k in range(2):
            col = np.zeros(len(e))
            for l in range(4):
                h = e[:, l] > 0; f = e[h].copy(); f[:, l] -= 1
                v = second(G[l], k, f)
                if l == 2+k: v = v + second(S[0][k], 0, f) + second(S[1][k], 1, f)
                col[h] += e[h, l]*v
            small = max(small, float((col/(rho[k]+e@mu)).max()))
        small *= UP
        # mu.e > reach, a = a_i(e), f = e-e_l+m: a_i(f) = a + [N_i(m) - L_il - a(mu.m - mu_l)]/D_i(f).
        # The positive part of the bracket is convex in a in [0, om]: at a=0 it is <= N_i(m), at a=om it is <= (om mu_l - L_il)^+
        # because N_i(m) <= om mu.m. So it is below the chord, and D_i(f) >= rho_i + reach - mu_l.
        large = 0.0
        for k in range(2):
            H, c = np.zeros((4, 4)), np.zeros(4)
            for l in range(4):
                for i, item in [(k, G[l])] + ([(0, S[0][k]), (1, S[1][k])] if l == 2+k else []):
                    s, a, z = item; w = float(a.sum())*UP
                    st = max(1.0, (rho[k]+reach)/(rho[i]+reach)*UP)
                    d = rho[i]+reach-mu[l]
                    assert d > 0, 'the table of exponents is too short for the bound beyond it'
                    V0 = float(a@(s@L[i]))*UP; V1 = w*max(0.0, om[i]*mu[l]-L[i][l]*(1-1e-12))*UP
                    c[l] += (V0/d + z*om[i])/mu[l]*UP
                    slope = w + max(0.0, V1-V0)/(om[i]*d)*UP if V1 >= V0 else max(0.0, w*UP - (V0-V1)/(om[i]*d)*(1-1e-9))
                    H[l] += slope/mu[l]*st*L[i]/mu*UP
            M = (H+H.T)/2 + (c[:, None]+c[None])/2
            large = max(large, simplex_max(M*UP))
        two = max(small, large)*UP
        o.one, o.two, o.small, o.large = one, two, small, large
        gains = []
        if one < 1: gains.append(1/(1-one)*UP)
        if two < 1: gains.append((1+one)/(1-two)*UP)
        o.gain = min(gains) if gains else math.inf
        return o.gain

    def fixed_point(o):
        """Quadratic constant, 4 q G^2 E, and the smallest radius s with ||L(V-P)|| <= s."""
        g, R = o.g, o.R
        pipe = [1/(float(R[2+k])*o.mu[2+k])*UP for k in range(2)]
        o.move = [max(float(abs(o.K[j][k])*g['kappa'][k])*pipe[k] for k in range(2))*UP for j in range(2)]
        o.q = (sum(float(g['cost'][i])*o.move[i]**2/2 for i in range(2)) + max(float(g['kappa'][1-i])*o.move[1-i]*pipe[1-i] for i in range(2)))*UP
        x = o.q*o.gain**2*o.res*UP
        o.kappa = 4*x*UP
        o.ok = o.kappa < 1
        if o.ok:
            o.s = min(2*o.res, 2*o.res/(1+math.sqrt(1-o.kappa))*UP)       # root of s = E + q G^2 s^2
            o.slope = o.gain*o.s*UP                                        # ||A w||
            o.err_u = [m*o.slope*UP for m in o.move]
            o.err_v = [o.slope/fl(r, -1)*UP for r in g['discount']]
        return o.kappa


def simplex_max(M, tol=1e-4):
    """Upper bound for y'My over the simplex, M symmetric: Bernstein coefficients on bisected subsimplices."""
    n = len(M); best = float(np.diag(M).max()); stack = [np.eye(n)]; bound = best
    count = 0
    while stack:
        V = stack.pop(); B = V@M@V.T; top = float(B.max())
        best = max(best, float(np.diag(B).max()))
        count += 1
        if top <= best + tol or count > 20000: bound = max(bound, top); continue
        d = ((V[:, None]-V[None])**2).sum(-1); i, j = np.unravel_index(d.argmax(), d.shape); mid = (V[i]+V[j])/2
        for a in (i, j): W = V.copy(); W[a] = mid; stack.append(W)
    return max(bound, best+tol)*UP


# ---------------------------------------------------------------- reading the certificates
def load(path): return json.load(gzip.open(path, 'rt') if path.endswith('.gz') else open(path))

def game(cert): return {k: [Q(x) for x in v] for k, v in cert['parameters'].items() if k != 'beta'}

def cell_from(cert):
    E = np.array(cert['exponents'], dtype=int); nt = E.shape[1]-4
    if nt == 0: E = np.c_[E, np.zeros((len(E), 2), int)]
    assert len({tuple(e) for e in E.tolist()}) == len(E), "a repeated exponent"
    s, si = uniq(E[:, :4]); t, ti = uniq(E[:, 4:])
    P = []
    for row in cert['value']:
        a = [int(x) for x in row]; assert max(map(abs, a)) < 2**53
        C = np.zeros((len(s), len(t))); C[si, ti] = np.array(a, dtype=float)*2.0**-cert['denominator_bits']
        P.append(Poly(s, t, C, 0.0))
    beta = [Q(x) for x in cert['parameters']['beta']]
    if nt:
        mv = cert['moves']; assert [sorted(m) for m in mv] == [['beta'], ['beta']] and Q(mv[0]['beta'][1]) == 0 == Q(mv[1]['beta'][0])
        width = [Q(mv[j]['beta'][j]) for j in range(2)]
    else: width = [Q(0), Q(0)]
    c = Cell(game(cert), beta, width, [Q(x) for x in cert['center']], [Q(x) for x in cert['radii']], P)
    c.box = [(Q(a), Q(b)) for a, b in cert['box']]; c.name = cert['name']
    if 'tile' in cert: c.tile = [Q(x) for x in cert['tile']]
    return c


# ---------------------------------------------------------------- ranges on boxes
class Dense:
    """Range of a polynomial on a product box by re-expansion about the midpoint, plus `extra` for the unknown part."""
    def __init__(d, p):
        n = [int(x)+1 for x in p.s.max(0)] + [int(x)+1 for x in p.t.max(0)]
        c = np.zeros(n)
        S = np.repeat(p.s, len(p.t), 0); T = np.tile(p.t, (len(p.s), 1))
        np.add.at(c, tuple(np.c_[S, T].T), p.C.ravel())
        d.c, d.err, d.norm = c, p.err, float(np.abs(c).sum())*UP
    def __call__(d, box):
        c = d.c
        for v in (4, 5, 0, 1, 2, 3):
            lo, hi = box[v]                       # floats, outward
            m = 0.5*(lo+hi); h = uq(uq(max(hi-m, m-lo)))
            assert abs(m)+h <= 1+1e-12, 'range outside the polydisc'
            n = c.shape[v]; A = np.zeros((n, n))
            for p in range(n):
                for j in range(p+1): A[p, j] = math.comb(p, j)*m**(p-j)*h**j
            c = np.moveaxis(np.tensordot(A, c, axes=(0, v)), 0, v)
        mean = float(c.ravel()[0]); rad = (float(np.abs(c).sum()) - abs(mean))*UP + 1e-12*d.norm + d.err*(1+1e-6)
        rad = max(rad, 0.0) + 1e-15*abs(mean)
        return I(dn(mean-rad), uq(mean+rad))


START = (Q(1, 4), Q(1, 4), Q(0), Q(0))
SL = 2.0**-30


def existence(c, reach=(8.0, 16.0, 24.0)):
    """Own proof of Theorem 5(a) for one cell. Returns a dict of bounds; c.err_u then holds the action error."""
    for r in reach:
        c.inverse(r); c.fixed_point()
        if c.kappa < 0.3: break
    assert c.ok, f'4qG^2E = {c.kappa}'
    g = c.g
    # box: forward invariant under every action, strictly inside the polydisc
    speed = []
    for i in range(2):
        lo, hi = c.box[i]; assert 0 <= lo < hi <= 1 and c.box[2+i] == (0, 1)
        b = [c.beta[i]-c.width[i], c.beta[i]+c.width[i]]
        emin, emax = exp1(fl(min(Q(0), b[0]), -1), -1), exp1(fl(max(Q(0), b[1]), 1), 1)
        rise = g['growth'][i]*(1-lo)*Q(emin) - g['delta'][i]*lo; fall = g['delta'][i]*hi - g['growth'][i]*(1-hi)*Q(emax)
        assert rise > 0 and fall > 0, 'box not invariant'; speed.append(float(min(rise, fall)))
    assert all(c.c[l]-c.R[l] < c.box[l][0] and c.box[l][1] < c.c[l]+c.R[l] for l in range(4)), 'box not inside polydisc'
    X = [unit(c, l, I(*c.box[l])) for l in range(4)] + [(-1.0, 1.0)]*2
    c.D = [Dense(u) for u in c.u]
    margin = []
    for i in range(2):
        u = c.D[i](X); margin.append(min(dn(u.lo-c.err_u[i]*UP), dn(1-uq(u.hi+c.err_u[i]*UP))))
    assert min(margin) > 0, 'actions not interior'
    return dict(one=c.one, two=c.two, G=c.gain, E=c.res, q=c.q, kappa=c.kappa, err_u=c.err_u, err_v=c.err_v, margin=min(margin), speed=min(speed), mu=c.mu)

def unit(c, l, x):
    y = (x - c.c[l])/I(c.R[l]); return (y.lo, y.hi)

def prepare(c):
    """Exact float derivative tables of the known part of the policies."""
    c.D = [Dense(u) for u in c.u]
    c.dD = {}
    for i in range(2):
        e = c.u[i].err; known = Poly(c.u[i].s, c.u[i].t, c.u[i].C, 0.0)
        deg = int(max(known.s.max(), known.t.max()))+1
        for v in range(4): c.dD[i, v] = Dense(known.diff(v)); c.dD[i, v].err += deg*e*UP
        for j in range(2): c.dD[i, 4+j] = Dense(known.dtau(j)); c.dD[i, 4+j].err += deg*e*UP

def peak(rho, mus, ts, orders):
    """sup over integers n_v >= orders_v of prod (n_v t_v^(n_v-1) if order 1) / (rho + sum mu_v n_v), a bound for one derivative."""
    grids = []
    for t in ts:
        t = min(t*(1+1e-12), 1.0)
        assert t < 1
        N = int(t/(1-t))+3                       # n t^(n-1) falls from here on, and 1/(rho+mu n) falls too
        n = np.arange(1, N+1); grids.append((n, n*t**(n-1.0)))
    d = rho; num = 1.0
    if len(ts) == 1:
        n, a = grids[0]; return float((a/(rho+mus[0]*n)).max())*UP
    (n, a), (m, b) = grids
    return float((a[:, None]*b[None]/(rho+mus[0]*n[:, None]+mus[1]*m[None])).max())*UP

class Tile:
    def __init__(o, c, beta):
        """beta: two pairs of Fractions."""
        o.c, o.beta = c, [I(*b) for b in beta]
        o.tau = []
        for j in range(2):
            x = (I(*beta[j]) - c.beta[j])/I(c.width[j]) if c.width[j] else I(0)
            assert x.mag() <= 1+1e-12; o.tau.append((max(x.lo, -1.0), min(x.hi, 1.0)))
        o.rho = min(fl(x, -1) for x in c.g['discount'])
    def x(o, B): return [unit(o.c, l, B[l]) for l in range(4)] + o.tau
    def unknown(o, i, x, v=None):
        """Bound for |d_i| or |partial_v d_i| on the box x, from sum (rho+mu.e)|w_e| <= slope. Coordinates may touch the polydisc edge
        except the differentiated one; then the plain bound is used."""
        c = o.c; t = [max(abs(a), abs(b)) for a, b in x]; out = 0.0
        for k in range(2):                       # d_i = sum_k K_ik kappa_k/R_sk d w_k/d eta_sk ; the sum over k is a max over the l1 split
            s = 2+k; f = float(abs(c.K[i][k])*c.g['kappa'][k]/c.R[s])*UP
            ts = min(t[s], 1.0)
            if v is None: val = peak(o.rho, [c.mu[s]], [ts], None) if ts < .995 else 1/c.mu[s]*UP
            elif v >= 4:
                a = steep(t[v]); val = (peak(o.rho, [c.mu[s]], [ts], None) if ts < .995 else 1/c.mu[s]*UP)*a
            elif v == s: val = second(o.rho, c.mu[s], ts)
            else: val = peak(o.rho, [c.mu[s], c.mu[v]], [ts, t[v]], None) if ts < .995 else 1/c.mu[s]*steep(t[v])*UP
            out = max(out, f*val)
        return out*c.slope*UP
    def action(o, i, B):
        x = o.x(B); u = o.c.D[i](x); e = o.unknown(i, x); return I(dn(u.lo-e), uq(u.hi+e))
    def slope(o, i, v, B):
        x = o.x(B); y = o.c.dD[i, v](x); e = o.unknown(i, x, v)
        return I(dn(y.lo-e), uq(y.hi+e))/I(o.c.R[v] if v < 4 else o.c.width[v-4])
    def cap(o, i, s):
        g, d = o.c.g['growth'][i], o.c.g['delta'][i]; a = iexp(o.beta[i]*s)
        return I((I(a.lo)*g/(I(a.lo)*g+d)).lo, (I(a.hi)*g/(I(a.hi)*g+d)).hi)
    def squeeze(o, B=None, steps=40):
        B = list(B or [I(*b) for b in o.c.box])
        for n in range(steps):
            U = [o.action(i, B) for i in range(2)]
            S = [I(max(B[2+i].lo, U[i].lo-SL), min(B[2+i].hi, U[i].hi+SL)) for i in range(2)]
            C = [o.cap(i, S[i]) for i in range(2)]
            new = [I(max(B[i].lo, C[i].lo-SL), min(B[i].hi, C[i].hi+SL)) for i in range(2)] + S
            gain = max((b.hi-b.lo)-(x.hi-x.lo) for b, x in zip(B, new)); B = new
            if gain < 1e-5: break
        o.B = B; o.A = [[o.slope(i, v, B) for v in range(4)] for i in range(2)]; return B
    def rate(o):
        g = o.c.g; best = math.inf
        for w in np.linspace(.8, 5, 43):
            w = float(w); rows = []
            for i in range(2):
                a = iexp(o.beta[i]*o.B[2+i])*g['growth'][i]
                rows.append((-(a+g['delta'][i]) + I(w)*I((o.beta[i]*(1-o.B[i])*a).mag())).hi)
                r = o.A[i][2+i] - 1 + I(o.A[i][3-i].mag()) + (I(o.A[i][0].mag())+I(o.A[i][1].mag()))/I(w)
                rows.append((r*g['kappa'][i]).hi)
            best = min(best, max(rows))
        return -best
    def derivatives(o):
        B, A = o.B, o.A; r, s = B[:2], B[2:]
        z0 = [I(x) for x in START]
        u0 = [o.action(i, z0) for i in range(2)]
        u = [o.action(i, B).meet(B[2+i].lo, B[2+i].hi) for i in range(2)]
        v = [r[i]*(1-r[i]) for i in range(2)]
        M = [[I(1 if i == l else 0) - A[i][2+l] - A[i][l]*v[l]*o.beta[l] for l in range(2)] for i in range(2)]
        det = M[0][0]*M[1][1] - M[0][1]*M[1][0]
        L = [u[i]*(1-r[i]) for i in range(2)]; K = [L[i]/(u0[i]*Q(3, 4)) for i in range(2)]
        out = dict(L=L, K=K, u0=u0, u=u, r=r)
        for j in range(2):
            d = [o.slope(i, 4+j, B) + A[i][j]*v[j]*s[j] for i in range(2)]
            ds = [(M[1][1]*d[0] - M[0][1]*d[1])/det, (M[0][0]*d[1] - M[1][0]*d[0])/det]
            for i in range(2):
                out['dlnL', i, j] = ds[i]*(1/u[i] - r[i]*o.beta[i]) - (r[i]*s[i] if i == j else I(0))
                out['dlnK', i, j] = out['dlnL', i, j] - o.slope(i, 4+j, z0)/u0[i]
            out['dDiff', j] = K[0]*out['dlnK', 0, j] - K[1]*out['dlnK', 1, j]
            out['dLog', j] = out['dlnK', 0, j] - out['dlnK', 1, j]
        out['diff'] = K[0] - K[1]
        return out

def steep(t):
    t = t*(1+1e-12); assert t < 1; N = int(t/(1-t))+3; n = np.arange(1, N+1); return float((n*t**(n-1.0)).max())*UP

def second(rho, mu, t):
    """sup n(n-1)t^(n-2)/(rho+mu n): second derivative in the same coordinate."""
    assert t < 1; N = int(2/(1-t))+4; n = np.arange(2, N+1); return float((n*(n-1.0)*t**(n-2.0)/(rho+mu*n)).max())*UP


def shift_tau(P, tc, th):
    """P(eta, tc + th tau') as an exact float polynomial, and a bound for the l1 distance to the true re-expansion."""
    nt=[int(x)+1 for x in P.t.max(0)]; D=np.zeros([len(P.s)]+nt); D[(slice(None),)+tuple(P.t.T)]=P.C; norm=float(np.abs(D).sum())
    for j in range(2):
        m,h=float(tc[j]),float(th[j]); assert abs(tc[j])+th[j]<=1
        A=np.array([[math.comb(p,q)*m**(p-q)*h**q if q<=p else 0. for q in range(nt[j])] for p in range(nt[j])])
        D=np.moveaxis(np.tensordot(A,D,axes=(0,1+j)),0,1+j)
    t=np.argwhere(np.ones(nt,bool)); return Poly(P.s,t,D[(slice(None),)+tuple(t.T)],0.0), 1e-12*norm

def subcell(c, beta, blow=Q(4,3)):
    """Cell for the response rectangle beta, inside the parameter polydisc of c, with proof that it carries the same solution."""
    mid=[(a+b)/2 for a,b in beta]; half=[(b-a)/2*blow for a,b in beta]
    half=[min(h, c.beta[j]+c.width[j]-mid[j], mid[j]-c.beta[j]+c.width[j]) for j,h in enumerate(half)]
    tc=[(mid[j]-c.beta[j])/c.width[j] for j in range(2)]; th=[half[j]/c.width[j] for j in range(2)]
    ex=[shift_tau(P,tc,th) for P in c.P]
    d=Cell(c.g,mid,half,c.c,c.R,[e[0] for e in ex]); d.box=c.box
    for r in (8.0,16.0):
        d.inverse(r); d.fixed_point()
        if d.kappa<.5: break
    assert d.ok
    # ||A_d (V - P_d)|| <= max(1, mu_d/mu_c) ||A_c w|| + rounding; then ||L_d(V-P_d)|| <= E_d + q_d (that)^2 must be in the uniqueness ball
    f=max([1.0]+[d.mu[v]/c.mu[v]*UP for v in range(4)]); deg=int(c.P[0].s.sum(1).max())
    aw=(f*c.slope+sum(e[1] for e in ex)*(1+max(d.mu)*deg))*UP; s=(d.res+d.q*aw**2)*UP
    assert s < 1/(2*d.q*d.gain**2)*(1-1e-9), 'restriction not identified'
    prepare(d); d.D=[Dense(u) for u in d.u]; return d

def start_signs(t):
    """Derivatives in the responses of actions and values at z*."""
    c=t.c; z=[I(x) for x in START]; x=t.x(z); out={}
    for j in range(2):
        for i in range(2):
            out['dU0',i,j]=t.slope(i,4+j,z)
            y=Dense(Poly(c.P[i].s,c.P[i].t,c.P[i].C,0.0).dtau(j))(x); e=c.slope*steep(max(map(abs,x[4+j])))/t.rho*UP
            out['dV',i,j]=I(dn(y.lo-e),uq(y.hi+e))/I(c.width[j])
    for i in range(2): out['dVboth',i]=out['dV',i,0]+out['dV',i,1]
    return out

WANT={('dlnL',0,0):-1,('dlnL',1,1):-1,('dlnL',0,1):-1,('dlnL',1,0):-1,('dlnK',0,0):-1,('dlnK',1,1):-1,('dlnK',0,1):-1,('dlnK',1,0):-1,('dLog',0):-1,('dLog',1):1,('dDiff',0):-1,('dDiff',1):1,
 ('dU0',0,0):-1,('dU0',1,1):-1,('dU0',0,1):-1,('dU0',1,0):-1,('dV',0,0):-1,('dV',1,1):-1,('dV',0,1):1,('dV',1,0):1,('dVboth',0):1,('dVboth',1):1}


EXTRA={('dlnK',0,1),('dlnK',1,0)}      # reported, but no tile is split for them

def enclose(c, b, lev):
    """All quantities on the response rectangle b. Every admissible parameter polydisc gives a valid enclosure; they are intersected."""
    best, rate = None, -math.inf
    for blow in ([None] if lev == 0 else [None, Q(4), Q(2), Q(4,3)]):
        try: d=c if blow is None else subcell(c,b,blow)
        except AssertionError: continue
        t=Tile(d,b); t.squeeze(); rate=max(rate,t.rate()); v=t.derivatives(); v.update(start_signs(t))
        if best is None: best=v
        else:
            for a,x in v.items(): best[a]=x.meet(best[a].lo,best[a].hi) if isinstance(x,I) else [p.meet(q.lo,q.hi) for p,q in zip(x,best[a])]
    assert rate>0, 'no contraction'
    return best, rate

def study(cert, depth):
    c=cell_from(cert); e=existence(c); prepare(c); x,y,h=c.tile; todo=[([(x-h,x+h),(y-h,y+h)],0)]; leaves=[]
    while todo:
        b,lev=todo.pop(); v,r=enclose(c,b,lev); sign={a:(v[a].hi<0 if w<0 else v[a].lo>0) for a,w in WANT.items()}
        if all(x for a,x in sign.items() if a not in EXTRA) or lev>=depth:
            leaves.append(dict(beta=[[str(q) for q in p] for p in b],contraction_rate=r,undecided=['_'.join(map(str,a)) for a in WANT if not sign[a]],
                kept=[[q.lo,q.hi] for q in v['K']],difference=[v['diff'].lo,v['diff'].hi],**{'_'.join(map(str,a)):[v[a].lo,v[a].hi] for a in WANT}))
        else:
            m=[(p[0]+p[1])/2 for p in b]; todo+=[([(b[0][0],m[0]) if i else (m[0],b[0][1]),(b[1][0],m[1]) if j else (m[1],b[1][1])],lev+1) for i in(0,1) for j in(0,1)]
    return dict(cell=c.name,one_step=e['one'],two_step=e['two'],inverse_bound=e['G'],residual_norm=e['E'],quadratic_constant=e['q'],contraction=e['kappa'],action_margin=e['margin'],action_error=e['err_u'],value_error=e['err_v'],parts=leaves)

TABLE = dict(growth=['3/25','1/10'], delta=['2/25','7/100'], kappa=['1/2']*2, discount=['1/5']*2, a=['4/5']*2, damage=['1/2']*2, cost=['1']*2, h=['1/20']*2, b=['1/5']*2, q=['3/20']*2)

def check_inputs(cells):
    """The file must state the baseline game, hold the start state in every box, and its tiles must cover [-.7,.7]^2 exactly once."""
    for c in cells:
        assert game(c) == {k:[Q(x) for x in v] for k,v in TABLE.items()}, 'not the baseline primitives'
        assert all(Q(l)<=z<=Q(u) for z,(l,u) in zip(START,c['box'])), 'start outside the box'
    T=[[Q(x) for x in c['tile']] for c in cells]
    assert all(abs(t[j])+t[2]<=Q(7,10) for t in T for j in range(2)) and sum(4*t[2]**2 for t in T)==Q(14,10)**2, 'tiles do not fill the square'
    assert not any(all(abs(T[i][j]-T[k][j])<T[i][2]+T[k][2] for j in range(2)) for i in range(len(T)) for k in range(i)), 'tiles overlap'

def main(argv=None):
    ap=argparse.ArgumentParser(description=__doc__.split('\n')[0]); ap.add_argument('file'); ap.add_argument('--json'); ap.add_argument('--only',type=int,nargs='*'); ap.add_argument('--depth',type=int,default=3)
    a=ap.parse_args(argv)
    if not __debug__: sys.exit('every inequality here is an assert statement: do not run with python -O')
    cells=load(a.file)['certificates']; check_inputs(cells); ks=a.only if a.only is not None else range(len(cells)); out=[]; t0=time.time()
    for k in ks:
        r=study(cells[k],a.depth); r['index']=k; out.append(r); und={}
        for l in r['parts']:
            for u in l['undecided']: und[u]=und.get(u,0)+1
        print(k,r['cell'],'4qG^2E %.3f'%r['contraction'],'parts',len(r['parts']),'d(K1-K2)/db1 <= %.4f'%max(l['dDiff_0'][1] for l in r['parts']),'d(K1-K2)/db2 >= %.4f'%min(l['dDiff_1'][0] for l in r['parts']),'undecided',und,'%ds'%(time.time()-t0),flush=True)
    P=[l for r in out for l in r['parts']]; tab={}
    for w,s in WANT.items():
        n='_'.join(map(str,w)); bad=sum(n in l['undecided'] for l in P); tab[n]=dict(sign=s,undecided_parts=bad,lowest=min(l[n][0] for l in P),highest=max(l[n][1] for l in P)); print(n,tab[n])
    good=not any(tab[n]['undecided_parts'] for n in ('dDiff_0','dDiff_1','dlnL_0_0','dlnL_1_1','dlnK_0_0','dlnK_1_1'))
    print('cells',len(out),'parts',len(P),'slowest contraction rate',min(l['contraction_rate'] for l in P),'theorem 5 with the ordinary difference:',good)
    if a.json: json.dump(dict(summary=tab,cells=out,passed=good),open(a.json,'w'),indent=0)
    return 0 if good else 1

if __name__=='__main__':
    sys.exit(main())
