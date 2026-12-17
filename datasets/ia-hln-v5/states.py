"""IA-HLN v5: geometry first. No targets or model parameters in state assignment."""
from dataclasses import dataclass

import numpy as np

from Unemployment_Forecast import bottleneck, joint

TOL = joint.TOL


@dataclass(frozen=True)
class Certificate:
    lo: np.ndarray
    hi: np.ndarray
    valid: np.ndarray

    @property
    def label(self):
        return classify(self.lo, self.hi, self.valid)


def classify(lo, hi, valid):
    """Three scientific states, with polarity retained and infeasibility separate."""
    if np.any(valid & (~np.isfinite(lo) | ~np.isfinite(hi) | (lo > hi + TOL))):
        raise ValueError("Invalid feasible endpoints")
    return np.select([~valid, lo > TOL, hi < -TOL, (lo == 0) & (hi == 0)],
                     ['invalid', '+', '-', 'zero'], default='?')


def bounds(shown, box):
    """Retain the original box even at full disclosure, detecting contradictions."""
    lo, hi, valid = bottleneck.interval(shown, *box)
    return Certificate(np.minimum(lo, hi), hi, valid)


def truth_labels(k):
    """Unknown ground truth is not zero. Near-zero observations remain unresolved."""
    known = np.isfinite(k)
    return np.where(known, classify(k, k, known), 'unknown')


def signed(labels):
    return (labels == '+') | (labels == '-')


def decided(labels):
    return signed(labels) | (labels == 'zero')
