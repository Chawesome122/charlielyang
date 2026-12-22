"""Principal symbol and polynomial solvability of the linearized feedback system.

For interior actions the stationary system is
  rho_i V_i = pi_i(z, u) + F(z, u) . grad V_i,
  k_i u_i - q_i u_j = a_i (1 - r_i) + kappa_i dV_i/ds_i.
Its linearization at V sends w = (w_1, w_2) to
  rho_i w_i - F . grad w_i - c_i du_j(w),
  c_i = d pi_i / d u_j + kappa_j dV_i / ds_j.
"""

from itertools import product

import numpy as np
import sympy as sp

from .joint_feedback_correction import _VARIABLES, _box_range


def symbolic_characteristic():
    """Derive det[alpha I + N(xi)] and the discriminant's quadratic form."""
    k1, k2, q1, q2, K1, K2, c1, c2, x3, x4, alpha = sp.symbols("k1 k2 q1 q2 kappa1 kappa2 c1 c2 xi3 xi4 alpha", real=True)
    delta_u = sp.Matrix([[k1, -q1], [-q2, k2]]).inv() * sp.diag(K1 * x3, K2 * x4)
    symbol = alpha * sp.eye(2) + sp.Matrix([c1 * delta_u.row(1), c2 * delta_u.row(0)])
    D = k1 * k2 - q1 * q2
    determinant = sp.expand(sp.simplify(symbol.det() * D**2))
    trace = (c1 * q2 * K1 * x3 + c2 * q1 * K2 * x4) / D
    claimed = alpha**2 + trace * alpha - c1 * c2 * K1 * K2 * x3 * x4 / D
    discriminant = sp.expand(D**2 * (trace**2 + 4 * c1 * c2 * K1 * K2 * x3 * x4 / D))
    form = sp.Matrix(2, 2, lambda i, j: sp.diff(discriminant, (x3, x4)[i], (x3, x4)[j]) / 2)
    # For a binary form a negative determinant means both signs occur.
    form_determinant = sp.factor(form.det())
    return dict(symbols=(k1, k2, q1, q2, K1, K2, c1, c2),
                characteristic_identity=sp.simplify(sp.expand(determinant / D**2 - claimed)) == 0,
                form_determinant=form_determinant,
                indefinite_identity=sp.simplify(form_determinant + 4 * (c1 * c2 * K1 * K2)**2 * k1 * k2 * D) == 0)


def cross_values(game):
    """Polynomials c_i at the exact zero-response value, in centered coordinates."""
    out = []
    for i in range(2):
        j = 1 - i
        out.append(-game.damage[i] * (1 - game.state[j]) + game.q[i] * game.stage[i]
                   + game.kappa[j] * game.v0[i].diff(_VARIABLES[2 + j]))
    return tuple(out)


def certified_cross_signs(game, box):
    centered = tuple((sp.Rational(str(a)) - c, sp.Rational(str(b)) - c) for (a, b), c in zip(box, game.center))
    return tuple(_box_range(c, centered) for c in cross_values(game))


def actions_from_gradient(z, gradient, p):
    """Interior stage solution, coded from the blueprint's first-order conditions."""
    matrix = np.array([[p.k_u, -p.q_u], [-p.q_c, p.k_c]])
    rhs = [p.a_u * (1 - z[0]) + p.kappa_c * gradient[0, 2], p.a_c * (1 - z[1]) + p.kappa_u * gradient[1, 3]]
    return np.linalg.solve(matrix, rhs)


def hamiltonian(z, gradient, p):
    from .primitives import dynamics, payoffs
    u = actions_from_gradient(z, gradient, p)
    return np.array(payoffs(z, *u, p)) + gradient @ dynamics(z, *u, p)


def numerical_symbol(z, gradient, xi, p, step=1e-5):
    """Differentiate the original nonlinear Hamiltonians in the value gradient."""
    out = np.empty((2, 2))
    for k in range(2):
        shift = np.zeros((2, 4))
        shift[k] = xi
        out[:, k] = (hamiltonian(z, gradient + step * shift, p) - hamiltonian(z, gradient - step * shift, p)) / (2 * step)
    return out


