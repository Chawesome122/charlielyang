"""WITHDRAWN. Kept for the record. No current result uses this module.

The derivation below is wrong. Differentiating player i's equation twice at rest leaves
C_i d_ab u_j, the curvature of the RIVAL's policy, which contains third derivatives of the
values. ``residual`` drops it, so its roots solve a quadratic truncation of the game and are
not equilibrium candidates. certificates/verify_curvature.py encloses the omitted term.

Original text: search for every smooth interior equilibrium candidate at a rest point.

If policies are interior and the value pair is three times differentiable near a rest
state z*, then F(z*) = 0 removes third derivatives, so z*, the gradients and the
Hessians solve a closed polynomial system: 4 + 8 + 20 = 32 equations in 32 unknowns.
Each root is a candidate only. A search over random starts cannot prove that all
roots were found.
"""

import numpy as np

SYM = [(a, b) for a in range(4) for b in range(a, 4)]


class Jet:
    """Value, gradient and Hessian in the four states, for a batch of points."""

    __slots__ = ("v", "g", "h")

    def __init__(self, v, g=None, h=None):
        self.v = v = np.asarray(v, float)
        self.g, self.h = np.zeros(v.shape + (4,)) if g is None else g, np.zeros(v.shape + (4, 4)) if h is None else h

    def __add__(self, o):
        o = o if isinstance(o, Jet) else Jet(o)
        return Jet(self.v + o.v, self.g + o.g, self.h + o.h)
    __radd__ = __add__

    def __mul__(self, o):
        if not isinstance(o, Jet):
            return Jet(self.v * o, self.g * o, self.h * o)
        x = self.g[..., :, None] * o.g[..., None, :]
        a, b = self.v[..., None], o.v[..., None]
        return Jet(self.v * o.v, a * o.g + b * self.g, a[..., None] * o.h + b[..., None] * self.h + x + np.swapaxes(x, -1, -2))
    __rmul__ = __mul__

    def __neg__(self):
        return self * -1.

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return -self + o


def expj(x):
    e = np.exp(x.v)
    return Jet(e, e[..., None] * x.g, e[..., None, None] * (x.h + x.g[..., :, None] * x.g[..., None, :]))


def unpack(y):
    y = np.atleast_2d(y)
    W = np.zeros((len(y), 2, 4, 4))
    for i in range(2):
        for k, (a, b) in enumerate(SYM):
            W[:, i, a, b] = W[:, i, b, a] = y[:, 12 + 10 * i + k]
    return y[:, :4], y[:, 4:12].reshape(-1, 2, 4), W


def residual(c, y):
    """Rest-state, first- and second-order conditions for a batch (n, 32). Index 0 is the U.S. as initiator."""
    z, p, W = unpack(y)
    one = np.ones(len(z))
    x = [Jet(z[:, l], one[:, None] * np.eye(4)[l]) for l in range(4)]
    grad = [[Jet(p[:, i, l], W[:, i, l]) for l in range(4)] for i in range(2)]
    det = c["cost"][0] * c["cost"][1] - c["q"][0] * c["q"][1]
    d = [c["a"][i] * (1 - x[i]) + c["kappa"][i] * grad[i][2 + i] for i in range(2)]
    u = [(c["cost"][1 - i] * d[i] + c["q"][i] * d[1 - i]) * (1 / det) for i in range(2)]
    F = [c["growth"][i] * (1 - x[i]) * expj(c["beta"][i] * x[2 + i]) - c["delta"][i] * x[i] for i in range(2)] + [c["kappa"][i] * (u[i] - x[2 + i]) for i in range(2)]
    out, second = [f.v for f in F], []
    for i in range(2):
        j = 1 - i
        flow = c["a"][i] * (1 - x[i]) * u[i] - c["damage"][i] * (1 - x[j]) * u[j] - .5 * c["cost"][i] * u[i] * u[i] - .5 * c["h"][i] * x[2 + j] * x[2 + j] \
            + c["b"][i] * x[j] + c["q"][i] * u[0] * u[1]
        # V has gradient p and Hessian W. F . grad V needs third derivatives only in products with F = 0
        total = Jet(0 * one, c["discount"][i] * p[:, i], c["discount"][i] * W[:, i]) - flow
        for l in range(4):
            total = total - F[l] * grad[i][l]
        out += [total.g[:, l] for l in range(4)]
        second += [total.h[:, a, b] for a, b in SYM]
    return np.array(out + second).T, np.array([v.v for v in u]).T, np.stack([f.g for f in F], 1)


def newton(c, y, steps=80):
    """Damped Newton from every start at once. Returns the starts that converged."""
    y, done = y.copy(), []
    for _ in range(steps):
        with np.errstate(all="ignore"):
            f = residual(c, y)[0]
        size = np.abs(f).max(1)
        done += list(y[size < 1e-11])
        keep = np.isfinite(f).all(1) & (np.abs(y).max(1) < 1e4) & ~(size < 1e-11)
        y, f = y[keep], f[keep]
        if not len(y):
            break
        h = 1e-6 * np.eye(32)
        with np.errstate(all="ignore"):
            pair = [residual(c, (y[:, None] + s * h).reshape(-1, 32))[0].reshape(len(y), 32, 32) for s in (1, -1)]
        J = np.swapaxes(pair[0] - pair[1], 1, 2) / 2e-6
        ok = np.isfinite(J).all((1, 2)) & (np.linalg.slogdet(np.where(np.isfinite(J), J, 0))[0] != 0)
        y, f, J = y[ok], f[ok], J[ok]
        if not len(y):
            break
        move = np.linalg.solve(J, -f[..., None])[..., 0]
        y = y + move * np.minimum(1, 3 / np.maximum(np.abs(move).max(1), 1e-300))[:, None]
    return done


def search(c, tries, seed):
    """Distinct roots with their classification. ``inside``: rest state and actions strictly within their limits."""
    rng, found = np.random.default_rng(seed), []
    scale = 10**rng.uniform(-1, 1.3, tries)
    starts = np.hstack([rng.uniform(0, 1, (tries, 4)), scale[:, None] * rng.normal(size=(tries, 28))])
    for y in newton(c, starts):
        if any(np.abs(y - x["y"]).max() < 1e-5 * (1 + np.abs(y).max()) for x in found):
            continue
        _, u, A = residual(c, y)
        ev = np.linalg.eigvals(A[0])
        found.append(dict(y=y, actions=u[0], inside=bool(np.all((y[:4] > 0) & (y[:4] < 1)) and np.all((u > 0) & (u < 1))), eigenvalues=ev, stable=bool(ev.real.max() < 0)))
    return found
