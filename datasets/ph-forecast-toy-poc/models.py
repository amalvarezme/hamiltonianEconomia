"""Models of the r06 proposal on the toy set (S2): port-Hamiltonian forecaster (Ec. 1, 3, 4),
control (a) unstructured recurrent network, control (b) generic stable neural ODE, and
non-ML baselines. float64 throughout (the discrete-gradient correction divides by ||dx||^2)."""
import math

import numpy as np
import torch
import torch.nn as nn

torch.set_default_dtype(torch.float64)

D, K, HIST = 3, 4, 6
ADAPTIVE_LADDER = (2, 4, 8, 16)
NATIVE, FIRST_RELEASE, INTERP = 0, 1, 2


def mlp(sizes):
    layers = []
    for i in range(len(sizes) - 1):
        layers.append(nn.Linear(sizes[i], sizes[i + 1]))
        if i < len(sizes) - 2:
            layers.append(nn.Tanh())
    return nn.Sequential(*layers)


# --------------------------------------------------------------------------- cores
class ImplicitCore(nn.Module):
    """Implicit step x' = x + h * rate(x, x', w) solved by fixed-point iteration.

    The iteration runs without autograd to `tol`; the returned state is re-evaluated with
    `n_grad` differentiable iterations (one-/two-step implicit gradient, exact in the limit
    of a contraction with small Lipschitz constant)."""

    tol = 1e-10
    max_iter = 60
    n_grad = 2
    month_ratio_max = float("nan")      # worst contraction ratio / least converged fraction since reset_month()
    month_conv_min = 1.0

    def reset_month(self):
        self.month_ratio_max, self.month_conv_min = float("nan"), 1.0

    def month_bad(self):
        """Contraction gate of the adaptive substeps: ratio > 0.5 or the iteration did not converge."""
        return self.month_conv_min < 1.0 or (self.month_ratio_max == self.month_ratio_max and self.month_ratio_max > 0.5)

    def _note(self, ratio, conv):
        self.month_conv_min = min(self.month_conv_min, conv)
        if ratio == ratio and not (self.month_ratio_max == self.month_ratio_max and self.month_ratio_max >= ratio):
            self.month_ratio_max = ratio

    def rate(self, x, xp, w, collect=False):
        raise NotImplementedError

    def phi(self, x, xp, w, h, collect=False):
        r, aux = self.rate(x, xp, w, collect)
        return x + h * r, aux

    def substep(self, x, w, h, collect=False):
        # explicit Euler predictor
        with torch.no_grad():
            xp = self.phi(x, x, w, h)[0]
            its, ratio = 0, float("nan")
            prev = None
            for its in range(1, self.max_iter + 1):
                xn = self.phi(x, xp, w, h)[0]
                err = (xn - xp).abs().amax(-1)
                if prev is not None and prev.max() > 0:
                    ratio = float((err.max() / prev.max()).item())
                prev = err
                xp = xn
                if err.max() < self.tol:
                    break
            conv = (err < self.tol).double().mean()
            self._note(ratio, float(conv.item()))
        for _ in range(self.n_grad):
            xp = self.phi(x, xp, w, h)[0]
        if not collect:
            return xp, None
        with torch.no_grad():
            xn, aux = self.phi(x, xp, w, h, collect=True)
            r = xp - xn  # step residual at the returned state
            aux = dict(aux)
            aux["res_norm"] = r.norm(dim=-1)
            aux["iters"] = its
            aux["converged_frac"] = conv
            aux["contraction_ratio"] = ratio
            if "gbar" in aux:
                aux["gbar_dot_r"] = (aux["gbar"] * r).sum(-1)
                dH = self.H(xp) - self.H(x)
                aux["balance_err"] = dH - (h * (-aux["diss"] + aux["power"].sum(-1)))
        return xp, aux


