"""Joint interior feedback perturbation and exact-arithmetic regret bounds."""

from dataclasses import dataclass
from itertools import product
from math import comb, factorial

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import minimize
import sympy as sp

from .primitives import dynamics, payoffs


def _rational(x):
    return sp.Rational(str(x))


_VARIABLES = sp.symbols("x y m n")
_CENTERED = tuple(sp.Poly(v, *_VARIABLES, domain=sp.QQ) for v in _VARIABLES)


def _poly(expr):
    return sp.Poly(expr, *_VARIABLES, domain=sp.QQ)


def _composition(e, x):
    return sp.prod(v**power for v, power in zip(x, e))


def _basis(n):
    return sorted((e for e in product(range(n + 1), repeat=4) if sum(e) <= n), key=lambda e: (sum(e), e))


def _coeff(poly, basis):
    if not poly.is_zero and poly.total_degree() > sum(basis[-1]):
        raise ValueError("Polynomial operator left its declared degree space")
    terms = poly.as_dict()
    return sp.Matrix([terms.get(e, 0) for e in basis])


def _directional_value(poly, field):
    return sum(poly.diff(v) * drift for v, drift in zip(_VARIABLES, field))


def _linear_map(operator, basis):
    return sp.Matrix.hstack(*(_coeff(operator(_composition(e, _CENTERED)), basis) for e in basis))


def _pass_through_value(flow, inverse, basis):
    return sum(a * _composition(e, _CENTERED) for a, e in zip(inverse @ _coeff(flow, basis), basis))


