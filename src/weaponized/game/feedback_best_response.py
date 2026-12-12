"""Finite-dimensional, fixed-opponent deviations from the stage Nash feedback."""

from itertools import product

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.optimize import minimize

from .leverage_reversals import zero_adaptation_feedback
from .primitives import dynamics, payoffs


class InteriorProblem:
    """Original game in a region where the stage selector is affine.

    A deviation adds a bounded residual to one stage action at the actual
    deviating state. The other actor always follows its unmodified selector.
    """

    def __init__(self, p, initial, actor, amplitude=.12):
        if actor not in ("US", "China"):
            raise ValueError("Actor must be US or China")
        self.p, self.initial = p, np.asarray(initial, dtype=float)
        if self.initial.shape != (4,) or np.any((self.initial < 0) | (self.initial > 1)):
            raise ValueError("Initial state must be in the unit cube")
        self.actor = i = int(actor == "China")
        self.other = 1 - i
        self.amplitude = amplitude
        self.g = np.array([p.g_c, p.g_u])
        self.delta = np.array([p.delta_c, p.delta_u])
        self.beta = np.array([p.beta_c, p.beta_u])
        self.kappa = np.array([p.kappa_c, p.kappa_u])
        self.rho = (p.rho_u, p.rho_c)[i]
        self.a, self.d, self.k, self.h, self.b, self.q = ((p.a_u, p.d_u, p.k_u, p.h_u, p.b_u, p.q_u)
                                                          if i == 0 else
                                                          (p.a_c, p.d_c, p.k_c, p.h_c, p.b_c, p.q_c))
        if not 0 < amplitude < .5 or abs(p.q_u * p.q_c) >= p.k_u * p.k_c:
            raise ValueError("A positive residual margin and stage contraction are required")
        reaction = np.array([[p.k_u, -p.q_u], [-p.q_c, p.k_c]])
        self.slope = -np.linalg.solve(reaction, np.diag([p.a_u, p.a_c]))
        self.intercept = -self.slope.sum(axis=1)
        minimum = self.g * np.exp(np.minimum(0, self.beta))
        maximum = self.g * np.exp(np.maximum(0, self.beta))
        lo = np.minimum(self.initial[:2], minimum / (minimum + self.delta))
        hi = np.maximum(self.initial[:2], maximum / (maximum + self.delta))
        corners = np.array([self.intercept + self.slope @ state for state in product(*zip(lo, hi))])
        margins = np.minimum(corners.min(axis=0), 1 - corners.max(axis=0))
        if margins[i] <= amplitude or margins[self.other] <= 0:
            raise ValueError("An invariant interior box with the requested deviation margin is required")
        self.interior_margin = float(min(margins[i] - amplitude, margins[self.other]))

    def evaluate(self, offsets, edges, horizon, *, gradient=False, independent=False):
        """Integrate discounted payoff and optionally its forward sensitivity."""
        offsets, edges = np.asarray(offsets), np.asarray(edges)
        n = len(offsets)
        if (edges.shape != (n + 1,) or np.any(np.diff(edges) <= 0) or edges[0] != 0
                or horizon < edges[-1] or np.any(abs(offsets) > self.amplitude + 1e-12)):
            raise ValueError("Offsets must be feasible on ordered bins inside the evaluation horizon")
        if gradient and independent:
            raise ValueError("Independent physical integration evaluates values only")
        p, i, j = self.p, self.actor, self.other
        y = np.r_[self.initial, np.zeros(1 + (5 * n if gradient else 0))]
        if independent:
            policy = zero_adaptation_feedback(p.with_updates(beta_c=0, beta_u=0))
        for interval, (start, stop) in enumerate(zip(edges, np.r_[edges[1:], horizon])):
            if start == stop:
                continue
            offset = offsets[interval] if interval < n else 0.

            def field(t, vector):
                state = vector[:4]
                weight = np.exp(-self.rho * t)
                if independent:
                    actions = policy(state)
                    actions[i] += offset
                    return np.r_[dynamics(state, *actions, p), weight * payoffs(state, *actions, p)[i]]
                r, s = state[:2], state[2:]
                actions = self.intercept + self.slope @ r
                actions[i] += offset
                growth = self.g * np.exp(self.beta * s)
                drift = np.r_[growth * (1 - r) - self.delta * r, self.kappa * (actions - s)]
                a_i, a_j = actions[i], actions[j]
                flow = (self.a * a_i * (1 - r[i]) - self.d * a_j * (1 - r[j]) - .5 * self.k * a_i**2
                        - .5 * self.h * s[j]**2 + self.b * r[j] + self.q * a_i * a_j)
                if not gradient:
                    return np.r_[drift, weight * flow]
                sensitivity = vector[5:].reshape(5, n)
                jac = np.zeros((5, 5))
                cap = np.arange(2)
                jac[cap, cap] = -(growth + self.delta)
                jac[cap, 2 + cap] = self.beta * growth * (1 - r)
                jac[2:4, :2] = self.kappa[:, None] * self.slope
                jac[2 + cap, 2 + cap] = -self.kappa
                own = -self.k * offset
                rival = -self.d * (1 - r[j]) + self.q * a_i
                jac[4, :2] = own * self.slope[i] + rival * self.slope[j]
                jac[4, i] -= self.a * a_i
                jac[4, j] += self.d * a_j + self.b
                jac[4, 2 + j] = -self.h * s[j]
                jac[4] *= weight
                deriv = jac @ sensitivity
                if interval < n:
                    deriv[2 + i, interval] += self.kappa[i]
                    deriv[4, interval] += weight * own
                return np.r_[drift, weight * flow, deriv.reshape(-1)]

            solution = solve_ivp(field, (start, stop), y,
                                 method="RK45" if independent else "DOP853",
                                 rtol=2e-10 if independent else (3e-8 if gradient else 2e-10),
                                 atol=2e-12 if independent or not gradient else 3e-10)
            if not solution.success:
                raise ArithmeticError(solution.message)
            y = solution.y[:, -1]
        return float(y[4]), y[-n:].copy() if gradient else None

    def first_order_seed(self, edges, adjoint_horizon=144.):
        """Project the zero-response first-order correction onto the bins."""
        i, j = self.actor, self.other
        stationary = self.g / (self.g + self.delta)
        rates = self.g + self.delta

        def capabilities(t):
            return stationary + (self.initial[:2] - stationary) * np.exp(-rates * t)

        def pipeline(t, state):
            return self.kappa * (self.intercept + self.slope @ capabilities(t) - state)

        base = solve_ivp(pipeline, (0, adjoint_horizon), self.initial[2:],
                         dense_output=True, method="DOP853", rtol=2e-11, atol=2e-13)
        if not base.success:
            raise ArithmeticError(base.message)

        def adjoint(t, state):
            r = capabilities(t)
            v_i = (self.intercept + self.slope @ r)[i]
            p_opp, p_target, w_own = state
            opp_action_flow = -self.d * (1 - r[j]) + self.q * v_i
            target_flow = -self.a * v_i + (opp_action_flow + self.kappa[j] * p_opp) * self.slope[j, i]
            return [(self.rho + self.kappa[j]) * p_opp + self.h * base.sol(t)[j],
                    (self.rho + rates[i]) * p_target - target_flow,
                    (self.rho + self.kappa[i]) * w_own - self.g[i] * (1 - r[i]) * p_target]

        result = solve_ivp(adjoint, (adjoint_horizon, 0), [0., 0., 0.],
                           dense_output=True, method="DOP853", rtol=2e-11, atol=2e-13)
        if not result.success or edges[-1] >= adjoint_horizon:
            raise ArithmeticError("Could not evaluate the zero-response adjoint on the required horizon")
        weighted_means = []
        for a, b in zip(edges, edges[1:]):
            mass = (np.exp(-self.rho * a) - np.exp(-self.rho * b)) / self.rho
            moment = quad(lambda t: np.exp(-self.rho * t) * result.sol(t)[2], a, b, epsabs=1e-10)[0]
            weighted_means.append(moment / mass)
        projected = np.array(weighted_means) * self.kappa[i] / self.k
        coefficient = (self.kappa[i]**2 / (2 * self.k)
                       * quad(lambda t: np.exp(-self.rho * t) * result.sol(t)[2]**2,
                              0, edges[-1], epsabs=1e-10)[0])
        seed = np.clip(self.beta[i] * projected, -self.amplitude, self.amplitude)
        return seed, coefficient

    def tail_difference(self, horizon):
        """Bound absolute difference between two omitted discounted payoff tails."""
        flow_bound = self.a + self.d + self.k / 2 + self.h / 2 + self.b + abs(self.q)
        return 2 * flow_bound * np.exp(-self.rho * horizon) / self.rho

    def search(self, edges, starts, horizon):
        baseline = self.evaluate(np.zeros(len(edges) - 1), edges, horizon, gradient=True)[0]
        scale = max(self.beta[self.actor]**2, .0025)
        solutions = []
        for start in starts:
            def loss(offsets):
                value, gradient = self.evaluate(offsets, edges, horizon, gradient=True)
                return -(value - baseline) / scale, -gradient / scale

            outcome = minimize(loss, start, jac=True, method="L-BFGS-B",
                               bounds=[(-self.amplitude, self.amplitude)] * len(start),
                               options={"ftol": 1e-11, "gtol": 1e-7, "maxiter": 50})
            solutions.append((outcome.x, -float(outcome.fun) * scale, bool(outcome.success), outcome.nit))
        return solutions
