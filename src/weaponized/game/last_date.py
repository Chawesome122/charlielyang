"""The game with short periods and a last date, solved backwards. Only country 1's target responds.

In each period both sides see the state and choose at the same time. The state then moves by one Euler step of
length tau, and after the last date nothing is earned. Backward induction leaves no choice of equilibrium as long as
each period's game has one, so it shows which of the equilibria of Theorem S3 such a game leads to (Theorem S4).
Country 2's target does not respond, so its capability is kept at rest. All parameters are hypothetical.

Going back one period uses the slope of the values in s_1. The proof pays for that with power series that converge
beyond the pipeline S_1 at which the single controller of Theorem S3 would rest. S_1 can be negative. So the polynomials
are fitted down to below S_1. Fitted on [0, 1] alone they magnify rounding errors, in Example 3 without bound.
"""
from fractions import Fraction
from math import factorial

import numpy as np
from numpy.polynomial import chebyshev as cheb


def static(game, r1, r2):
    """Static equilibrium at given capabilities."""
    a, k, q = (np.asarray(game[x], float) for x in ("a", "cost", "q"))
    det = k[0]*k[1] - q[0]*q[1]
    m = 1 - np.asarray(r1, float), 1 - np.asarray(r2, float)
    return (k[1]*a[0]*m[0] + q[0]*a[1]*m[1])/det, (k[0]*a[1]*m[1] + q[1]*a[0]*m[0])/det


def first_order(game, periods, tau):
    """Slope of country 1's long-run log leverage in its target's response, at zero, if both follow the rule of the
    first of `periods` periods. Needs h_1 = 0. Exact recursions at the rest state, from the proof of Theorem S4."""
    if game["h"][0] != 0:
        raise ValueError("the recursion needs a controller without pipeline damage")
    a, d, q, k, g, de, ka, rho = (np.asarray(game[x], float) for x in ("a", "damage", "q", "cost", "growth", "delta", "kappa", "discount"))
    r = g/(g + de)
    m, det = 1 - r, k[0]*k[1] - q[0]*q[1]
    u1, u2 = static(game, *r)
    loss, keep = q[0]*u1 - d[0]*m[1], 1 - rho[0]*tau
    X = P = 0.                                    # slope of country 1's value in r_1, and its mixed slope in s_1 and the response
    for _ in range(periods - 1):                  # from the last period back to the second
        P = keep*((1 - ka[0]*tau)*P + tau*g[0]*m[0]*X)
        X = tau*(-a[0]*u1 - loss*q[1]*a[0]/det) + keep*(1 - tau*(g[0] + de[0]))*X
    ahead = ka[0]*k[1]/det*keep*P                 # change of the first rule at a given state
    own = k[1]*a[0]/det                           # slope of the static rule in what the target lacks
    dm = -r[0]*m[0]*u1
    return dm/m[0] + (own*dm + ahead)/u1