class JointCorrection:
    """Construct both coupled first-order controls on an interior state box.

    Every coefficient, linear solve and certified inequality uses rationals
    built from the printed canonical primitives. Runtime ODE checks evaluate
    the same candidate in floating point.
    """

    def __init__(self, p):
        self.p = p
        self.growth = g = tuple(map(_rational, (p.g_c, p.g_u)))
        self.delta = delta = tuple(map(_rational, (p.delta_c, p.delta_u)))
        self.kappa = kappa = tuple(map(_rational, (p.kappa_c, p.kappa_u)))
        self.discount = rho = tuple(map(_rational, (p.rho_u, p.rho_c)))
        self.a = a = tuple(map(_rational, (p.a_u, p.a_c)))
        self.damage = damage = tuple(map(_rational, (p.d_u, p.d_c)))
        self.cost = k = tuple(map(_rational, (p.k_u, p.k_c)))
        self.h = h = tuple(map(_rational, (p.h_u, p.h_c)))
        self.b = b = tuple(map(_rational, (p.b_u, p.b_c)))
        self.q = q = tuple(map(_rational, (p.q_u, p.q_c)))
        if abs(q[0] * q[1]) >= k[0] * k[1]:
            raise ValueError("The zero-response selector requires a strict contraction")
        reaction = sp.Matrix([[k[0], -q[0]], [-q[1], k[1]]]).inv()
        r_center = [g[i] / (g[i] + delta[i]) for i in range(2)]
        s_center = list(reaction @ sp.Matrix([a[i] * (1 - r_center[i]) for i in range(2)]))
        self.center = tuple(r_center + s_center)
        self.state = tuple(v + v0 for v, v0 in zip(_CENTERED, self.center))
        r, s = self.state[:2], self.state[2:]
        self.stage = tuple(sum(reaction[i, j] * a[j] * (1 - r[j]) for j in range(2)) for i in range(2))
        self.f0 = f0 = tuple(g[i] * (1 - r[i]) - delta[i] * r[i] for i in range(2)) + tuple(
            kappa[i] * (self.stage[i] - s[i]) for i in range(2)
        )
        self.rates = tuple(g[i] + delta[i] for i in range(2))
        quadratic, cubic = _basis(2), _basis(3)
        drift2 = _linear_map(lambda v: _directional_value(v, f0), quadratic)
        drift3 = _linear_map(lambda v: _directional_value(v, f0), cubic)
        inv2 = tuple((rate * sp.eye(len(quadratic)) - drift2).inv() for rate in rho)
        inv3 = tuple((rate * sp.eye(len(cubic)) - drift3).inv() for rate in rho)
        self.v0 = tuple(_pass_through_value(self.flow(i, self.stage), inv2[i], quadratic) for i in range(2))
        if any(not self.v0[i].diff(_VARIABLES[i + 2]).is_zero for i in range(2)):
            raise ArithmeticError("The stage value depends on the actor's own pipeline at zero response")

        switches = tuple(
            -damage[i] * (1 - r[1 - i]) + q[i] * self.stage[i] + kappa[1 - i] * self.v0[i].diff(_VARIABLES[3 - i])
            for i in range(2)
        )
        d = len(quadratic)
        operators = tuple((rho[i] + kappa[i]) * sp.eye(d) - drift2 for i in range(2))
        rivals = tuple(_linear_map(lambda v: switches[i] * v.diff(_VARIABLES[i + 2]), quadratic) for i in range(2))
        blocks = tuple((k[i] * operators[i] / kappa[i], -q[i] * operators[i] / kappa[i] - rivals[i]) for i in range(2))
        matrix = sp.BlockMatrix([[blocks[0][0], blocks[0][1]], [blocks[1][1], blocks[1][0]]]).as_explicit()
        # Exact inversion over QQ directly proves existence and uniqueness in this quadratic coefficient basis.
        inverse = matrix.inv(method="DM")
        self.first_order_equations = 2 * d
        alpha, values = [], []
        for direction in range(2):
            shock = tuple((g[i] * (1 - r[i]) * s[i]) if i == direction else _poly(0) for i in range(2))
            forcing = tuple(shock[direction].diff(_VARIABLES[i + 2]) * self.v0[i].diff(_VARIABLES[direction]) for i in range(2))
            coefficients = inverse @ sp.Matrix.vstack(*[_coeff(value, quadratic) for value in forcing])
            policy = tuple(sum(coefficients[i * d + j] * _composition(e, _CENTERED) for j, e in enumerate(quadratic)) for i in range(2))
            source = tuple(self.v0[i].diff(_VARIABLES[direction]) * shock[direction] + switches[i] * policy[1 - i] for i in range(2))
            value = tuple(_pass_through_value(source[i], inv3[i], cubic) for i in range(2))
            for i in range(2):
                if not (k[i] * policy[i] - q[i] * policy[1 - i] - kappa[i] * value[i].diff(_VARIABLES[i + 2])).is_zero:
                    raise ArithmeticError("Full first-order Hamiltonian equation fails exact coefficient check")
            alpha.append(policy)
            values.append(value)
        self.alpha = tuple(alpha)
        self.v1 = tuple(values)
        self._evaluation = {}

    def flow(self, actor, u):
        i, j = actor, 1 - actor
        r, s = self.state[:2], self.state[2:]
        return (self.a[i] * u[i] * (1 - r[i]) - self.damage[i] * u[j] * (1 - r[j])
                - self.cost[i] * u[i]**2 / 2 - self.h[i] * s[j]**2 / 2
                + self.b[i] * r[j] + self.q[i] * u[i] * u[j])

    def profile(self, beta, *, use_correction=True):
        beta = tuple(map(_rational, beta))
        control, value = self.stage, self.v0
        if use_correction:
            control = tuple(control[i] + sum(beta[j] * self.alpha[j][i] for j in range(2)) for i in range(2))
            value = tuple(value[i] + sum(beta[j] * self.v1[j][i] for j in range(2)) for i in range(2))
        return control, value

    def refine_value(self, beta, *, use_correction):
        """One further order of policy evaluation, without modifying the actions."""
        beta = tuple(map(_rational, beta))
        control, value = self.profile(beta, use_correction=use_correction)
        change = tuple(control[i] - self.stage[i] for i in range(2))
        r, s = self.state[:2], self.state[2:]
        linear = tuple(self.growth[i] * (1 - r[i]) * s[i] * beta[i] for i in range(2)) + tuple(
            self.kappa[i] * change[i] for i in range(2))
        degree = 4 if use_correction else 3
        if degree not in self._evaluation:
            basis = _basis(degree)
            matrix = _linear_map(lambda v: _directional_value(v, self.f0), basis)
            inverses = {rate: (rate * sp.eye(len(basis)) - matrix).inv(method="DM") for rate in set(self.discount)}
            self._evaluation[degree] = (inverses, basis)
        inverses, basis = self._evaluation[degree]
        refined = []
        for i in range(2):
            if use_correction:
                quadratic = tuple(linear[j] * s[j] * beta[j] / 2 for j in range(2))
                forcing = (self.q[i] * change[i] * change[1-i] - self.cost[i] * change[i]**2 / 2
                           + _directional_value(value[i] - self.v0[i], linear)
                           + _directional_value(self.v0[i], quadratic))
            else:
                forcing = _directional_value(self.v0[i], linear)
            extra = _pass_through_value(forcing, inverses[self.discount[i]], basis)
            if not (self.discount[i] * extra - _directional_value(extra, self.f0) - forcing).is_zero:
                raise ArithmeticError("Policy-evaluation polynomial identity failed")
            refined.append(value[i] + extra)
        return tuple(refined)


    def compile(self, control):
        policies = sp.lambdify([_VARIABLES], [u.as_expr() for u in control], "numpy", cse=True)
        derivatives = sp.lambdify([_VARIABLES], [[u.diff(v).as_expr() for v in _VARIABLES] for u in control], "numpy", cse=True)
        center = np.array(self.center, dtype=float)

        def policy(state):
            return np.array(policies(state - center))

        def jacobian(state):
            return np.array(derivatives(state - center))

        return policy, jacobian


