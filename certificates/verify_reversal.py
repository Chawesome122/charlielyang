"""Standalone check that a stronger response can RAISE long-run leverage in exact equilibria.

Standard library only, rational arithmetic only. It imports nothing from this project.

    python certificates/verify_reversal.py certificates/reversal.json

For each case it verifies, for every beta_1 in [0, top] with beta_2 = 0:
  (E) an exact feedback equilibrium with analytic values and actions strictly inside (0,1) on the box
      |m_l - m_l*| <= half_l, 0 <= s <= 1, which no admissible action leaves;
  (R) at every rest state in that box, ln L_1(beta_1) - ln L_1(0) >= slope * beta_1 with slope > 0.

Argument. Write m = 1 - r and centre states at the zero-response rest state z*. Let V0 be the quadratic
zero-response equilibrium and V = V0 + w. Payoffs are quadratic and the drift is affine in actions, so V solves
the system without limits exactly when, with d = (change of actions) = K^-1 (kappa_k dw_k/ds_k),

    rho_i w_i - F0.grad w_i - c_i d_j = X d(V0_i + w_i)/dm_1 + k_i d_i^2/2 + kappa_j d_j dw_i/ds_j,
    X = -g_1 (exp(beta_1 s_1) - 1) m_1,      c_i = q_i u_i - d_i m_j + kappa_j dV0_i/ds_j   (linear in the state).

Norm: sum over players of omega_i times the sum of |coefficient| R^exponent. The diagonal part A of the left side
multiplies the coefficient at exponent e by rho_i + sum(rate_l e_l). Put f = A w. Then f = T f + source, and
* T (moving capabilities feed pipelines, and c_i d_j) has norm at most theta, read off monomial by monomial;
* the source from V0 has norm at most s, the term X dw/dm_1 at most o|f|, the quadratic terms at most Q|f|^2.
If theta r + s + o r + Q r^2 <= r and theta + o + 2 Q r < 1 the map is a contraction of the ball of radius r. So an exact
solution exists there, analytic in the state and in beta_1. The Hamiltonian is concave in the own action and the exact
actions are interior, so the policies are an equilibrium on the invariant box against every measurable deviation.
First order: let W solve the linear equation with X replaced by -g_1 s_1 m_1. Then
|A(w - beta_1 W)| <= (rem + o r + Q r^2)/(1 - theta) with rem the part of the source beyond first order.
Smaller beta_1. With t = beta_1/top the ball of radius t r works, all first-order bounds scale by at most t and all
second-order ones by at most t^2, because exp(x) - 1 and exp(x) - 1 - x are convex with zero value (and slope).
So the bound on the slope at `top` holds for every smaller beta_1.
"""

import json
import math
import sys
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

NAMES = ("a", "d", "k", "q", "h", "b", "g", "delta", "kappa", "rho")
UNIT = [tuple(int(i == j) for j in range(4)) for i in range(4)]
ONE = (0, 0, 0, 0)


class Refused(Exception):
    pass


def need(condition, message):
    if not condition:
        raise Refused(message)


# Polynomials in y = (m_1, m_2, s_1, s_2) - z*: {exponent: rational}.
def add(*ps):
    out = {}
    for p in ps:
        for e, v in p.items():
            out[e] = out.get(e, 0) + v
    return {e: v for e, v in out.items() if v}


def times(c, p):
    return {e: c * v for e, v in p.items() if c * v}


def mul(p, q):
    out = {}
    for a, v in p.items():
        for b, w in q.items():
            e = tuple(x + y for x, y in zip(a, b))
            out[e] = out.get(e, 0) + v * w
    return {e: v for e, v in out.items() if v}


def diff(p, i):
    return {tuple(x - (l == i) for l, x in enumerate(e)): v * e[i] for e, v in p.items() if e[i]}


def norm(p, radii):
    total = Q(0)
    for e, v in p.items():
        term = abs(v)
        for r, n in zip(radii, e):
            term *= r ** n
        total += term
    return total


