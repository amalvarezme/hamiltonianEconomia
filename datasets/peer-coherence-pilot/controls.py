"""Statistical unemployment forecast references for the peer-country pilot."""

import numpy as np


_PERIOD = 4
_AR_GRID = np.linspace(-0.9, 0.9, 9)
_AR_SHORT, _AR_SEASONAL = (axis.ravel() for axis in np.meshgrid(_AR_GRID, _AR_GRID))
_INNOVATION_WEIGHTS = np.column_stack(
    (np.ones_like(_AR_SHORT), -_AR_SHORT, -_AR_SEASONAL, _AR_SHORT * _AR_SEASONAL)
)


def _regression_forecast(history, h):
    """Lag-four P/E regression with SARIMA(1,0,0)x(1,0,0)[4] errors."""
    samples = [segment for segment in history if len(segment) > _PERIOD]
    features = np.concatenate([segment[:-_PERIOD, :2] for segment in samples])
    targets = np.concatenate([segment[_PERIOD:, 2] for segment in samples])
    center = features.mean(axis=0)
    scale = np.maximum(features.std(axis=0), 0.5)
    level = targets.mean()
    design = np.column_stack((np.ones(len(targets)), (features - center) / scale))
    observations = np.column_stack((targets - level, design))

    # Conditional residuals preceding the first modeled row of each segment
    # are zero, including the P/E burn-in. No lag can span a break.
    lagged = [observations]
    lengths = [len(segment) - _PERIOD for segment in samples]
    for lag in (1, _PERIOD, _PERIOD + 1):
        shifted = np.zeros_like(observations)
        offset = 0
        for length in lengths:
            end = offset + length
            if length > lag:
                shifted[offset + lag : end] = observations[offset : end - lag]
            offset = end
        lagged.append(shifted)

    # Profile the conditional least squares objective over stationary poles.
    filtered = (_INNOVATION_WEIGHTS @ np.stack(lagged).reshape(len(lagged), -1)).reshape(
        len(_AR_SHORT), len(targets), observations.shape[1]
    )
    y, x = filtered[:, :, :1], filtered[:, :, 1:]
    xt = x.swapaxes(1, 2)
    ridge = np.diag([0.0, 0.1, 0.1])
    beta = np.linalg.solve(xt @ x + ridge, xt @ y)
    score = ((y - x @ beta) ** 2).sum(axis=(1, 2)) + 0.1 * (beta[:, 1:, 0] ** 2).sum(axis=1)
    score += 0.25 * max(float(targets.var()), 1.0) * (_AR_SHORT**2 + _AR_SEASONAL**2)
    best = int(score.argmin())
    fitted = beta[best, :, 0]
    phi, seasonal = _AR_SHORT[best], _AR_SEASONAL[best]

    last_length = lengths[-1]
    residuals = [0.0, *(targets[-last_length:] - level - design[-last_length:] @ fitted)]
    for _ in range(h):
        residuals.append(phi * residuals[-1] + seasonal * residuals[-4] - phi * seasonal * residuals[-5])
    forecast_features = (history[-1][h - _PERIOD - 1, :2] - center) / scale
    return level + fitted[0] + forecast_features @ fitted[1:] + residuals[-1]


def _seasonal_change(history, h, starts):
    phase = (starts[-1] + len(history[-1]) - 1) % _PERIOD
    differences = []
    for segment, start in zip(history, starts, strict=True):
        u = segment[:, 2]
        first = (phase - start) % _PERIOD
        if first + h < len(u):
            differences.extend(u[first + h :: _PERIOD] - u[first : len(u) - h : _PERIOD])
    return history[-1][-1, 2] + 0.5 * float(np.mean(differences))


def _markov_forecast(history, h):
    """Fit a stochastic E/U/I matrix to minimum-turnover proxy flows."""
    # A small retention prior keeps a positive labor force at finite horizons,
    # and gives unobserved origin states an identity row.
    flows = 0.01 * np.eye(3)
    for segment in history:
        p, _, u = segment.T / 100
        stocks = np.column_stack((p * (1 - u), p * u, 1 - p))
        old, new = stocks[:-1], stocks[1:]
        stay = np.minimum(old, new)
        outflow, inflow = old - stay, new - stay
        total = inflow.sum(axis=1, keepdims=True)
        destinations = np.divide(inflow, total, out=np.zeros_like(inflow), where=total > 0)
        flows += np.diag(stay.sum(axis=0)) + outflow.T @ destinations

    transition = flows / flows.sum(axis=1, keepdims=True)
    forecast = stocks[-1] @ np.linalg.matrix_power(transition, h)
    return 100 * forecast[1] / (forecast[0] + forecast[1])


def predict(history, h, *, starts):
    """Return B0–B4 unemployment rates (percent) for a single country and origin.

    Provide chronological, contiguous ndarray segments of [P, E, U] percentage
    rates ending at the origin, and their start quarters as 4*year + quarter - 1.
    Pass known breaks as separate segments, including adjacent quarters.
    """
    if h not in (1, 4):
        raise ValueError("Forecast horizon must be 1 or 4 quarters.")
    if not history or len(history) != len(starts) or len(history[-1]) < 8:
        raise ValueError("Match segment start quarters and provide at least eight quarters in the final segment.")
    for i, segment in enumerate(history):
        if segment.ndim != 2 or segment.shape[1] != 3 or not len(segment):
            raise ValueError("Each history segment must have nonempty [P, E, U] rows.")
        if (
            not np.isfinite(segment).all()
            or (segment < 0).any()
            or (segment > 100).any()
            or (segment[:, 0] == 0).any()
        ):
            raise ValueError("Rates must be finite in [0, 100], with positive participation.")
        if i and starts[i] < starts[i - 1] + len(history[i - 1]):
            raise ValueError("History segments must be chronological and nonoverlapping.")

    last_u = history[-1][:, 2]
    return {
        "B0": float(last_u[-1]),
        "B1": float(last_u[h - _PERIOD - 1]),
        "B2": float(np.clip(_regression_forecast(history, h), 0, 100)),
        "B3": float(np.clip(_seasonal_change(history, h, starts), 0, 100)),
        "B4": float(_markov_forecast(history, h)),
    }
