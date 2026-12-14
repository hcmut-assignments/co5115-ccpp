"""Wavefront coverage: follow the distance transform away from the start."""

import collections

from ccpp import grid


def distance_transform(free, goal):
    """Returns the BFS distance from goal to every reachable free cell."""
    distance = {goal: 0}
    queue = collections.deque([goal])
    while queue:
        current = queue.popleft()
        for neighbor in grid.neighbors(free, current):
            if neighbor not in distance:
                distance[neighbor] = distance[current] + 1
                queue.append(neighbor)
    return distance


def path_to_nearest_unvisited(free, current, visited):
    """Returns the shortest path (without current) to an unvisited cell."""
    previous = {current: None}
    queue = collections.deque([current])
    while queue:
        node = queue.popleft()
        if node not in visited:
            steps = []
            while node != current:
                steps.append(node)
                node = previous[node]
            return steps[::-1]
        for neighbor in grid.neighbors(free, node):
            if neighbor not in previous:
                previous[neighbor] = node
                queue.append(neighbor)
    return []


def wavefront(free, start, straight_pref=True):
    """Plans a coverage path with the wavefront method.

    Moves to the unvisited neighbor farthest from the start, keeping the
    heading on ties when straight_pref is set. With no unvisited neighbor,
    walks the shortest path to the nearest unvisited cell.

    Args:
      free: The boolean grid.
      start: The start cell.
      straight_pref: Whether to keep going straight among equal candidates.

    Returns:
      The path of cells, starting at start, that visits every reachable cell.
    """
    distance = distance_transform(free, start)
    remaining = len(distance) - 1
    visited = {start}
    path = [start]
    heading = (0, 0)
    while remaining > 0:
        candidates = [
            neighbor
            for neighbor in grid.neighbors(free, path[-1])
            if neighbor not in visited
        ]
        if candidates:
            farthest = max(distance[neighbor] for neighbor in candidates)
            top = [
                neighbor
                for neighbor in candidates
                if distance[neighbor] == farthest
            ]
            current = path[-1]
            straight = None
            if straight_pref:
                straight = (current[0] + heading[0], current[1] + heading[1])
            following = straight if straight in top else top[0]
            steps = [following]
        else:
            steps = path_to_nearest_unvisited(free, path[-1], visited)
        for step in steps:
            heading = (step[0] - path[-1][0], step[1] - path[-1][1])
            path.append(step)
            if step not in visited:
                visited.add(step)
                remaining -= 1
    return path
