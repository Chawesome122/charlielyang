"""Comparative statics read off verified equilibrium certificates.

Interval results use exact rationals and the certified error of the unknown analytic
part. Trajectories are ordinary numerical solutions and are named as such.
"""

from fractions import Fraction as Q
from math import comb

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

START = (Q(1, 4), Q(1, 4), Q(0), Q(0))
CAUCHY = Q(27, 16)                 # sup over k of k (3/4)^(k-1)


def response_polynomials(evaluator, state=START):
    """Values and actions at one state as polynomials in the cell coordinates tau."""
    y = [(Q(x) - m) / r for x, m, r in zip(state, evaluator.center, evaluator.radii)]

    def collapse(coefficients, exponents):
        out = {}
        for a, e in zip(coefficients, exponents):
            if a:
                x = Q(int(a), 2**50)
                for b, n in zip(y, e[:4]):
                    x *= b**n
                out[e[4:]] = out.get(e[4:], Q(0)) + x
        return out
    n = len(evaluator.moves)
    zero = (0,) * n
    values = [collapse(evaluator.value[i], evaluator.exponents) for i in range(2)]
    demand = []
    for k in range(2):
        d = {e: a * evaluator.c["kappa"][k] / evaluator.radii[2 + k] for e, a in collapse(evaluator.pipe[k][1], evaluator.pipe[k][0]).items()}
        d[zero] = d.get(zero, Q(0)) + evaluator.c["a"][k] * (1 - Q(state[k]))
        demand.append(d)
    keys = sorted(set(demand[0]) | set(demand[1]))
    actions = [{e: sum(evaluator.K[i][k] * demand[k].get(e, Q(0)) for k in range(2)) for e in keys} for i in range(2)]
    return values, actions


def derivative(p, weights):
    """Directional derivative sum_j weights_j d/dtau_j."""
    out = {}
    for e, a in p.items():
        for j, w in enumerate(weights):
            if w and e[j]:
                f = e[:j] + (e[j] - 1,) + e[j + 1:]
                out[f] = out.get(f, Q(0)) + a * e[j] * w
    return out


def tile_range(p, reach, parts=3):
    """Exact enclosure of a polynomial in two variables on |tau_j| <= reach, by re-expansion on sub-tiles."""
    lows, highs, half = [], [], reach / parts
    for a in range(parts):
        for b in range(parts):
            m = [-reach + half * (2 * a + 1), -reach + half * (2 * b + 1)]
            shifted = {}
            for (i, j), x in p.items():
                for k in range(i + 1):
                    for l in range(j + 1):
                        shifted[k, l] = shifted.get((k, l), Q(0)) + x * comb(i, k) * comb(j, l) * m[0]**(i - k) * m[1]**(j - l)
            mean = shifted.pop((0, 0), Q(0))
            spread = sum(abs(x) * half**sum(e) for e, x in shifted.items())
            lows.append(mean - spread)
            highs.append(mean + spread)
    return min(lows), max(highs)


def response_slopes(evaluator, widths, reach=Q(3, 4)):
    """Certified ranges over a tile for derivatives of start values and actions in the two responses."""
    values, actions = response_polynomials(evaluator)
    directions = {"beta_target_china": (1 / widths[0], 0), "beta_target_us": (0, 1 / widths[1]), "both": (1 / widths[0], 1 / widths[1])}
    out = {}
    for label, w in directions.items():
        for name, group, errors in (("value", values, evaluator.value_error), ("action", actions, evaluator.action_error)):
            for i, actor in enumerate(("us", "china")):
                lo, hi = tile_range(derivative(group[i], w), reach)
                extra = CAUCHY * errors[i] * sum(w)
                out[f"{name}_{actor}", label] = lo - extra, hi + extra
    return out