def _exp_upper(a, degree=15):
    """Rational upper bound on exp(a), a nonnegative rational."""
    if not 0 <= a < degree + 2:
        raise ValueError("Exponential argument outside the geometric remainder rule")
    through = sum(a**k / factorial(k) for k in range(degree + 1))
    tail = a**(degree + 1) / factorial(degree + 1) / (1 - a / (degree + 2))
    return through + tail


def _box_range(poly, centered_box):
    """Exact enclosure by a midpoint shift and an absolute monomial sum."""
    terms = poly.as_dict()
    for j, (lo, hi) in enumerate(centered_box):
        mid = (lo + hi) / 2
        translated = {}
        for m, coeff in terms.items():
            for k in range(m[j] + 1):
                exponent = m[:j] + (k,) + m[j + 1:]
                translated[exponent] = translated.get(exponent, 0) + coeff * comb(m[j], k) * mid**(m[j] - k)
        terms = translated
    center = terms.pop((0, 0, 0, 0), 0)
    radius = tuple((hi - lo) / 2 for lo, hi in centered_box)
    half_width = sum(abs(a) * _composition(m, radius) for m, a in terms.items())
    return center - half_width, center + half_width


@dataclass(frozen=True)
class JointCertificate:
    box: tuple
    action_margin: sp.Rational
    contraction_rate: sp.Rational
    regret_upper: tuple
    hamiltonian_derivative_upper: tuple
    hjb_flow_residual_upper: tuple
    foc_polynomial: tuple
    foc_error: tuple


