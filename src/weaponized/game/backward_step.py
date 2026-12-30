"""One backward period of the game with a last date, as a map on power series (proof of Theorem S4(b)).

beta_2 = 0 and h_1 = 0. The second capability is held at rest, so series are in x = r_1 - rest and y = s_1 - u_1(static).
Country 1's value from the next period on is W0_n(x) + w(x, y), with W0_n its value at zero response and n periods left.
With disc = 1 - rho tau, c = disc kappa k_2/det and the next state z' = (x', y0' + tau kappa c p):

    p = w_y(z')                                                        (implicit)
    F_n(w) = disc [w(z') + W0_n(x') - W0_n(x0')] + tau gamma p + tau e p^2

Derivative of the step in w, in a direction D. Differentiate the line for p:  dp = D_y(z')/(1 - tau kappa c w_yy(z')). Then

    dF_n(w)[D] = disc D(z') + tau A D_y(z'),    A = (gamma + (disc kappa c + 2 e) p)/(1 - tau kappa c w_yy(z')).

Shift inequality, for |x'| <= R and |y'| <= Y - tau B in the norm |f| = sum |f_ac| R^a Y^c:  |f(z')| + tau B |f_y(z')| <= |f|.
So |A| <= disc B gives |dF_n(w)[D]| <= disc |D|, and along a segment |F_n(w) - F_n(v)| <= (1 - rho tau) |w - v|.
Double precision and truncated series. This illustrates the proof and does not replace it.
"""

import numpy as np
from scipy.signal import convolve2d


class Step:
    def __init__(self, game, response, tau, radius=(.02, 3.), order=(5, 14)):
        a, d, q, k, g, de, ka, rho = (np.asarray(game[x], float) for x in ("a", "damage", "q", "cost", "growth", "delta", "kappa", "discount"))
        self.shape = tuple(n + 1 for n in order)
        self.weight = np.outer(float(radius[0]) ** np.arange(self.shape[0]), float(radius[1]) ** np.arange(self.shape[1]))
        self.radius, self.tau, self.beta, self.rho, self.kappa = radius, tau, response, rho[0], ka[0]
        det = k[0] * k[1] - q[0] * q[1]
        rest, m2 = g[0] / (g[0] + de[0]), de[1] / (g[1] + de[1])
        m = 1 - rest
        self.u = (k[1] * a[0] * m + q[0] * a[1] * m2) / det, (k[0] * a[1] * m2 + q[1] * a[0] * m) / det
        slope = -k[1] * a[0] / det, -q[1] * a[0] / det                     # of the static actions in x
        self.disc = 1 - self.rho * tau
        self.c = self.disc * self.kappa * k[1] / det
        self.e = self.c ** 2 * (-k[0] / 2 + q[0] * q[1] / k[1])
        loss = self.poly((0, 0, q[0] * self.u[0] - d[0] * m2), (1, 0, q[0] * slope[0]))
        self.gamma = self.disc * self.kappa * q[1] / det * loss
        self.b = self.kappa * q[1] * abs(loss[0, 0]) / det
        x, y, one = self.poly((1, 0, 1.)), self.poly((0, 1, 1.)), self.poly((0, 0, 1.))
        self.one = one
        grow, term = np.zeros(self.shape), np.exp(response * self.u[0]) * one
        for n in range(1, self.shape[1] + 1):                               # e^{beta s}
            grow, term = grow + term, response / n * self.mul(term, y)
        self.x1 = x + tau * (g[0] * self.mul(m * one - x, grow) - de[0] * (rest * one + x))
        self.x0 = (1 - tau * (g[0] + de[0])) * x
        self.y0 = (1 - self.kappa * tau) * y + tau * self.kappa * slope[0] * x
        one1, two1 = self.u[0] * one + slope[0] * x, self.u[1] * one + slope[1] * x
        self.pay = (a[0] * self.mul(one1, m * one - x) - d[0] * m2 * two1 - k[0] / 2 * self.mul(one1, one1) + q[0] * self.mul(one1, two1))

    def poly(self, *terms):
        out = np.zeros(self.shape)
        for i, j, v in terms:
            out[i, j] = v
        return out

    def mul(self, f, g):
        return convolve2d(f, g)[:self.shape[0], :self.shape[1]]

    def norm(self, f):
        return float((abs(f) * self.weight).sum())

    def dy(self, f):
        out = np.zeros(self.shape)
        out[:, :-1] = f[:, 1:] * np.arange(1, self.shape[1])
        return out

    def dx(self, f):
        out = np.zeros(self.shape)
        out[:-1] = f[1:] * np.arange(1, self.shape[0])[:, None]
        return out

    def at(self, f, x, y):
        """f(x, y) by Horner's rule in truncated series."""
        out = np.zeros(self.shape)
        for i in range(self.shape[0] - 1, -1, -1):
            row = np.zeros(self.shape)
            for j in range(np.flatnonzero(f[i])[-1] if f[i].any() else 0, -1, -1):
                row = self.mul(row, y) + f[i, j] * self.one
            out = self.mul(out, x) + row
        return out

    def implicit(self, w):
        v, p = self.dy(w), np.zeros(self.shape)
        for _ in range(60):
            y = self.y0 + self.tau * self.kappa * self.c * p
            new = self.at(v, self.x1, y)
            gap, p = self.norm(new - p), new
            if gap < 1e-15:
                break
        return p, self.y0 + self.tau * self.kappa * self.c * p

    def quiet(self, W0):
        """One period earlier at zero response."""
        return self.disc * self.at(W0, self.x0, self.y0) + self.tau * self.pay

    def back(self, w, W0):
        p, y = self.implicit(w)
        return (self.disc * (self.at(w, self.x1, y) + self.at(W0, self.x1, y) - self.at(W0, self.x0, y))
                + self.tau * self.mul(self.gamma, p) + self.tau * self.e * self.mul(p, p))

    def factor(self, w):
        """The series A of the header."""
        p, y = self.implicit(w)
        bend = self.tau * self.kappa * self.c * self.at(self.dy(self.dy(w)), self.x1, y)
        inverse, term = np.zeros(self.shape), self.one
        for _ in range(40):
            inverse, term = inverse + term, self.mul(term, bend)
        return self.mul(self.gamma + (self.disc * self.kappa * self.c + 2 * self.e) * p, inverse), y

    def linear(self, w, D):
        A, y = self.factor(w)
        return self.disc * self.at(D, self.x1, y) + self.tau * self.mul(A, self.at(self.dy(D), self.x1, y))

    def room(self, w):
        """How far next states stay inside the polydisc, per unit of tau, against what the step needs."""
        A, y = self.factor(w)
        B = (self.radius[1] - self.norm(y)) / self.tau
        return dict(pipeline_room=B, needed=self.norm(A) / self.disc, capability_room=(self.radius[0] - self.norm(self.x1)) / self.tau / self.radius[0])

    def run(self, periods):
        w, W0, rows = np.zeros(self.shape), np.zeros(self.shape), []
        for n in range(periods):
            new = self.back(w, W0)
            rows.append((self.norm(self.dy(new)), self.norm(self.dx(new)), self.norm(new - w)))
            w, W0 = new, self.quiet(W0)
        return w, rows