def steady_state(evaluator, exp_bounds):
    """Certified box around an interior steady state of the exact equilibrium, and leverage there.

    The map s -> u(r(s), s) sends the returned pipeline box into itself, so Brouwer's
    theorem gives a steady state. This does not prove that paths converge to it.
    """
    c, R, K = evaluator.c, evaluator.radii, evaluator.K
    g, delta, beta, kappa = c["growth"], c["delta"], c["beta"], c["kappa"]

    def capability(i, lo, hi):
        ends = []
        for s in (lo, hi):
            a, b = exp_bounds(beta[i] * s)
            ends += [g[i] * a / (g[i] * a + delta[i]), g[i] * b / (g[i] * b + delta[i])]
        return min(ends), max(ends)
    short = lambda x: Q(round(x * 2**60), 2**60)
    s = [Q(2, 5), Q(2, 5)]
    for _ in range(40):
        r = [short(sum(capability(i, s[i], s[i])) / 2) for i in range(2)]
        s = [short(sum(a) / 2) for a in evaluator([*r, *s])[1]]
    r = [short(sum(capability(i, s[i], s[i])) / 2) for i in range(2)]
    centre = evaluator([*r, *s])[1]
    # Lipschitz constants of the known polynomial policy, valid on the whole polydisc
    slope = [[Q(0)] * 4 for _ in range(2)]
    for k in range(2):
        exponents, coefficients = evaluator.pipe[k]
        for l in range(4):
            total = sum((abs(a) * e[l] for a, e in zip(coefficients, exponents)), 0)
            for i in range(2):
                slope[i][l] += abs(K[i][k]) * kappa[k] / R[2 + k] * Q(total, 2**50) / R[l]
        for i in range(2):
            slope[i][k] += abs(K[i][k]) * c["a"][k]
    loose = [max(b - s[i], s[i] - a) + sum(slope[i][k] * Q(1, 2**50) for k in range(2)) for i, (a, b) in enumerate(centre)]
    # |dr/ds| <= |beta|/4 for the logistic map
    lipschitz = max(sum(slope[i][2 + k] + slope[i][k] * abs(beta[k]) / 4 for k in range(2)) for i in range(2))
    if lipschitz >= 1:
        return None
    radius = max(loose) / (1 - lipschitz)
    pipes = [(x - radius, x + radius) for x in s]
    caps = [capability(i, *pipes[i]) for i in range(2)]
    if any(a < lo or b > hi for (a, b), (lo, hi) in zip(caps + pipes, evaluator.box)):
        return None
    leverage = [(pipes[i][0] * (1 - caps[i][1]), pipes[i][1] * (1 - caps[i][0])) for i in range(2)]
    return dict(capabilities=caps, pipelines=pipes, leverage=leverage, lipschitz=lipschitz)


def quotient(a, b):
    return a[0] / b[1], a[1] / b[0]


class Policy:
    """Floating-point evaluation of a certificate polynomial, for ordinary numerical paths."""

    def __init__(self, evaluator, tau=()):
        f = float
        self.c = {k: np.array([f(x) for x in v]) for k, v in evaluator.c.items()}
        for m, t in zip(evaluator.moves, tau):
            for name, pair in m.items():
                self.c[name] = self.c[name] + t * np.array([f(x) for x in pair])
        self.center, self.radii = np.array(evaluator.center, float), np.array(evaluator.radii, float)
        self.K, self.terms = np.array(evaluator.K, float), []
        for exponents, coefficients in evaluator.pipe:
            e = np.array(exponents, dtype=int).reshape(-1, 4 + len(evaluator.moves))
            a = np.array([int(x) / 2**50 for x in coefficients])
            if len(tau):
                a = a * np.prod(np.array(tau, float)**e[:, 4:], 1)
            self.terms.append((a, e[:, :4]))

    def __call__(self, z):
        y = (np.asarray(z) - self.center) / self.radii
        powers = y[None]**np.arange(24)[:, None]
        push = [a @ (powers[e[:, 0], 0] * powers[e[:, 1], 1] * powers[e[:, 2], 2] * powers[e[:, 3], 3]) for a, e in self.terms]
        c = self.c
        return self.K @ [c["a"][i] * (1 - z[i]) + c["kappa"][i] / self.radii[2 + i] * push[i] for i in range(2)]

    def drift(self, t, z):
        c, u = self.c, self(z)
        return np.r_[c["growth"] * (1 - z[:2]) * np.exp(c["beta"] * z[2:]) - c["delta"] * z[:2], c["kappa"] * (u - z[2:])]

    def path(self, times, start=(.25, .25, 0, 0)):
        s = solve_ivp(self.drift, (0, times[-1]), start, t_eval=times, rtol=1e-9, atol=1e-11, method="DOP853")
        z = s.y.T
        return z, np.array([self(x) for x in z])

    def long_run(self):
        """Interior rest point of the numerical policy."""
        s = np.array([.4, .4])
        for _ in range(200):
            e = self.c["growth"] * np.exp(self.c["beta"] * s)
            r = e / (e + self.c["delta"])
            new = self(np.r_[r, s])
            if np.abs(new - s).max() < 1e-13:
                break
            s = new
        return r, s


def retention(policy, times=(0, 10, 20, 200), start=(.25, .25, 0, 0)):
    z, u = policy.path(list(times), start)
    leverage = u * (1 - z[:, :2])
    return z, u, leverage / leverage[0]


def tie_response(find_policy, fixed, bracket=(-.7, .7)):
    """Rival-side response at which both actors keep the same long-run share of leverage."""
    def gap(x):
        p = find_policy(fixed, x)
        r, s = p.long_run()
        level = s * (1 - r) / (p(np.array([.25, .25, 0, 0])) * .75)
        return level[0] - level[1]
    a, b = gap(bracket[0]), gap(bracket[1])
    return brentq(gap, *bracket, xtol=1e-6) if a * b < 0 else None