class PHCore(ImplicitCore):
    """Ec. 1 and Ec. 3. H = 1/2 x'Mx + psi(x), M = BB' + m0 I, psi = nu*softplus(MLP) >= 0.
    J = A - A', R = LL' + eps I, G; all three evaluated at the midpoint (A2)."""

    def __init__(self, hid=16, eps=1e-2, rho=1e-6, psi_hid=8, nu=0.05, m0=0.1, n_drivers=K):
        super().__init__()
        self.eps, self.rho, self.nu, self.m0 = eps, rho, nu, m0
        self.nd = n_drivers
        self.B = nn.Parameter(0.4 * torch.eye(D) + 0.05 * torch.randn(D, D))
        self.psi_W1 = nn.Parameter(0.5 * torch.randn(psi_hid, D))
        self.psi_b1 = nn.Parameter(torch.zeros(psi_hid))
        self.psi_w2 = nn.Parameter(0.3 * torch.randn(psi_hid))
        self.psi_b2 = nn.Parameter(torch.zeros(()))
        self.l1 = nn.Linear(D, hid)
        self.l2 = nn.Linear(hid, D * D + D * D + D * n_drivers)
        with torch.no_grad():
            self.l2.weight.mul_(0.02)
            b = torch.zeros(D * D + D * D + D * n_drivers)
            b[: D * D] = 0.2 * torch.randn(D * D)                         # A
            b[D * D: D * D + D * D] = (0.25 * torch.eye(D)).reshape(-1)    # L (lower part used)
            b[2 * D * D:] = 0.1 * torch.randn(D * n_drivers)               # G
            self.l2.bias.copy_(b)

    # --- Hamiltonian
    def M(self):
        return self.B @ self.B.T + self.m0 * torch.eye(D, device=self.B.device, dtype=self.B.dtype)

    def _psi_s(self, x):
        return torch.tanh(x @ self.psi_W1.T + self.psi_b1), None

    def psi(self, x):
        t, _ = self._psi_s(x)
        return self.nu * torch.nn.functional.softplus(t @ self.psi_w2 + self.psi_b2)

    def H(self, x):
        return 0.5 * torch.einsum("bi,ij,bj->b", x, self.M(), x) + self.psi(x)

    def gradH(self, x):
        t, _ = self._psi_s(x)
        s = t @ self.psi_w2 + self.psi_b2
        coef = self.nu * torch.sigmoid(s)                                    # d softplus / ds
        gpsi = (coef[:, None] * (self.psi_w2 * (1 - t ** 2))) @ self.psi_W1  # B x D
        return x @ self.M() + gpsi

    def mats(self, xb):
        h = torch.tanh(self.l1(xb))
        o = self.l2(h)
        n = xb.shape[0]
        A = o[:, : D * D].reshape(n, D, D)
        Lm = torch.tril(o[:, D * D: 2 * D * D].reshape(n, D, D))
        G = o[:, 2 * D * D:].reshape(n, D, self.nd)
        J = A - A.transpose(-1, -2)
        R = Lm @ Lm.transpose(-1, -2) + self.eps * torch.eye(D, device=Lm.device, dtype=Lm.dtype)
        return J, R, G

    def dgrad(self, x, xp):
        """Midpoint discrete gradient (Ec. 3). Returns (gradbar, fallback_mask)."""
        xb = 0.5 * (x + xp)
        dx = xp - x
        g1 = self.gradH(xb)
        n2 = (dx * dx).sum(-1)
        fb = n2.sqrt() < self.rho
        num = self.H(xp) - self.H(x) - (g1 * dx).sum(-1)
        corr = torch.where(fb, torch.zeros_like(n2), num / torch.clamp(n2, min=self.rho ** 2))
        return g1 + corr[:, None] * dx, fb

    def rate(self, x, xp, w, collect=False):
        xb = 0.5 * (x + xp)
        gbar, fb = self.dgrad(x, xp)
        J, R, G = self.mats(xb)
        r = torch.einsum("bij,bj->bi", J - R, gbar) + torch.einsum("bij,bj->bi", G, w)
        if not collect:
            return r, None
        power = gbar.unsqueeze(-1).mul(G).sum(-2) * w                        # P_k = gbar' g_k w_k
        diss = torch.einsum("bi,bij,bj->b", gbar, R, gbar)
        return r, dict(gbar=gbar, fallback=fb, power=power, diss=diss,
                       gnorm=G.norm(dim=-2))

    def bounds(self, W):
        """Ultimate-boundedness quantities of A1 for a bounded input ||w|| <= W (empirical g_max, L_psi)."""
        with torch.no_grad():
            M = self.M()
            lam_min = torch.linalg.eigvalsh(M).min().item()
            lam_max = torch.linalg.eigvalsh(M).max().item()
            x = torch.randn(4000, D, device=self.B.device, dtype=self.B.dtype) * 3.0
            _, _, G = self.mats(x)
            gmax = G.norm(dim=-2).max().item()
            # |grad psi| <= nu * sigma_max(W1) * ||w2||  (sigmoid <= 1, 1 - tanh^2 <= 1)
            Lpsi = self.nu * torch.linalg.matrix_norm(self.psi_W1, 2).item() * self.psi_w2.norm().item()
            radius = (math.sqrt(self.nd) * gmax * W / self.eps + Lpsi) / lam_min
            psi0 = self.psi(torch.zeros(1, D, device=self.B.device, dtype=self.B.dtype)).item()
            H_ball = 0.5 * lam_max * radius ** 2 + psi0 + Lpsi * radius
        return dict(radius=radius, gmax=gmax, Lpsi=Lpsi, H_ball=H_ball, lam_min=lam_min)


