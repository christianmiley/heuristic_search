"""
================================================================================
 greedy.py  —  Greedy Best-First Search
================================================================================

 Greedy best-first search always walks toward whichever corner LOOKS closest
 to the goal, according to a heuristic. It never looks back at how far it has
 already walked.

 Compare it with your heap Dijkstra from the last lab:
   - Dijkstra's heap is ordered by cost so far. This heap is ordered by the
     heuristic's guess of the distance still to go.
   - Dijkstra could find a cheaper route to a node later and update it.
     Greedy never does: the first route it finds to a node is the one it keeps.
   - Greedy stops as soon as it takes the goal off the heap.

================================================================================
 YOUR TASKS
================================================================================

   [ ] greedy_best_first(graph, start, goal, heuristic)

 Finish city_map.py first. The unit tests for this file use their own map,
 so they work even if your MapGraph doesn't yet.

 Need a refresher?
   heapq:  https://docs.python.org/3/library/heapq.html

================================================================================
 CHECKING YOUR WORK
================================================================================

   python greedy.py            quick check at the bottom of this file
   python run_all_tests.py     full guided tests

================================================================================
"""

import heapq


def greedy_best_first(graph, start, goal, heuristic):
    """
    Search from start to goal, always taking the node that looks closest to
    the goal next.

    Args:
        graph:      a MapGraph
        start:      the node to start from
        goal:       the node to reach
        heuristic:  a function like manhattan(a, b) that takes two POSITIONS.
                    A node's priority is
                        heuristic(graph.get_position(node), graph.get_position(goal))

    Returns (path, explored):
        path      list of nodes from start to goal, or None if goal can't be reached
        explored  list of every node taken off the heap, in the order taken
                  (including start, and goal if it was reached)

    Follow these rules exactly. The tests check the order you explore in:
      1. Push (priority, counter, node). counter goes up by 1 with every
         push, so when two priorities tie, whichever was pushed first comes
         off first. (It also stops heapq from ever comparing two nodes.)
      2. Push a node only the first time you discover it. Record its parent
         then, and never change it.
      3. Check whether you've reached the goal when you POP a node, not when
         you push it.
      4. Look at neighbors in the order graph.get_neighbors() gives them.
    """
    pass


# ── Quick check ──────────────────────────────────────────────────────────────
# Needs city_map.py working. Expected output is in the comments.

if __name__ == "__main__":
    from city_map import build_grid_graph, manhattan

    # The goal is in a courtyard whose only gate is on the far (west) side.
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
    result = greedy_best_first(graph, start, goal, manhattan)
    if result is None:
        raise SystemExit("greedy_best_first returned None. Write it first (see its docstring).")
    path, explored = result
    if path is None:
        raise SystemExit(f"No route found after exploring {len(explored)} intersections, "
                         "but this map has one. Check your search.")
    print("blocks walked:", len(path) - 1)           # blocks walked: 17
    print("intersections explored:", len(explored))  # intersections explored: 18
    print("first steps:", path[:4])
    #             first steps: [(6, 1), (6, 2), (6, 3), (6, 4)]   <- north, toward G
    # The shortest route is only 13 blocks. Why did greedy go north?