def certify_profile(game, beta, *, use_correction=True, exp_degree=5, refine=False):
    """Enclose max unilateral gains for all starts and deviations on an invariant box.

    The value-gradient error uses the exact flow-residual derivative and a
    contractive Jacobian majorant. No finite-horizon solver or grid enters it.
    """
    beta = tuple(map(_rational, beta))
    if max(map(abs, beta)) > 1 or exp_degree < 2:
        raise ValueError("Certificate is scoped to absolute response up to one and a Taylor degree of at least two")
    controls, value = game.profile(beta, use_correction=use_correction)
    if refine:
        value = game.refine_value(beta, use_correction=use_correction)
    lower_exp = tuple(1 / _exp_upper(-t) if t < 0 else sp.S.One for t in beta)
    upper_exp = tuple(_exp_upper(t) if t > 0 else sp.S.One for t in beta)
    g, delta, kappa, rho = game.growth, game.delta, game.kappa, game.discount
    r, s = game.state[:2], game.state[2:]
    lo_r = sp.Rational(23, 100)
    hi_r = tuple(max(sp.Rational(63, 100), (sp.floor(100 * g[i] * upper_exp[i] / (g[i] * upper_exp[i] + delta[i])) + 1) / 100)
                 for i in range(2))
    if any(not (g[i] * lower_exp[i] * (1 - lo_r) > delta[i] * lo_r and hi_r[i] < 1) for i in range(2)):
        raise ValueError("Capability drifts do not point strictly into the proposed box")
    box = ((lo_r, hi_r[0]), (lo_r, hi_r[1]), (sp.S.Zero, sp.S.One), (sp.S.Zero, sp.S.One))
    centered = tuple((lo - center, hi - center) for (lo, hi), center in zip(box, game.center))

    def bound(poly):
        return max(map(abs, _box_range(poly, centered)))

    actions = tuple(_box_range(u, centered) for u in controls)
    margin = min(min(lo, 1 - hi) for lo, hi in actions)
    if margin <= 0:
        raise ValueError("Joint candidate leaves the interior of the admissible control set")

    matrix = sp.zeros(4)
    for i in range(2):
        matrix[i, i] = -g[i] * lower_exp[i] - delta[i]
        matrix[i, i + 2] = g[i] * abs(beta[i]) * upper_exp[i] * (1 - lo_r)
        for j, v in enumerate(_VARIABLES):
            derivative = controls[i].diff(v)
            matrix[i + 2, j] = kappa[i] * (_box_range(derivative, centered)[1] - 1 if j == i + 2 else bound(derivative))
    weights = sp.Matrix([1, 1, sp.Rational(5, 4), sp.Rational(5, 4)])
    decay = min(-step / w for step, w in zip(matrix @ weights, weights))
    if decay <= 0:
        raise ValueError("The weighted Jacobian majorant does not certify contraction")

    polynomial_drift = tuple(g[i] * (1 - r[i]) * sum((beta[i] * s[i])**j / factorial(j) for j in range(exp_degree + 1))
                             - delta[i] * r[i] for i in range(2)) + tuple(kappa[i] * (controls[i] - s[i]) for i in range(2))
    exp_tail = tuple(_exp_upper(abs(b)) * abs(b)**(exp_degree + 1) / factorial(exp_degree + 1) for b in beta)
    exp_derivative_tail = tuple((exp_degree + 1) * tail for tail in exp_tail)
    regret, hamiltonian, flow_residual, polynomial, error = [], [], [], [], []
    for i in range(2):
        residual = game.flow(i, controls) + _directional_value(value[i], polynomial_drift) - rho[i] * value[i]
        omitted = tuple(g[k] * (1 - r[k]) * value[i].diff(_VARIABLES[k]) for k in range(2))
        flow_residual.append(bound(residual) + sum(bound(o) * tail for o, tail in zip(omitted, exp_tail)))
        grad = sp.Matrix([[bound(residual.diff(v)) + sum(bound(o.diff(v)) * exp_tail[k]
                                                           + (bound(o) * exp_derivative_tail[k] if j == k + 2 else 0)
                                                           for k, o in enumerate(omitted)) for j, v in enumerate(_VARIABLES)]])
        resolvent = (rho[i] * sp.eye(4) - matrix).inv()
        if any(entry < 0 for entry in resolvent):
            raise ArithmeticError("Contractive Metzler comparison resolvent must be nonnegative")
        j = 1 - i
        approximate_foc = (game.a[i] * (1 - r[i]) - game.cost[i] * controls[i] + game.q[i] * controls[j]
                           + kappa[i] * value[i].diff(_VARIABLES[2 + i]))
        if not refine and not approximate_foc.is_zero:
            raise ArithmeticError("The unrefined approximate Hamiltonian must be exactly stationary")
        polynomial.append(approximate_foc)
        error.append(kappa[i] * (grad @ resolvent)[2 + i])
        foc = bound(approximate_foc) + error[-1]
        hamiltonian.append(foc)
        regret.append(foc**2 / (2 * game.cost[i] * rho[i]))
    return JointCertificate(box, margin, decay, tuple(regret), tuple(hamiltonian), tuple(flow_residual),
                            tuple(polynomial), tuple(error))


