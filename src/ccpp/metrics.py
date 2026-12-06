"""Metrics of a coverage path."""


def evaluate(
    path: list[tuple[int, int]], target: set[tuple[int, int]]
) -> dict[str, float]:
    """Computes coverage, length, turns and overlap of a path.

    Args:
      path: The visited cells in order. Consecutive cells must be 4-adjacent.
      target: The cells that must be covered.

    Returns:
      A dict with 'coverage' (percent of target visited), 'length' (number of
      steps), 'turns' (number of heading changes) and 'overlap' (percent of
      cells visited more than once, relative to distinct cells).
    """
    steps = list(zip(path, path[1:]))
    for first, second in steps:
        assert abs(first[0] - second[0]) + abs(first[1] - second[1]) == 1
    visited = set(path) & target
    headings = [
        (second[0] - first[0], second[1] - first[1]) for first, second in steps
    ]
    turns = sum(1 for head, nxt in zip(headings, headings[1:]) if head != nxt)
    return {
        'coverage': 100.0 * len(visited) / len(target),
        'length': len(steps),
        'turns': turns,
        'overlap': 100.0 * (len(path) - len(set(path))) / len(set(path)),
    }
