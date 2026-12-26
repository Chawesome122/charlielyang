"""The game with one responding target and no pipeline damage to its controller: beta_2 = 0, h_1 = 0.

Country 1's value then depends on the rival only through a static reply, and its value equation is that of one controller:

    rho V = pi0(r) + kappa (S0(r) - s) p + c p^2 / 2 + rdot V_r,   p = V_s,   S0 = u0 + q2 Gamma0 / Delta,   c = kappa^2 k1 k2^2 / Delta^2.

u0, pi0 and Gamma0 belong to the static equilibrium at capability r. The rival's capability is at rest. Speeds along
characteristics are kappa (S - s) with S = S0 + c p / kappa. If S > 0 at s = 0 they stay in [0, 1] and pin the solution
down among smooth values. If S < 0 they leave through s = 0, and any small smooth change of the value at s = 0 gives another
equilibrium (Theorem S3 of the supplement). The family of Theorem 4 is the one whose characteristics converge to the rest
point at negative s. `analytic_family` imposes that.

Ordinary floating point. Nothing here is a certificate.
"""

import numpy as np
from scipy.integrate import solve_bvp, solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import fsolve


class Reduced:
    def __init__(self, a, damage, q, growth, delta, kappa, discount, cost=(1., 1.), b=.2, response=0.):
        self.a, self.d, self.q, self.cost = a, damage[0], q, cost
        self.g, self.delta, self.kappa, self.rho, self.b, self.beta = growth[0], delta[0], kappa[0], discount[0], b, response
        self.det = cost[0] * cost[1] - q[0] * q[1]
        self.m2 = delta[1] / (growth[1] + delta[1])
        self.c = self.kappa ** 2 * cost[0] * cost[1] ** 2 / self.det ** 2
        self.r0 = self.rest_capability(0.)
        one, two = (self.pi0(np.array(x)) for x in (0., 1.))
        half = self.pi0(np.array(.5))
        self.flow_terms = one, 4 * half - 3 * one - two, 2 * (one + two) - 4 * half          # pi0 is a quadratic in r
        self.level_slope = self.level(1.) - self.level(0.)

    def static(self, r):
        want, rival = self.a[0] * (1 - r), self.a[1] * self.m2
        return (self.cost[1] * want + self.q[0] * rival) / self.det, (self.cost[0] * rival + self.q[1] * want) / self.det

    def flow(self, r, u, v):
        return self.a[0] * u * (1 - r) - self.d * v * self.m2 - self.cost[0] * u * u / 2 + self.q[0] * u * v + self.b * (1 - self.m2)

    def pi0(self, r):
        return self.flow(r, *self.static(r))

    def level(self, r):
        """S0: the pipeline level toward which the equation steers when p = 0."""
        u = self.static(r)[0]
        return u + self.q[1] * (self.q[0] * u - self.d * self.m2) / self.det

    def actions(self, r, p):
        u, v = self.static(r)
        return u + self.cost[1] * self.kappa * p / self.det, v + self.q[1] * self.kappa * p / self.det

    def rest_capability(self, s):
        fast = self.g * np.exp(self.beta * s)
        return fast / (fast + self.delta)

    def drift(self, r, s):
        return self.g * (1 - r) * np.exp(self.beta * s) - self.delta * r

    def hamiltonian(self, r, s, p, y):
        return self.pi0(r) + self.kappa * (self.level(r) - s) * p + self.c * p * p / 2 + self.drift(r, s) * y

    def characteristic(self, t, w):
        """Forward in time: capability, pipeline, p = V_s, y = V_r."""
        r, s, p, y = w
        fast = self.g * np.exp(self.beta * s)
        return np.array([self.drift(r, s), self.kappa * (self.level(r) - s) + self.c * p, (self.rho + self.kappa) * p - self.beta * fast * (1 - r) * y,
                         (self.rho + fast + self.delta) * y - self.flow_terms[1] - 2 * self.flow_terms[2] * r - self.kappa * self.level_slope * p])

    def log_leverage(self, r, s):
        return float(np.log(s * (1 - r)))

    # --- the analytic family -------------------------------------------------------------------------------------

    def far_rest(self, guess=None):
        """Rest point of the one-controller problem. It lies at negative pipelines when the controller wants a stronger target."""
        if guess is None:
            guess = [self.r0, self.level(self.r0), 0, (self.flow_terms[1] + 2 * self.flow_terms[2] * self.r0) / (self.rho + self.g + self.delta)]
        w = fsolve(lambda w: self.characteristic(0, w), guess, xtol=1e-13)
        assert np.abs(self.characteristic(0, w)).max() < 1e-7
        return w

    def approach(self, r, s, far, guess, horizon=60.):
        """The characteristic from (r, s) that converges to the far rest point."""
        jac = np.empty((4, 4))
        for j in range(4):
            step = np.eye(4)[j] * 1e-6 * max(1, abs(far[j]))
            jac[:, j] = (self.characteristic(0, far + step) - self.characteristic(0, far - step)) / (2 * step[j])
        value, vector = np.linalg.eig(jac.T)
        away = np.real(vector[:, value.real > 0]).T
        assert away.shape[0] == 2, value
        t = horizon * np.linspace(0, 1, 300) ** 2.5
        found = solve_bvp(self.characteristic, lambda x, y: np.r_[x[0] - r, x[1] - s, away @ (y - far)], t, guess(t), tol=1e-8, max_nodes=60000)
        if not found.success:
            raise ArithmeticError(found.message)
        return found.sol