def curvature_from_a_kink(game, periods, tau, width):
    """Second derivative in s_1, at the rest state, of country 1's value `periods` periods before the end if
    sqrt(y^2 + width^2), y = s_1 - u_1, is left at the end. Per unit left, to first order, zero response, h_1 = 0.
    Exact: one period back turns w(y) into (1 - rho tau)[w + tau b w'] at (1 - kappa tau) y."""
    if game["h"][0] != 0:
        raise ValueError("needs a controller without pipeline damage")
    a, d, q, k, g, de, ka, rho = ([Fraction(str(x)) for x in game[name]] for name in ("a", "damage", "q", "cost", "growth", "delta", "kappa", "discount"))
    tau, width = Fraction(str(tau)), Fraction(str(width))
    m, det = [de[i]/(g[i] + de[i]) for i in (0, 1)], k[0]*k[1] - q[0]*q[1]
    b = ka[0]*q[1]/det*(q[0]*(k[1]*a[0]*m[0] + q[0]*a[1]*m[1])/det - d[0]*m[1])
    slower, slopes = 1 - ka[0]*tau, [Fraction(1)]                # coefficients of the operators' product in d/dy
    for j in range(periods):
        slopes = [x + y*tau*b*slower**j for x, y in zip(slopes + [0], [0] + slopes)]
    half, total = Fraction(1), Fraction(0)                       # binomial(1/2, n)
    for n in range(periods//2 + 2):
        if n and 2*n - 2 <= periods:
            total += slopes[2*n - 2]*width*half*factorial(2*n)/width**(2*n)
        half *= (Fraction(1, 2) - n)/(n + 1)
    return float((1 - rho[0]*tau)**periods*slower**(2*periods)*total)


class LastDate:
    """Backward induction with values as Chebyshev polynomials in (r_1, s_1, s_2). Restrictions are not cut off at 0 and
    1. `least` and `largest` record them on states with pipelines in [0, 1], to show that no cut is needed."""

    def __init__(self, game, response, tau=.1, degree=(4, 10, 3), end=None, lowest_pipeline=None):
        self.a, self.d, self.q, self.k, self.g, self.de, self.ka, self.rho, self.h, self.b = (
            np.asarray(game[x], float) for x in ("a", "damage", "q", "cost", "growth", "delta", "kappa", "discount", "h", "b"))
        self.beta, self.tau, self.degree = response, tau, degree
        self.det = self.k[0]*self.k[1] - self.q[0]*self.q[1]
        self.m2 = self.de[1]/(self.g[1] + self.de[1])
        u1, u2 = static(game, self.at_rest(0.), 1 - self.m2)
        loss = self.q[0]*u1 - self.d[0]*self.m2 - self.ka[1]*self.h[0]*u2/(self.rho[0] + self.ka[1])
        reach = self.q[1]*loss/self.det                          # S_1 - u_1
        self.low = np.array([self.at_rest(0.) - .01, min(0., u1 + 1.15*reach) if lowest_pipeline is None else lowest_pipeline, 0])
        self.high = np.array([min(self.at_rest(1.) + .01, .999), 1, 1])
        axes = [np.cos(np.pi*(np.arange(n + 1) + .5)/(n + 1)) for n in degree]
        x = np.stack(np.meshgrid(*axes, indexing="ij"), -1).reshape(-1, 3)
        self.z = self.low + (x + 1)/2*(self.high - self.low)
        self.fit = np.linalg.inv(self.basis(self.z))
        self.values = np.zeros((2, len(self.z)))
        if end is not None:
            self.values = np.array([self.fit@(f(*self.z.T)*np.ones(len(self.z))) for f in end])
        self.actions = self.stage(np.zeros((2, len(self.z))))
        self.actual = self.z[:, 1] >= 0
        self.least, self.largest = self.actions[:, self.actual].min(), self.actions[:, self.actual].max()

    def at_rest(self, s):
        up = self.g[0]*np.exp(self.beta*s)
        return up/(up + self.de[0])

    def basis(self, z, along=None):
        x, parts = 2*(z - self.low)/(self.high - self.low) - 1, []
        for l, n in enumerate(self.degree):
            v = cheb.chebvander(x[:, l], n)
            if along == l:
                slopes = np.zeros((n + 1, n + 1))
                for j in range(1, n + 1):
                    c = cheb.chebder(np.eye(n + 1)[j])
                    slopes[:len(c), j] = c
                v = v@slopes*2/(self.high[l] - self.low[l])
            parts.append(v)
        return np.einsum("ni,nj,nk->nijk", *parts).reshape(len(z), -1)

    def stage(self, shadow):
        """Restrictions at the nodes, given what a fuller pipeline is worth to its controller in the next period."""
        w1, w2 = self.a[0]*(1 - self.z[:, 0]) + shadow[0], self.a[1]*self.m2 + shadow[1]
        return np.array([(self.k[1]*w1 + self.q[0]*w2)/self.det, (self.k[0]*w2 + self.q[1]*w1)/self.det])

    def following(self, u):
        r, s1, s2 = self.z.T
        return np.stack([r + self.tau*(self.g[0]*(1 - r)*np.exp(self.beta*s1) - self.de[0]*r),
                         s1 + self.tau*self.ka[0]*(u[0] - s1), s2 + self.tau*self.ka[1]*(u[1] - s2)], -1)

    def back(self, periods, tolerance=1e-13):
        """Go `periods` periods further back from the last date."""
        r, s1, s2 = self.z.T
        keep, m1, m2 = 1 - self.rho*self.tau, 1 - r, self.m2
        for _ in range(periods):
            u = self.actions
            for _ in range(200):
                there = self.following(u)
                new = self.stage(np.array([keep[i]*self.ka[i]*self.basis(there, i + 1)@self.values[i] for i in (0, 1)]))
                moved, u = np.abs(new - u).max(), new
                if not moved < 1e6:
                    raise ArithmeticError("backward induction broke down")
                if moved < tolerance:
                    break
            else:
                raise ArithmeticError("one period's game was not solved")
            self.actions, there = u, self.basis(self.following(u))
            now = (self.a[0]*u[0]*m1 - self.d[0]*u[1]*m2 - self.k[0]*u[0]**2/2 - self.h[0]*s2**2/2 + self.b[0]*(1 - m2) + self.q[0]*u[0]*u[1],
                   self.a[1]*u[1]*m2 - self.d[1]*u[0]*m1 - self.k[1]*u[1]**2/2 - self.h[1]*s1**2/2 + self.b[1]*r + self.q[1]*u[0]*u[1])
            self.values = np.array([self.fit@(self.tau*now[i] + keep[i]*there@self.values[i]) for i in (0, 1)])
            self.least, self.largest = min(self.least, u[:, self.actual].min()), max(self.largest, u[:, self.actual].max())
        return self

    def rest(self):
        """Where the rule of the current period leads if it is followed for ever: restrictions, capability, log leverage."""
        rules, z = self.fit@self.actions.T, np.array([self.at_rest(.3), .3, .3])
        for _ in range(5000):
            u = (self.basis(z[None])@rules)[0]
            new = np.array([self.at_rest(z[1]), *(z[1:] + .3*(u - z[1:]))])
            moved, z = np.abs(new - z).max(), new
            if moved < 1e-13:
                break
        return dict(restriction=z[1], rival_restriction=z[2], target_capability=z[0], log_leverage=np.log(z[1]*(1 - z[0])))
