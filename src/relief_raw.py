"""How well the raw answer of a depth network follows the signs of a scan, without our recipe. For tests after S6.

S6 used `fit` of relief.py. It stretches the answer to fit the scan and sets a negative scale to zero, so the surface becomes flat and the agreement 0, although
the fine relief may be right: that happened on HS 1084 to four of five networks. The number needs no stretching at all, because a correlation does not depend
on the scale. A relief that is truly turned inside out gets a negative number here, not 0. relief.py stays as it was when S6 was counted."""

import numpy as np

from relief import fine


def pattern(o, T, m):
    """Correlation of the fine relief of the answer `o` (higher = closer) with the scan `T` inside the mask `m`; None if the answer is flat."""
    a, b = fine(T, m), fine(o, m)
    return float(np.corrcoef(a, b)[0, 1]) if b.std() > 1e-9 * max(1, np.abs(o[m]).max()) else None