def analytic_family(game, responses):
    """Actual rest states along the analytic family, by continuation in the response."""
    rows, far, base = [], None, None
    for b in responses:
        g = Reduced(**game, response=b)
        before, far = far, g.far_rest(far)
        if base is None:
            assert b == 0
            s = g.static(g.r0)[0]
            path = lambda t, f=far, s0=s: f[:, None] + np.outer([0, s0 - f[1], 0, 0], np.exp(-g.kappa * t))
            before = far
        held = {}

        def miss(s, path=path, shift=(far - before)[:, None]):
            held["path"] = g.approach(g.rest_capability(s), s, far, lambda t: path(t) + shift)
            return g.actions(g.rest_capability(s), held["path"](0.)[2])[0] - s
        x, y = s, s * 1.005
        fx, fy = miss(x), miss(y)
        for _ in range(15):
            if abs(fy) < 1e-10 or fx == fy:
                break
            x, fx, y = y, fy, y - fy * (y - x) / (fy - fx)
            fy = miss(y)
        assert abs(fy) < 1e-7
        s, path = y, held["path"]
        r = g.rest_capability(s)
        base = g.log_leverage(r, s) if base is None else base
        rows.append(dict(response=b, game=g, far=far, path=path, restriction=s, rival=g.actions(r, path(0.)[2])[1], capability=r, change=g.log_leverage(r, s) - base))
    return rows


# --- the other equilibria ---------------------------------------------------------------------------------------------

class Neighbours:
    """Equilibria with V(r, 0) = V*(r, 0) + shift, where V* is the member of the analytic family."""

    def __init__(self, member, nodes=9):
        g = self.game = member["game"]
        self.member, far = member, member["far"]
        low, high = g.rest_capability(0.), g.rest_capability(1.)
        self.box = low, high
        grid = np.linspace(low - .02, min(high + .02, .999), nodes)
        order, guess, found = np.argsort(np.abs(grid - far[0])), lambda t: far[:, None] + np.outer([0, -far[1], 0, 0], np.exp(-g.kappa * t)), {}
        for k in order:
            sol = g.approach(grid[k], 0., far, guess)
            found[k] = sol(0.)
            guess = sol
        ends = np.array([found[k] for k in range(nodes)])
        self.slope = CubicSpline(grid, ends[:, 3])
        self.value = CubicSpline(grid, [g.hamiltonian(*w) / g.rho for w in ends])

    def start(self, r, shift):
        """State and gradient at (r, 0). The branch is the one on which characteristics leave through s = 0."""
        g, y = self.game, float(self.slope(r))
        lead, rest = g.kappa * g.level(r), g.pi0(r) + g.drift(r, 0.) * y - g.rho * (float(self.value(r)) + shift)
        disc = lead ** 2 - 2 * g.c * rest
        return None if disc <= 0 else np.array([r, 0., (-lead - np.sqrt(disc)) / g.c, y])

    def backward(self, r, shift, time, stop_at_full=False):
        w = self.start(r, shift)
        if w is None:
            return None
        full = lambda t, w: w[1] - 1
        full.terminal = True
        return solve_ivp(self.game.characteristic, (0, -time), w, rtol=1e-10, atol=1e-12, events=[full] if stop_at_full else None)

    def rest(self, shift, guess):
        """The actual rest state (action equals pipeline, capability at rest), as start capability and time to s = 0."""
        g = self.game

        def miss(x):
            o = self.backward(x[0], shift, x[1])
            if o is None or not o.success:
                return [1e3, 1e3]
            r, s, p, _ = o.y[:, -1]
            return [r - g.rest_capability(s), g.actions(r, p)[0] - s]
        x = fsolve(miss, guess, xtol=1e-11)
        if np.abs(miss(x)).max() > 1e-8:
            return None
        return x, self.backward(x[0], shift, x[1]).y[:, -1]

    def admissible(self, shift, count=7):
        """Both restrictions strictly between their limits and characteristics falling, for every pipeline and capability in the box."""
        g = self.game
        for r in np.linspace(*self.box, count):
            o = self.backward(r, shift, 200., stop_at_full=True)
            if o is None or not o.success or len(o.t_events[0]) != 1:
                return False
            inside = (o.y[0] >= self.box[0] - 1e-9) & (o.y[0] <= self.box[1] + 1e-9)         # characteristics may leave the box backward
            both = g.actions(o.y[0][inside], o.y[2][inside])
            if min(x.min() for x in both) <= 0 or max(x.max() for x in both) >= 1 or np.diff(o.y[1]).min() <= 0:
                return False
        return True

    def sweep(self, shifts):
        """Rest states for the given shifts, by continuation away from zero in both directions."""
        g, out = self.game, []
        t = np.linspace(0, 60, 60001)
        below = np.argmax(self.member["path"](t)[1] <= 0)
        first = [self.member["path"](t[below])[0], t[below]]
        for side in (1, -1):
            guess = first
            for shift in sorted((x for x in shifts if x * side > 0 or (x == 0 and side == 1)), key=abs):
                found = self.rest(shift, guess) if self.admissible(shift) else None
                if found is None:
                    break
                guess, (r, s, p, y) = found
                out.append(dict(shift=shift, restriction=s, rival=g.actions(r, p)[1], capability=r, value_at_rest=g.hamiltonian(r, s, p, y) / g.rho, log_leverage=g.log_leverage(r, s)))
        return sorted(out, key=lambda x: x["shift"])