def formula_symbol(z, gradient, xi, p):
    from .primitives import dynamics
    u = actions_from_gradient(z, gradient, p)
    c1 = -p.d_u * (1 - z[1]) + p.q_u * u[0] + p.kappa_u * gradient[0, 3]
    c2 = -p.d_c * (1 - z[0]) + p.q_c * u[1] + p.kappa_c * gradient[1, 2]
    D = p.k_u * p.k_c - p.q_u * p.q_c
    n = np.array([[c1 * p.q_c * p.kappa_c * xi[2], c1 * p.k_u * p.kappa_u * xi[3]],
                  [c2 * p.k_c * p.kappa_c * xi[2], c2 * p.q_u * p.kappa_u * xi[3]]]) / D
    return dynamics(z, *u, p) @ xi * np.eye(2) + n, (c1, c2)


def zero_response_gradient(game, z):
    point = dict(zip(_VARIABLES, [sp.Rational(str(a)) - c for a, c in zip(z, game.center)]))
    return np.array([[float(v.diff(x).eval(point)) for x in _VARIABLES] for v in game.v0])


def homogeneous_basis(n):
    return [e for e in product(range(n + 1), repeat=4) if sum(e) == n]


def homogeneous_operator(game, n):
    """Degree-preserving part of the zero-response transport on degree-n pairs.

    Drift is affine and vanishes at the center; c_i is affine. Constant parts
    of c_i lower polynomial degree. The full operator is therefore block
    triangular by degree, with these diagonal blocks. Entries are rational.
    """
    basis = homogeneous_basis(n)
    index = {e: i for i, e in enumerate(basis)}
    size = len(basis)
    drift = [[f.diff(v).eval({x: 0 for x in _VARIABLES}) for v in _VARIABLES] for f in game.f0]
    slopes = [[c.diff(v).eval({x: 0 for x in _VARIABLES}) for v in _VARIABLES] for c in cross_values(game)]
    reaction = sp.Matrix([[game.cost[0], -game.q[0]], [-game.q[1], game.cost[1]]]).inv()
    entries = {}

    def put(row, col, value):
        if value:
            entries[row, col] = entries.get((row, col), 0) + value

    for col, e in enumerate(basis):
        for l in range(4):
            if not e[l]:
                continue
            for m in range(4):
                target = list(e)
                target[l] -= 1
                target[m] += 1
                row = index[tuple(target)]
                for k in range(2):
                    put(k * size + row, k * size + col, e[l] * drift[l][m])
                if l >= 2:
                    k = l - 2  # only own-pipeline derivatives move actions
                    for i in range(2):
                        put(i * size + row, k * size + col, e[l] * slopes[i][m] * reaction[1 - i, k] * game.kappa[k])
    return entries, 2 * size


def nonsingular_mod_prime(entries, size, shift, prime=2_147_483_629):
    """Exact sufficient check: a unit determinant modulo a prime is nonzero in Q."""
    def reduce(x):
        x = sp.Rational(x)
        if x.q % prime == 0:
            raise ValueError("Unusable prime")
        return int(x.p) % prime * pow(int(x.q), -1, prime) % prime

    a = np.zeros((size, size), dtype=np.int64)
    np.fill_diagonal(a, reduce(shift))
    for (i, j), v in entries.items():
        a[i, j] = (a[i, j] - reduce(v)) % prime
    for col in range(size):
        pivots = np.flatnonzero(a[col:, col])
        if not len(pivots):
            return False
        if pivots[0]:
            a[[col, col + pivots[0]]] = a[[col + pivots[0], col]]
        inverse = pow(int(a[col, col]), -1, prime)
        rows = col + 1 + np.flatnonzero(a[col + 1:, col])
        factor = a[rows, col] * inverse % prime
        a[rows, col:] = (a[rows, col:] - factor[:, None] * a[col, col:] % prime) % prime
    return True


def dense(entries, size):
    out = np.zeros((size, size))
    for (i, j), v in entries.items():
        out[i, j] = float(v)
    return out