def short_departure_bounds(game, beta, initial, *, use_correction):
    """Certify a short deviation followed by return to the profile forever.

    Return both full-box upper bounds and one-start lower bounds. Neither
    endpoint uses the floating-point trajectory optimization.
    """
    beta = tuple(map(_rational, beta))
    initial = tuple(map(_rational, initial))
    if len(initial) != 4:
        raise ValueError("Four initial state coordinates required")
    cert = certify_profile(game, beta, use_correction=use_correction, refine=True)
    if any(not lo <= z <= hi for z, (lo, hi) in zip(initial, cert.box)):
        raise ValueError("Initial state is outside the certified domain")
    duration = sp.Rational(1, 16 if use_correction else 4)
    positive_drift = tuple(game.growth[i] * _exp_upper(max(sp.S.Zero, beta[i])) for i in range(2)) + game.kappa
    negative_drift = game.delta + game.kappa
    local = tuple((max(lo, initial[i] - duration * negative_drift[i]) - game.center[i],
                   min(hi, initial[i] + duration * positive_drift[i]) - game.center[i])
                  for i, (lo, hi) in enumerate(cert.box))
    results = []
    for i in range(2):
        lo, hi = _box_range(cert.foc_polynomial[i], local)
        offset = max(sp.S.Zero, lo - cert.foc_error[i]) - max(sp.S.Zero, -hi - cert.foc_error[i])
        offset = sp.sign(offset) * min(abs(offset) / game.cost[i], cert.action_margin)
        offset = sp.sign(offset) * sp.floor(abs(offset) * 10**14) / 10**14
        lower = duration * game.cost[i] * offset**2 / (2 * _exp_upper(game.discount[i] * duration))
        z0 = [initial[j] - game.center[j] for j in range(4)]
        point = cert.foc_polynomial[i].eval(dict(zip(_VARIABLES, z0)))
        if not 0 <= lower <= cert.regret_upper[i]:
            raise ArithmeticError("Inconsistent analytic regret comparisons")
        results.append((lower, cert.regret_upper[i], offset, point, cert.foc_error[i], duration,
                        cert.hamiltonian_derivative_upper[i] / game.cost[i]))
    return results


