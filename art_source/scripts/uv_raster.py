"""Shared triangle sampling for the normal bake and painted surfaces."""

import numpy as np


def raster(uv):
    # Vectorize batches of pixel centers inside the triangle bounding boxes.
    lo = np.ceil(uv.min(1) - 0.5).astype(int)
    dim = np.maximum(np.floor(uv.max(1) - 0.5).astype(int) - lo + 1, 0)
    counts = dim.prod(axis=1)
    ends = counts.cumsum()
    for begin in range(0, ends[-1], 200000):
        idx = np.arange(begin, min(begin + 200000, ends[-1]))
        t = np.searchsorted(ends, idx, side="right")
        y, x = np.divmod(idx - ends[t] + counts[t], dim[t, 0])
        x += lo[t, 0]
        y += lo[t, 1]
        a, b, c = uv[t].transpose(1, 0, 2)

        def cross(u, v):
            return u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0]

        ab, ac, ap = b - a, c - a, np.column_stack((x, y)) + 0.5 - a
        det = cross(ab, ac)
        u = cross(ap, ac) / det
        v = cross(ab, ap) / det
        keep = (u >= 0) & (v >= 0) & (u + v <= 1)
        if keep.any():
            yield x[keep], y[keep], t[keep], np.column_stack((1 - u - v, u, v))[
                keep
            ].astype(np.float32)


def interp(values, weights):
    return (values * weights[:, :, None]).sum(axis=1)
