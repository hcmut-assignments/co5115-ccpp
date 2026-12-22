"""Spanning Tree Coverage on a 2x2 coarse grid."""

from ccpp import grid


def spanning_tree(coarse, root):
    """Builds a spanning tree of the coarse free cells by depth first search.

    A cell is marked when it is popped, not when it is pushed, and keeps the
    parent that pushed it last. This gives the tree of the recursive depth first
    search that tries the neighbors in the order of grid.DIRECTIONS.

    Args:
      coarse: The coarse boolean grid.
      root: The coarse cell where the tree starts.

    Returns:
      A tuple (tree, cells): the set of directed edges (both directions of
      every tree edge) and the set of coarse cells reached.
    """
    tree = set()
    seen = set()
    stack = [(root, None)]
    while stack:
        current, parent = stack.pop()
        if current in seen:
            continue
        seen.add(current)
        if parent is not None:
            tree.add((parent, current))
            tree.add((current, parent))
        for neighbor in reversed(list(grid.neighbors(coarse, current))):
            if neighbor not in seen:
                stack.append((neighbor, current))
    return tree, seen


def subcell_links(tree, cells):
    """Links the four sub-cells of every coarse cell around the tree.

    Args:
      tree: The set of directed tree edges between coarse cells.
      cells: The coarse cells of the tree.

    Returns:
      A mapping from a sub-cell to the sub-cells it is linked to, so that
      following the links walks around the tree.
    """
    links = {}

    def add(first, second):
        links.setdefault(first, []).append(second)
        links.setdefault(second, []).append(first)

    for i, j in cells:
        up = ((i, j), (i - 1, j)) in tree
        down = ((i, j), (i + 1, j)) in tree
        left = ((i, j), (i, j - 1)) in tree
        right = ((i, j), (i, j + 1)) in tree
        row, col = 2 * i, 2 * j
        if not up:
            add((row, col), (row, col + 1))
        if not down:
            add((row + 1, col), (row + 1, col + 1))
        if not left:
            add((row, col), (row + 1, col))
        if not right:
            add((row, col + 1), (row + 1, col + 1))
        if down:
            add((row + 1, col), (row + 2, col))
            add((row + 1, col + 1), (row + 2, col + 1))
        if right:
            add((row, col + 1), (row, col + 2))
            add((row + 1, col + 1), (row + 1, col + 2))
    return links


def stc(free, start):
    """Plans a coverage path by walking around a spanning tree.

    Args:
      free: The boolean grid.
      start: The start cell, inside a fully free 2x2 block.

    Returns:
      The closed path of cells, from start back to start.
    """
    coarse = grid.coarse_free(free)
    root = (start[0] // 2, start[1] // 2)
    tree, cells = spanning_tree(coarse, root)
    links = subcell_links(tree, cells)
    path = [start]
    previous, current = None, start
    while True:
        candidates = [cell for cell in links[current] if cell != previous]
        following = candidates[0] if previous is not None else links[current][0]
        path.append(following)
        previous, current = current, following
        if current == start:
            return path