class PolicyExperiment:
    """Floating-point path checks under the original primitives and state feedback."""

    def __init__(self, p, game, control, actor, initial):
        self.p = p
        self.policy, self.jacobian = game.compile(control)
        self.i, self.j = actor, 1 - actor
        self.initial = np.array(initial, dtype=float)
        self.beta = np.array([p.beta_c, p.beta_u])
        self.g = np.array([p.g_c, p.g_u])
        self.delta = np.array([p.delta_c, p.delta_u])
        self.kappa = np.array(game.kappa, dtype=float)
        self.rho, self.a, self.d, self.k, self.h, self.b, self.q = (
            float(a[actor]) for a in (game.discount, game.a, game.damage, game.cost, game.h, game.b, game.q)
        )

    def field_derivatives(self, z, actions):
        growth = self.g * np.exp(self.beta * z[2:])
        actions_derivative = self.jacobian(z)
        jac = np.zeros((4, 4))
        for i in range(2):
            jac[i, i] = -(growth[i] + self.delta[i])
            jac[i, i + 2] = growth[i] * self.beta[i] * (1 - z[i])
        jac[2:] = self.kappa[:, None] * actions_derivative
        jac[2:, 2:] -= np.diag(self.kappa)
        i, j = self.i, self.j
        own = self.a * (1 - z[i]) - self.k * actions[i] + self.q * actions[j]
        rival = -self.d * (1 - z[j]) + self.q * actions[i]
        gradient = own * actions_derivative[i] + rival * actions_derivative[j]
        gradient[i] -= self.a * actions[i]
        gradient[j] += self.d * actions[j] + self.b
        gradient[j + 2] -= self.h * z[j + 2]
        return jac, gradient, own

    def evaluate(self, offsets, ages, horizon, *, derivative=None, method="DOP853"):
        offsets, ages = np.asarray(offsets), np.asarray(ages)
        n = len(offsets)
        if len(ages) != n + 1 or ages[0] != 0 or np.any(np.diff(ages) <= 0) or horizon < ages[-1]:
            raise ValueError("Expected ordered departure bins within the horizon")
        cols = n if derivative == "controls" else 4 if derivative == "state" else 0
        sensitivity = np.zeros((5, cols))
        if derivative == "state":
            sensitivity[:4] = np.eye(4)
        y = np.r_[self.initial, 0., sensitivity.reshape(-1)]
        for segment, (start, stop) in enumerate(zip(ages, np.r_[ages[1:], horizon])):
            if start == stop:
                continue
            offset = offsets[segment] if segment < n else 0.

            def field(t, y):
                z = y[:4]
                actions = self.policy(z)
                actions[self.i] += offset
                if actions.min() < -1e-10 or actions.max() > 1 + 1e-10:
                    raise ArithmeticError("The checked policy left the control interval")
                weight = np.exp(-self.rho * t)
                physical = np.r_[dynamics(z, *actions, self.p), weight * payoffs(z, *actions, self.p)[self.i]]
                if not cols:
                    return physical
                jac, gradient, own = self.field_derivatives(z, actions)
                S = y[5:].reshape(5, cols)
                change = np.vstack((jac @ S[:4], weight * gradient @ S[:4]))
                if derivative == "controls" and segment < n:
                    change[self.i + 2, segment] += self.kappa[self.i]
                    change[4, segment] += weight * own
                return np.r_[physical, change.reshape(-1)]

            # Higher tolerances to choose seeds and paths; final gains are recomputed at tighter tolerances.
            rtol = 8e-9 if derivative == "controls" else 8e-12
            result = solve_ivp(field, (start, stop), y, method=method, rtol=rtol, atol=rtol / 100)
            if not result.success:
                raise ArithmeticError(result.message)
            y = result.y[:, -1]
        return y[4], y[-cols:] if cols else None

    def best_path(self, ages, starts, scale, baseline):
        """Optimize finitely many bounded clock offsets against the joint opponent."""
        age_horizon = 96.
        outcomes = []
        for start in starts:
            def loss(offset):
                value, gradient = self.evaluate(offset, ages, age_horizon, derivative="controls")
                return -(value - baseline) / scale, -gradient / scale

            outcome = minimize(loss, start, jac=True, method="L-BFGS-B", bounds=[(-.12, .12)] * len(start),
                               options={"ftol": 2e-11, "gtol": 1e-7, "maxiter": 30})
            outcomes.append((outcome.x, bool(outcome.success), outcome.nit))
        return outcomes

    def tail_difference(self, horizon):
        bound = self.a + self.d + self.k / 2 + self.h / 2 + self.b + abs(self.q)
        return 2 * bound * np.exp(-self.rho * horizon) / self.rho