class SNLinear(nn.Linear):
    """Linear layer with exact spectral normalization: W / max(1, sigma_max(W)), Lipschitz <= 1."""

    def weight_sn(self):
        s = torch.linalg.matrix_norm(self.weight, 2)
        return self.weight / torch.clamp(s, min=1.0)

    def forward(self, x):
        return torch.nn.functional.linear(x, self.weight_sn(), self.bias)


class BCore(ImplicitCore):
    """Control (b): xdot = -kappa x + f(x) + G(x) w, f spectrally normalized (Lip <= 1), kappa > 1
    (fixed 1.5 by default, or 1 + softplus(theta) if learned); same implicit midpoint solver."""

    def __init__(self, hf=16, hg=16, kappa=1.5, learn_kappa=False, n_drivers=K):
        super().__init__()
        self.nd = n_drivers
        self.f_layers = nn.ModuleList([SNLinear(D, hf), SNLinear(hf, D)])
        self.g = mlp([D, hg, D * n_drivers])
        with torch.no_grad():
            self.g[-1].weight.mul_(0.1)
        self.learn = learn_kappa
        if learn_kappa:
            self.kappa_raw = nn.Parameter(torch.tensor(math.log(math.expm1(kappa - 1.0))))
        else:
            self.register_buffer("kappa_fixed", torch.tensor(kappa))

    def kappa(self):
        return 1.0 + torch.nn.functional.softplus(self.kappa_raw) if self.learn else self.kappa_fixed

    def f(self, x):
        return self.f_layers[1](torch.tanh(self.f_layers[0](x)))

    def H(self, x):
        return x.new_zeros(x.shape[0])

    def rate(self, x, xp, w, collect=False):
        xb = 0.5 * (x + xp)
        G = self.g(xb).reshape(-1, D, self.nd)
        return -self.kappa() * xb + self.f(xb) + torch.einsum("bij,bj->bi", G, w), None


class ACore(nn.Module):
    """Control (a): unstructured recurrent network x' = x + h * N([x, w])."""

    def __init__(self, hid=16, n_drivers=K):
        super().__init__()
        self.net = mlp([D + n_drivers, hid, hid, D])
        with torch.no_grad():
            self.net[-1].weight.mul_(0.1)

    def H(self, x):
        return x.new_zeros(x.shape[0])

    def substep(self, x, w, h, collect=False):
        return x + h * self.net(torch.cat([x, w], -1)), None


