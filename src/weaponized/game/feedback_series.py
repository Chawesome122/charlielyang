"""Higher-order polynomial feedback expansion around zero induced response.

V(z; t) = V_0(z) + t V_1(z) + ... along beta = t * direction. Order n has
degree at most n + 2 and solves one finite linear system. Coefficients are
floating point here; ``SeriesProfile`` converts a truncation to rationals, and
the existing outward-rounded routine certifies that exact polynomial profile.
"""

from math import factorial

import numpy as np
from scipy.linalg import lu_factor, lu_solve
import sympy as sp

from .feedback_linearization import cross_values
from .joint_feedback_correction import _VARIABLES, _basis, _poly


def _clean(p):
    return {e: v for e, v in p.items() if v != 0}


def _add(*terms):
    out = {}
    for scale, p in terms:
        for e, v in p.items():
            out[e] = out.get(e, 0) + scale * v
    return _clean(out)


def _mul(p, q):
    out = {}
    if len(p) > len(q):
        p, q = q, p
    for (a, b, c, d), v in p.items():
        for (e, f, g, h), w in q.items():
            key = a + e, b + f, c + g, d + h
            out[key] = out.get(key, 0) + v * w
    return out


def _diff(p, j):
    return {e[:j] + (e[j] - 1,) + e[j + 1:]: v * e[j] for e, v in p.items() if e[j]}


def _float(poly):
    return {e: float(v) for e, v in poly.as_dict().items()}


class ResponseSeries:
    def __init__(self, game, direction=(1., 1.), order=6):
        self.game, self.direction = game, tuple(map(float, direction))
        f0 = [_float(f) for f in game.f0]
        cross = [_float(c) for c in cross_values(game)]
        reaction = np.array(sp.Matrix([[game.cost[0], -game.q[0]], [-game.q[1], game.cost[1]]]).inv(), float)
        kappa, rho = np.array(game.kappa, float), np.array(game.discount, float)
        cost, q = np.array(game.cost, float), np.array(game.q, float)
        state = [_float(s) for s in game.state]
        values = [[_float(v) for v in game.v0]]
        controls = [[_float(u) for u in game.stage]]
        gain = []  # t^k coefficient of g_i exp(beta_i s_i)(1-r_i)
        for i in range(2):
            idle, power, terms = _add((1., {(0, 0, 0, 0): 1.}), (-1., state[i])), {(0, 0, 0, 0): float(game.growth[i])}, [None]
            for k in range(1, order + 1):
                power = _mul(power, state[2 + i])
                terms.append(_add((self.direction[i]**k / factorial(k), _mul(power, idle))))
            gain.append(terms)
        self.condition = []
        for n in range(1, order + 1):
            basis = _basis(n + 2)
            index = {e: i for i, e in enumerate(basis)}
            size = len(basis)
            matrix = np.zeros((2 * size, 2 * size))
            for col, e in enumerate(basis):
                unit = {e: 1.}
                for i in range(2):
                    matrix[i * size + col, i * size + col] += rho[i]
                for l in range(4):
                    d = _diff(unit, l)
                    if not d:
                        continue
                    for key, v in _mul(d, f0[l]).items():
                        for i in range(2):
                            matrix[i * size + index[key], i * size + col] -= v
                    if l >= 2:
                        k = l - 2
                        for i in range(2):
                            for key, v in _mul(d, cross[i]).items():
                                matrix[i * size + index[key], k * size + col] -= v * reaction[1 - i, k] * kappa[k]
            rhs = np.zeros(2 * size)
            for i in range(2):
                j, source = 1 - i, []
                for k in range(1, n + 1):
                    source += [(1., _mul(gain[l][k], _diff(values[n - k][i], l))) for l in range(2)]
                for m in range(1, n):
                    source += [(kappa[l], _mul(controls[m][l], _diff(values[n - m][i], 2 + l))) for l in range(2)]
                    source += [(-cost[i] / 2, _mul(controls[m][i], controls[n - m][i])), (q[i], _mul(controls[m][i], controls[n - m][j]))]
                for e, v in _add(*source).items():
                    rhs[i * size + index[e]] = v
            factor = lu_factor(matrix)
            x = lu_solve(factor, rhs)
            x += lu_solve(factor, rhs - matrix @ x)
            value = [_clean(dict(zip(basis, x[i * size:(i + 1) * size]))) for i in range(2)]
            slope = [_add((kappa[i], _diff(value[i], 2 + i))) for i in range(2)]
            values.append(value)
            controls.append([_add((reaction[i, 0], slope[0]), (reaction[i, 1], slope[1])) for i in range(2)])
            self.condition.append(float(np.max(abs(matrix @ x - rhs))))
        self.values, self.controls = values, controls

    def truncated(self, t, order, what="values"):
        rows = getattr(self, what)
        return [_add(*[(t**n, rows[n][i]) for n in range(order + 1)]) for i in range(2)]


def evaluate(p, points):
    """Evaluate a coefficient dictionary at rows of centered states."""
    x = np.asarray(points, float)
    top = max(max(e) for e in p) if p else 0
    powers = np.stack([x**k for k in range(top + 1)])
    return sum(v * powers[e[0], :, 0] * powers[e[1], :, 1] * powers[e[2], :, 2] * powers[e[3], :, 3] for e, v in p.items())


class SeriesProfile:
    """Expose a rationalized truncation to the existing certificate routine."""

    def __init__(self, series, t, order, digits=16):
        self._game = series.game
        scale = 10**digits

        def exact(p):
            return _poly(sp.S.Zero) + sp.Poly.from_dict({e: sp.Rational(round(v * scale), scale) for e, v in p.items()} or {(0, 0, 0, 0): 0},
                                                       *_VARIABLES, domain=sp.QQ)

        self._controls = tuple(exact(p) for p in series.truncated(t, order, "controls"))
        self._value = tuple(exact(p) for p in series.truncated(t, order, "values"))

    def __getattr__(self, name):
        return getattr(self._game, name)

    def profile(self, beta, *, use_correction=True):
        return self._controls, self._value

    def refine_value(self, beta, *, use_correction):
        return self._value