def exp_above(x):
    need(0 <= x < 8, "exponent outside the range of the series bound")
    total = term = Q(1)
    for n in range(1, 21):
        term = term * x / n
        total += term
    return total + term * (x / 21) / (1 - x / 21)


def solve(rows, right):
    """Gauss-Jordan over the rationals."""
    n = len(rows)
    M = [list(r) + [b] for r, b in zip(rows, right)]
    for c in range(n):
        p = next((r for r in range(c, n) if M[r][c]), None)
        need(p is not None, "the first-order equations are singular")
        M[c], M[p] = M[p], M[c]
        M[c] = [v / M[c][c] for v in M[c]]
        for r in range(n):
            if r != c and M[r][c]:
                f = M[r][c]
                M[r] = [x - f * y if y else x for x, y in zip(M[r], M[c])]
    return [row[n] for row in M]


class Game:
    def __init__(self, primitives):
        need(set(primitives) == set(NAMES), "primitives")
        p = self.p = {n: tuple(Q(x) for x in primitives[n]) for n in NAMES}
        need(all(len(v) == 2 for v in p.values()) and all(x > 0 for n in ("a", "k", "g", "delta", "kappa", "rho") for x in p[n]) and all(x >= 0 for n in ("d", "q", "h") for x in p[n]), "sign of a primitive")
        a, d, k, q, h, b, g, dl, ka, rh = (p[n] for n in NAMES)
        self.det = k[0] * k[1] - q[0] * q[1]
        need(self.det > 0, "k_1 k_2 > q_1 q_2")
        self.rate = [g[0] + dl[0], g[1] + dl[1], *ka]
        self.m = [dl[i] / self.rate[i] for i in (0, 1)]
        self.M = [[0, 0], [0, 0]]
        for i in (0, 1):
            self.M[i][i], self.M[i][1 - i] = k[1 - i] * a[i] / self.det, q[i] * a[1 - i] / self.det
        self.u = [sum(self.M[i][l] * self.m[l] for l in (0, 1)) for i in (0, 1)]
        point = [*self.m, *self.u]
        state = [{ONE: point[l], UNIT[l]: Q(1)} for l in range(4)]
        self.action = [{ONE: self.u[i], UNIT[0]: self.M[i][0], UNIT[1]: self.M[i][1]} for i in (0, 1)]
        # zero-response drift, without constants at the rest state
        self.drift = [{UNIT[l]: -self.rate[l]} for l in (0, 1)] + [add(times(ka[i], {UNIT[0]: self.M[i][0], UNIT[1]: self.M[i][1]}), {UNIT[2 + i]: -ka[i]}) for i in (0, 1)]
        self.V0, self.c = [], []
        for i in (0, 1):
            j, u = 1 - i, self.action
            flow = add(times(a[i], mul(u[i], state[i])), times(-d[i], mul(u[j], state[j])), times(-k[i] / 2, mul(u[i], u[i])), times(-h[i] / 2, mul(state[2 + j], state[2 + j])),
                       {ONE: b[i]}, times(-b[i], state[j]), times(q[i], mul(u[i], u[j])))
            self.V0.append(self.linear([flow], 2, [i], coupled=False)[0])
            need(not diff(self.V0[i], 2 + i), "V0_i must not depend on s_i")
            self.c.append(add(times(q[i], u[i]), times(-d[i], state[j]), times(ka[j], diff(self.V0[i], 2 + j))))
        need(not self.stage_error(), "zero-response actions are not a stage equilibrium")
        # First-order term in beta_1.
        source = [times(-g[0], mul(mul(state[2], state[0]), diff(self.V0[i], 0))) for i in (0, 1)]
        self.W = self.linear(source, 3, [0, 1], coupled=True)
        need(add(*[times(-1, x) for x in source[:1]], self.left(0, self.W)) == {} and add(times(-1, source[1]), self.left(1, self.W)) == {}, "first-order equations")
        self.U = self.change(self.W)

    def stage_error(self):
        a, k, q = self.p["a"], self.p["k"], self.p["q"]
        m = [{ONE: self.m[l], UNIT[l]: Q(1)} for l in (0, 1)]
        return any(add(times(k[i], self.action[i]), times(-q[i], self.action[1 - i]), times(-a[i], m[i])) for i in (0, 1))

    def change(self, w):
        """Change of both actions caused by a change w of the values."""
        k, q, ka = self.p["k"], self.p["q"], self.p["kappa"]
        x = [times(ka[i], diff(w[i], 2 + i)) for i in (0, 1)]
        return [times(1 / self.det, add(times(k[1 - i], x[i]), times(q[i], x[1 - i]))) for i in (0, 1)]

    def left(self, i, w, coupled=True):
        out = add(times(self.p["rho"][i], w[i]), *[times(-1, mul(self.drift[l], diff(w[i], l))) for l in range(4)])
        return add(out, times(-1, mul(self.c[i], self.change(w)[1 - i]))) if coupled else out

    def linear(self, right, degree, players, coupled):
        basis = [e for e in product(range(degree + 1), repeat=4) if sum(e) <= degree]
        place = {(i, e): n for n, (i, e) in enumerate(product(range(len(players)), basis))}
        M = [[Q(0)] * len(place) for _ in place]
        for (i, e), column in place.items():
            w = [{e: Q(1)} if x == i else {} for x in range(len(players))]
            for x, player in enumerate(players):
                image = self.left(x, w) if coupled else (self.left(player, {player: w[0]}, False) if x == i else {})
                for t, v in image.items():
                    need((x, t) in place, "the polynomial space is not closed")
                    M[place[x, t]][column] = v
        found = solve(M, [right[i].get(e, Q(0)) for i, e in place])
        return [{e: found[place[i, e]] for e in basis if found[place[i, e]]} for i in range(len(players))]


