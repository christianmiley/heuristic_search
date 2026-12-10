"""
================================================================================
 a_star.py  —  A* Search
================================================================================

 Greedy search only asked "how far does the goal look from here?"
 Dijkstra only asked "how far have I come?"
 A* asks both, and adds them together:

     priority  =  cost so far  +  heuristic's guess of the cost still to go

 Most of this is your heap Dijkstra from the last lab. Look back at your
 greedy.py too: what does A* keep from each one?

================================================================================
 YOUR TASKS
================================================================================

   [ ] a_star(graph, start, goal, heuristic)

 The unit tests for this file use their own map, so they work even if your
 MapGraph doesn't yet.

 Need a refresher?
   heapq:  https://docs.python.org/3/library/heapq.html

================================================================================
 CHECKING YOUR WORK
================================================================================

   python a_star.py            quick check at the bottom of this file
   python run_all_tests.py     full tests: type astar at the first prompt

================================================================================
"""

import heapq
import math


def a_star(graph, start, goal, heuristic):
    """
    Search from start to goal by cost so far plus the heuristic's guess.

    Args and return value are the same as greedy_best_first:
        returns (path, explored)
        path      list of nodes from start to goal, or None if goal can't be reached
        explored  list of every node you FINISH, in order (see rule 3)

    Follow these rules exactly. The tests check the order you explore in:
      1. Keep the best known cost from start to each node, like Dijkstra's
         dist. A node you haven't reached yet counts as math.inf.
      2. Push (cost so far + heuristic, counter, node), with the same counter
         rule as greedy.
      3. When you pop a node you've already finished, skip it. Otherwise
         finish it now: add it to explored.
      4. Check whether you've reached the goal when you finish a node.
      5. For each neighbor (in get_neighbors order): if going through this
         node is cheaper than the neighbor's best known cost, update its cost
         and parent, and push it.
    """
    pass


# ── Quick check ──────────────────────────────────────────────────────────────
# Needs city_map.py working. Expected output is in the comments.

if __name__ == "__main__":
    from city_map import build_grid_graph, manhattan

    # The same courtyard map as greedy.py's quick check.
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
