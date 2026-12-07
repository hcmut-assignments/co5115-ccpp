"""Ablation of the BA* backtracking point selection (Eq. 9 of the paper).

Compares variants on turns and length with a paired Wilcoxon test against the
first variant.

Typical usage example:

  uv run python scripts/ablation_bastar.py > results/ablation_bastar.txt
"""

import functools

import ablation_common
from ccpp import bastar


def main() -> None:
    """Prints the BA* ablation."""
    print('BA*: choice of the backtracking point')
    ablation_common.run(
        {
            'euclidean (paper)': functools.partial(
                bastar.bastar, backtrack='euclidean'
            ),
            'manhattan': functools.partial(
                bastar.bastar, backtrack='manhattan'
            ),
            'path (shortest over covered)': functools.partial(
                bastar.bastar, backtrack='path'
            ),
            'random': functools.partial(bastar.bastar, backtrack='random'),
        }
    )


if __name__ == '__main__':
    main()
