"""
================================================================================
 a_star_scaffold.py  —  a_star.py with more of the structure filled in
================================================================================

 Stuck? This is a_star.py with the outline of the search written for you.
 Fill in the lines marked TODO.

 The tests only check a_star.py in the main folder, so either:
   - copy the parts you need into your own a_star.py, or
   - copy this whole file over a_star.py (save your version first if you
     want to keep it).

 The five rules the tests check are in the docstring in a_star.py.

 It's your greedy search with two changes from Dijkstra:
   - A node CAN be pushed again, when a cheaper route to it turns up.
     So the heap may hold old, outdated entries: skip them when they come off.
   - The priority adds the cost so far to the heuristic's guess.

================================================================================
"""

import heapq
import math


def a_star(graph, start, goal, heuristic):
    goal_pos = graph.get_position(goal)

    def guess(node):
        """The heuristic's guess of the cost still to go from node."""
        return heuristic(graph.get_position(node), goal_pos)

    best = {start: 0}       # rule 1: cheapest known cost from start to each node
    parent = {start: None}  # where that cheapest route came from
    finished = set()
    counter = 0
    heap = [(0 + guess(start), counter, start)]
    explored = []

    while heap:
        _, _, node = heapq.heappop(heap)

        # Step 1 (rule 3): an outdated entry for a node you already finished?
        # TODO: if node is finished, skip it. Hint: continue
        # TODO: otherwise finish it now: add it to finished AND to explored.

        # Step 2 (rule 4): check for the goal when you finish it.
        if node == goal:
            path = [goal]
            # TODO: follow the parents back to start, then reverse.
            #       (The same as in your greedy.py.)
            return path, explored

        # Step 3 (rule 5): is going through node a cheaper way to each neighbor?
        for neighbor, weight in graph.get_neighbors(node):
            new_cost = best[node] + weight
            # TODO: if new_cost is less than the neighbor's best known cost
            #       (math.inf if it has none yet: best.get(neighbor, math.inf)),
            #         - record new_cost as the neighbor's best cost
            #         - record node as the neighbor's parent
            #         - add 1 to counter, then push
            #               (new_cost + guess(neighbor), counter, neighbor)
            pass

    # The heap ran out and we never reached the goal.
    return None, explored


# ── Quick check ──────────────────────────────────────────────────────────────
# Same as in a_star.py. Run it after copying this file over a_star.py.

if __name__ == "__main__":
    from city_map import build_grid_graph, manhattan

    rows = [
        ". . . . . . .",
        ". # # # # # .",
        ". # . G . # .",
        ". . . . . # .",
        ". # # # # # S",
        ". . . . . . .",
    ]
    built = build_grid_graph(rows)
    if built is None:
        raise SystemExit("This quick check needs build_grid_graph from city_map.py first.")
    graph, start, goal = built
    result = a_star(graph, start, goal, manhattan)
    if result is None:
        raise SystemExit("a_star returned None. Write it first (see its docstring).")
    path, explored = result
    if path is None:
        raise SystemExit(f"No route found after exploring {len(explored)} intersections, "
                         "but this map has one. Check your search.")
    print("blocks walked:", len(path) - 1)           # blocks walked: 13
    print("intersections explored:", len(explored))  # intersections explored: 25
    print("first steps:", path[:4])
    #             first steps: [(6, 1), (6, 0), (5, 0), (4, 0)]   <- south, then west
    # Greedy walked 17 blocks but explored only 18 intersections. Worth it?
