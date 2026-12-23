"""Search for every smooth interior equilibrium candidate at a rest point.

If policies are interior and the value pair is three times differentiable near a rest
state z*, then F(z*) = 0 removes third derivatives, so z*, the gradients and the
Hessians solve a closed polynomial system: 4 + 8 + 20 = 32 equations in 32 unknowns.
Each root is a candidate only. A search over random starts cannot prove that all
roots were found.
"""

import numpy as np

SYM = [(a, b) for a in range(4) for b in range(a, 4)]


class Jet:
    """Value, gradient and Hessian in the four states."""

    __slots__ = ("v", "g", "h")

    def __init__(self, v, g=None, h=None):
        self.v, self.g, self.h = v, np.zeros(4) if g is None else g, np.zeros((4, 4)) if h is None else h

    def __add__(self, o):
        o = o if isinstance(o, Jet) else Jet(o)
        return Jet(self.v + o.v, self.g + o.g, self.h + o.h)
    __radd__ = __add__

    def __mul__(self, o):
        o = o if isinstance(o, Jet) else Jet(o)
        x = np.outer(self.g, o.g)
        return Jet(self.v * o.v, self.v * o.g + o.v * self.g, self.v * o.h + o.v * self.h + x + x.T)
    __rmul__ = __mul__

    def __neg__(self):
        return self * -1.

    def __sub__(self, o):
        return self + (-o if isinstance(o, Jet) else -o)

    def __rsub__(self, o):
        return -self + o


def expj(x):
    e = np.exp(x.v)
    return Jet(e, e * x.g, e * (x.h + np.outer(x.g, x.g)))


def unpack(y):
    z, p, W = y[:4], y[4:12].reshape(2, 4), np.zeros((2, 4, 4))
    for i in range(2):
        for (a, b), x in zip(SYM, y[12 + 10 * i:22 + 10 * i]):
            W[i, a, b] = W[i, b, a] = x
    return z, p, W


def residual(c, y):
    """Rest-state, first- and second-order conditions. Index 0 is the U.S. as initiator."""
    z, p, W = unpack(y)
    x = [Jet(z[l], np.eye(4)[l]) for l in range(4)]
    grad = [[Jet(p[i, l], W[i, l].copy()) for l in range(4)] for i in range(2)]
    det = c["cost"][0] * c["cost"][1] - c["q"][0] * c["q"][1]
    d = [c["a"][i] * (1 - x[i]) + c["kappa"][i] * grad[i][2 + i] for i in range(2)]
    u = [(c["cost"][1 - i] * d[i] + c["q"][i] * d[1 - i]) * (1 / det) for i in range(2)]
    F = [c["growth"][i] * (1 - x[i]) * expj(c["beta"][i] * x[2 + i]) - c["delta"][i] * x[i] for i in range(2)] + [c["kappa"][i] * (u[i] - x[2 + i]) for i in range(2)]
    out = [f.v for f in F]
    second = []
    for i in range(2):
        j = 1 - i
        flow = c["a"][i] * (1 - x[i]) * u[i] - c["damage"][i] * (1 - x[j]) * u[j] - .5 * c["cost"][i] * u[i] * u[i] - .5 * c["h"][i] * x[2 + j] * x[2 + j] \
            + c["b"][i] * x[j] + c["q"][i] * u[0] * u[1]
        # V itself has gradient p and Hessian W; F.grad V needs third derivatives only where F = 0
        total = Jet(0., c["discount"][i] * p[i], c["discount"][i] * W[i]) - flow
        for l in range(4):
            total = total - F[l] * grad[i][l]
        out += list(total.g)
        second += [total.h[a, b] for a, b in SYM]
    return np.array(out + second), np.array([v.v for v in u]), np.array([f.g for f in F])


def newton(c, y, steps=80):
    for _ in range(steps):
        f = residual(c, y)[0]
        if not np.isfinite(f).all() or np.abs(y).max() > 1e4:
            return None
        if np.abs(f).max() < 1e-11:
            return y
        J = np.array([(residual(c, y + h)[0] - residual(c, y - h)[0]) / 2e-6 for h in 1e-6 * np.eye(32)]).T
        try:
            move = np.linalg.solve(J, -f)
        except np.linalg.LinAlgError:
            return None
        y = y + move * min(1., 3 / np.abs(move).max())
    return None


def search(c, tries, seed):
    """Distinct roots with a rest state inside the state cube, with their classification."""
    rng, found = np.random.default_rng(seed), []
    for k in range(tries):
        scale = 10**rng.uniform(-1, 1.3)
        y = newton(c, np.r_[rng.uniform(0, 1, 4), scale * rng.normal(size=28)])
        if y is None or any(np.abs(y - x["y"]).max() < 1e-5 * (1 + np.abs(y).max()) for x in found):
            continue
        _, u, A = residual(c, y)
        found.append(dict(y=y, actions=u, inside=bool(np.all((y[:4] > 0) & (y[:4] < 1)) and np.all((u > 0) & (u < 1))), eigenvalues=np.linalg.eigvals(A)))
    return found