# ------------------------------------------------------------------- forecaster
class Forecaster(nn.Module):
    """Encoder -> latent core (S substeps per month) -> shared observation head, Ec. 4 NLL.

    kind: "ph" | "a" | "b". width: int (ph hidden, a hidden) or (hf, hg) for b."""

    def __init__(self, kind, width=16, S=2, single_var=False, sigma_fr_std=0.5, kappa=1.5,
                 learn_kappa=False, eps=1e-2, rho=1e-6, nu=0.05, n_drivers=K, n_extra_obs=0, adaptive=False):
        """n_drivers: K, or K+1 when a placebo driver is appended; n_extra_obs: extra observed channels
        (history only) appended after the drivers in `hw`; adaptive: raise S per month (2/4/8/16, never
        below `S`) while the fixed-point contraction ratio exceeds 0.5 or the iteration did not converge."""
        super().__init__()
        self.kind, self.S, self.single_var, self.adaptive = kind, S, single_var, adaptive
        self.nd, self.n_extra_obs = n_drivers, n_extra_obs
        self.s_used = []
        self.core = {"ph": lambda: PHCore(width, eps=eps, rho=rho, nu=nu, n_drivers=n_drivers),
                     "a": lambda: ACore(width, n_drivers=n_drivers),
                     "b": lambda: BCore(width[0], width[1], kappa, learn_kappa, n_drivers=n_drivers)}[kind]()
        self.enc = mlp([HIST * (1 + n_drivers + n_extra_obs), 16, D])
        self.head = mlp([D, 8, 1])
        n_sig = 1 if single_var else 2
        self.log_sig = nn.Parameter(torch.full((n_sig,), math.log(0.2)))
        self.register_buffer("sigma_fr", torch.tensor(float(sigma_fr_std)))

    def n_params(self):
        return sum(p.numel() for p in self.parameters())

    def sigmas(self):
        """sigma per class [native, first_release, interpolated] in standardized units."""
        s = torch.exp(self.log_sig)
        if self.single_var:
            return torch.stack([s[0], s[0], s[0]])
        return torch.stack([s[0], self.sigma_fr, s[1]])

    def encode(self, hy, hw):
        return self.enc(torch.cat([hy, hw.reshape(hw.shape[0], -1)], -1))

    def observe(self, x):
        return self.head(x).squeeze(-1)

    def _substeps(self, x, w, S, collect):
        h = 1.0 / S
        auxs = []
        for _ in range(S):
            x, aux = self.core.substep(x, w, h, collect)
            auxs.append(aux)
        return x, auxs

    def month(self, x, w, collect=False):
        if not (self.adaptive and isinstance(self.core, ImplicitCore)):
            self.s_used.append(self.S)
            return self._substeps(x, w, self.S, collect)
        ladder = [s for s in ADAPTIVE_LADDER if s >= self.S] or [ADAPTIVE_LADDER[-1]]
        for i, S in enumerate(ladder):
            self.core.reset_month()
            xn, auxs = self._substeps(x, w, S, collect)
            if i == len(ladder) - 1 or not self.core.month_bad():
                break
        self.s_used.append(S)
        return xn, auxs

    def rollout(self, x0, w_seq, collect=False):
        """x0: B x D state at the last observed month; w_seq: B x T x K driver used for each step.
        Returns states B x T x D (state after each month) and, if collect, per-driver accumulated
        |power| Pi (B x T x K, Ec. 6 summed over substeps with dt/S) plus solver diagnostics."""
        x = x0
        self.s_used = []
        outs, pis, diag = [], [], []
        for t in range(w_seq.shape[1]):
            x, auxs = self.month(x, w_seq[:, t], collect)
            outs.append(x)
            if collect and auxs[0] is not None:
                pis.append(sum((a["power"].abs() / len(auxs)) for a in auxs))
                diag.append(dict(
                    S=len(auxs),
                    res=max(a["res_norm"].max().item() for a in auxs),
                    fb=sum(a["fallback"].double().sum().item() for a in auxs),
                    n=sum(a["fallback"].numel() for a in auxs),
                    iters=max(a["iters"] for a in auxs),
                    conv=min(a["converged_frac"].item() for a in auxs),
                    ratio=max([a["contraction_ratio"] for a in auxs if a["contraction_ratio"] == a["contraction_ratio"]] or [float("nan")]),
                    bal=max(a["balance_err"].abs().max().item() for a in auxs),
                    gmax=max(a["gnorm"].max().item() for a in auxs)))
        states = torch.stack(outs, 1)
        if collect:
            return states, (torch.stack(pis, 1) if pis else None), diag
        return states, None

    def nll(self, ystd, cls, mask, yhat_std):
        sig = self.sigmas()[cls]
        r = (ystd - yhat_std) / sig
        per = 0.5 * r * r + torch.log(sig)
        return (per * mask).sum() / mask.sum().clamp(min=1.0)


# ---------------------------------------------------------------- param matching
def _count(kind, width, **kw):
    torch.manual_seed(0)
    return Forecaster(kind, width, **kw).n_params()


def build_matched_arms(ph_hidden=16, **kw):
    """Choose hidden widths of (a) and (b) so total parameter counts are within 5% of the pH model."""
    ph = Forecaster("ph", ph_hidden, **kw)
    target = ph.n_params()
    best_a = min(range(2, 96), key=lambda h: abs(_count("a", h, **kw) - target))
    best_b = min(range(2, 96), key=lambda h: abs(_count("b", (h, h), **kw) - target))
    arms = {"ph": ph, "a": Forecaster("a", best_a, **kw), "b": Forecaster("b", (best_b, best_b), **kw)}
    for k, v in arms.items():
        assert abs(v.n_params() - target) / target <= 0.05, (k, v.n_params(), target)
    return arms


# ------------------------------------------------------------------- baselines
def naive_forecast(last_value, h=12):
    return np.repeat(np.asarray(last_value)[:, None], h, axis=1)


def fit_ar(series_list, p=6):
    """Pooled AR(p) by least squares on country-demeaned series; returns coefficient vector (lag1..lagp)."""
    X, Y = [], []
    for s in series_list:
        s = np.asarray(s) - np.mean(s)
        for t in range(p, len(s)):
            X.append(s[t - p:t][::-1])
            Y.append(s[t])
    coef, *_ = np.linalg.lstsq(np.array(X), np.array(Y), rcond=None)
    return coef


def ar_forecast(hist, mean, coef, h=12):
    """hist: n x p most recent values (oldest first), mean: n country means. Recursive forecast."""
    p = len(coef)
    buf = (np.asarray(hist)[:, -p:] - np.asarray(mean)[:, None]).copy()
    out = np.zeros((buf.shape[0], h))
    for j in range(h):
        nxt = buf[:, ::-1] @ coef
        out[:, j] = nxt + mean
        buf = np.concatenate([buf[:, 1:], nxt[:, None]], 1)
    return out
