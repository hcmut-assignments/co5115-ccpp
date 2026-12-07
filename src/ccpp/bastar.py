"""BA*: boustrophedon motions and A* backtracking.

Follows Viet et al., "BA*: an online complete coverage algorithm for cleaning
robots", Applied Intelligence 39:217-235 (2013). Section and equation numbers
in the comments refer to that paper.
"""

import collections
import heapq
import math
import random

from ccpp import grid

NORTH, SOUTH, EAST, WEST = (-1, 0), (1, 0), (0, 1), (0, -1)
# Algorithm 3, Step 1: the first available direction in the priority of
# north-south-east-west.
PRIORITY = (NORTH, SOUTH, EAST, WEST)


def add(cell, direction):
    """Returns the cell one step from cell in a direction."""
    return (cell[0] + direction[0], cell[1] + direction[1])


def covered_neighbors(visited, cell):
    """Yields the 4-neighbors of cell that are covered tiles."""
    for direction in grid.DIRECTIONS:
        neighbor = add(cell, direction)
        if neighbor in visited:
            yield neighbor


def astar(visited, source, destination):
    """A* search on tiling: returns the path (without source) or [].

    The search only uses tiles the robot has already covered (Sect. 3.3.2).
    The cost of a step is 1 and h(s) is the straight-line distance to the
    destination, which is admissible.

    Args:
      visited: The set of covered tiles.
      source: The first tile of the path.
      destination: The last tile of the path.

    Returns:
      The tiles after source up to and including destination.
    """

    def heuristic(cell):
        return math.hypot(cell[0] - destination[0], cell[1] - destination[1])

    frontier = [(heuristic(source), 0, source)]
    best_cost = {source: 0}
    previous = {source: None}
    while frontier:
        _, cost, current = heapq.heappop(frontier)
        if current == destination:
            steps = []
            while current != source:
                steps.append(current)
                current = previous[current]
            return steps[::-1]
        if cost > best_cost[current]:
            continue
        for neighbor in covered_neighbors(visited, current):
            if cost + 1 < best_cost.get(neighbor, 1 << 30):
                best_cost[neighbor] = cost + 1
                previous[neighbor] = current
                heapq.heappush(
                    frontier,
                    (cost + 1 + heuristic(neighbor), cost + 1, neighbor),
                )
    return []


def nearest_by_path(visited, current, targets):
    """Returns the target closest to current by path over covered tiles."""
    seen = {current}
    queue = collections.deque([current])
    while queue:
        node = queue.popleft()
        if node in targets:
            return node
        for neighbor in covered_neighbors(visited, node):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(neighbor)
    return None


def bastar(free, start, backtrack='euclidean', seed=0):
    """Plans a coverage path with BA* (Algorithm 5).

    Performs boustrophedon motions until a critical point (all four
    neighbors blocked), then follows an A* path over covered tiles to the
    best backtracking point and starts a new motion there. Stops when no
    backtracking point is left. Like the paper, it can leave uncovered the
    cells that no backtracking point reaches.

    Args:
      free: The boolean grid.
      start: The start cell.
      backtrack: How to choose the best backtracking point, the argmin of a
        distance cost to the critical point (Eq. 9): 'euclidean' (the paper's
        simulations), 'manhattan', 'path' (shortest path over covered tiles)
        or anything else for a random one.
      seed: The seed of the random choice.

    Returns:
      The path of cells, starting at start.
    """
    rng = random.Random(seed)
    visited = set()
    path = []
    backtracking_list = set()

    def uncovered(cell):
        """A free position not yet covered by the robot."""
        row, col = cell
        return (
            0 <= row < free.shape[0]
            and 0 <= col < free.shape[1]
            and free[row, col]
            and cell not in visited
        )

    def blocked(cell):
        """An obstacle or a covered tile (Sect. 3.2)."""
        return not uncovered(cell)

    def mu(cell):
        """The sum function of Eq. (7), over the cases of Fig. 4."""
        east, west, south = add(cell, EAST), add(cell, WEST), add(cell, SOUTH)
        north_east = add(east, NORTH)
        north_west = add(west, NORTH)
        south_east = add(east, SOUTH)
        south_west = add(west, SOUTH)
        total = 0
        # b(s_i, s_j) = 1 if s_i is free and s_j is blocked (Eq. 6).
        for free_cell, blocked_cell in (
            (east, south_east),
            (east, north_east),
            (west, south_west),
            (west, north_west),
            (south, south_west),
            (south, south_east),
        ):
            if uncovered(free_cell) and blocked(blocked_cell):
                total += 1
        return total

    def refresh(cell):
        """Keeps the list of Eq. (8) up to date for a covered tile."""
        if cell in visited and mu(cell) >= 1:
            backtracking_list.add(cell)
        else:
            backtracking_list.discard(cell)

    def visit(cell):
        path.append(cell)
        if cell in visited:
            return
        visited.add(cell)
        # mu depends only on the eight neighbors, so refreshing them keeps
        # the list identical to the one the paper builds at a critical point.
        for d_row in (-1, 0, 1):
            for d_col in (-1, 0, 1):
                refresh((cell[0] + d_row, cell[1] + d_col))

    visit(start)
    while True:
        current = path[-1]
        following = next(
            (
                add(current, direction)
                for direction in PRIORITY
                if uncovered(add(current, direction))
            ),
            None,
        )
        if following is not None:
            visit(following)
            continue
        # Critical point reached.
        if not backtracking_list:
            return path
        if backtrack == 'euclidean':
            goal = min(
                (math.hypot(cell[0] - current[0], cell[1] - current[1]), cell)
                for cell in backtracking_list
            )[1]
        elif backtrack == 'manhattan':
            goal = min(
                (abs(cell[0] - current[0]) + abs(cell[1] - current[1]), cell)
                for cell in backtracking_list
            )[1]
        elif backtrack == 'path':
            goal = nearest_by_path(visited, current, backtracking_list)
        else:
            goal = rng.choice(sorted(backtracking_list))
        for step in astar(visited, current, goal):
            visit(step)