def first_order_slope(game):
    """d ln L_1/d beta_1 at zero, from the solution W and not from any formula."""
    r = 1 - game.m[0]
    return -r * game.u[0] - game.M[0][0] * game.m[0] * r + game.U[0].get(ONE, 0) / game.u[0]


def certify(case):
    G = Game(case["primitives"])
    a, d, k, q, h, _, g, dl, ka, rh = (G.p[n] for n in NAMES)
    top, half = Q(case["top_response"]), [Q(x) for x in case["half_widths"]]
    R, omega = [Q(x) for x in case["radii"]], [Q(x) for x in case["weights"]]
    m, u, M, det, rate = G.m, G.u, G.M, G.det, G.rate
    need(top > 0 and len(R) == 4 and min(R) > 0 and min(omega) > 0 and min(half) > 0, "positive data")
    need(R[2] >= 1 and R[3] >= 1, "the polydisc must contain every pipeline in [0,1]")
    need(all(0 < u[i] < 1 for i in (0, 1)), "zero-response actions at rest")
    need(all(half[l] <= R[l] and half[l] < m[l] and m[l] + half[l] <= 1 for l in (0, 1)), "box inside the polydisc and inside 0 < m <= 1")
    # T, column by column. At exponent e of player i every off-diagonal term is a multiple of e_{s_1} or e_{s_2}.
    transport = [sum(abs(M[l][n]) * R[n] for n in (0, 1)) / R[2 + l] for l in (0, 1)]
    c = [norm(G.c[i], R) for i in (0, 1)]
    strategic = [(omega[i] * c[i] * q[1 - i] + omega[1 - i] * c[1 - i] * k[1 - i]) / (det * R[2 + i] * omega[i]) for i in (0, 1)]
    theta = max(transport[l] + (strategic[i] if l == i else 0) for l in (0, 1) for i in (0, 1))
    need(theta < 1, "theta")
    x = top * (u[0] + R[2])
    e = exp_above(x)
    inflow = g[0] * (m[0] + R[0])
    slope0 = sum(omega[i] * norm(diff(G.V0[i], 0), R) for i in (0, 1))
    s, rem, o = inflow * (e - 1) * slope0, inflow * (e - 1 - x) * slope0, inflow * (e - 1) / (rate[0] * R[0])
    # |change of action i| <= sum_n act[i][n] |f_n|, and kappa_j |dw_i/ds_j| <= |f_i|/R_{s_j}
    act = [[Q(0), Q(0)] for _ in (0, 1)]
    for i in (0, 1):
        act[i][i], act[i][1 - i] = k[1 - i] / (det * R[2 + i]), q[i] / (det * R[3 - i])
    form = [[Q(0), Q(0)] for _ in (0, 1)]
    for i in (0, 1):
        for n in (0, 1):
            for t in (0, 1):
                form[n][t] += omega[i] * k[i] / 2 * act[i][n] * act[i][t]
            form[n][i] += omega[i] * act[1 - i][n] / R[3 - i]
    big = max((form[n][t] + form[t][n]) / 2 / (omega[n] * omega[t]) for n in (0, 1) for t in (0, 1))
    free = 1 - theta - o
    need(free > 0 and free * free > 4 * big * s, "no ball")
    guess = (float(free) - math.sqrt(float(free * free - 4 * big * s))) / (2 * float(big))
    r = Q(math.ceil(guess * (1 + 1e-6) * 10 ** 12), 10 ** 12)                # any r that passes the next line will do
    need(theta * r + s + o * r + big * r * r <= r and theta + o + 2 * big * r < 1, "contraction")
    moved = [r * max(act[i][n] / omega[n] for n in (0, 1)) for i in (0, 1)]
    low = [u[i] - sum(abs(M[i][l]) * half[l] for l in (0, 1)) - moved[i] for i in (0, 1)]
    high = [u[i] + sum(abs(M[i][l]) * half[l] for l in (0, 1)) + moved[i] for i in (0, 1)]
    need(min(low) > 0 and max(high) < 1, "actions inside (0,1) on the box")
    need(g[0] * (m[0] - half[0]) * (exp_above(top) - 1) < rate[0] * half[0], "capability drift points inward")
    # Rest states: m_2 = m_2*, m_1 = delta/(delta + g exp(beta u_1)) <= m_1*, so u_1 <= u_1* + moved_1.
    most = min(high[0], u[0] + moved[0])
    push = top * most
    taken = g[0] * exp_above(push) / (dl[0] + g[0] * exp_above(push))
    drop = m[0] * taken * push                                                # m_1* - m_1 <= m_1* ln(m_1*/m_1)
    shift = [drop, Q(0), M[0][0] * drop + moved[0], M[1][0] * drop + moved[1]]
    wander = norm({t: v for t, v in G.U[0].items() if sum(t)}, shift)
    second = (rem + o * r + big * r * r) / (1 - theta) * max(act[0][n] / omega[n] for n in (0, 1))
    y = (top * (G.U[0].get(ONE, Q(0)) - wander) - M[0][0] * drop - second) / u[0]
    need(y > 0, "the restriction at rest does not rise by enough")
    slope = (y / (1 + y) - taken * push) / top
    need(slope > 0, "leverage")
    need(slope >= Q(case["claimed_slope"]), "claimed slope")
    return dict(name=case["name"], top_response=str(top), harm_over_gain=float(d[0] / a[0]), first_order_slope=float(first_order_slope(G)), slope_at_least=float(slope), theta=float(theta), ball=float(r),
                rest_actions=[float(v) for v in u], rest_lack=[float(v) for v in m], least_action=float(min(low)), largest_action=float(max(high)))


def main(path):
    data = json.loads(Path(path).read_text())
    out = [certify(case) for case in data["cases"]]
    print(json.dumps(dict(passed=True, cases=out), indent=1))
    return out


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except Refused as why:
        print(json.dumps(dict(passed=False, refused=str(why))))
        raise SystemExit(1)
