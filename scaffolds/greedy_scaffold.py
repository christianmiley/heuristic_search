"""
================================================================================
 greedy_scaffold.py  —  greedy.py with more of the structure filled in
================================================================================

 Stuck? This is greedy.py with the outline of the search written for you.
 Fill in the lines marked TODO.

 The tests only check greedy.py in the main folder, so either:
   - copy the parts you need into your own greedy.py, or
   - copy this whole file over greedy.py (save your version first if you
     want to keep it).

 The four rules the tests check are in the docstring in greedy.py.

 heapq refresher:
     heap = []
     heapq.heappush(heap, (5, 0, "A"))   # push (priority, counter, node)
     heapq.heappush(heap, (2, 1, "B"))
     heapq.heappop(heap)                 # -> (2, 1, "B"): smallest priority first

================================================================================
"""

import heapq


def greedy_best_first(graph, start, goal, heuristic):
    goal_pos = graph.get_position(goal)

    def guess(node):
        """The heuristic's guess of how far node is from the goal."""
        return heuristic(graph.get_position(node), goal_pos)

    # parent[node] = the node we discovered it from. It also tells you which
    # nodes have been discovered: a node is in parent once it has been pushed.
    parent = {start: None}
    counter = 0
    heap = [(guess(start), counter, start)]
    explored = []

    while heap:
        # Step 1: take off the node that LOOKS closest to the goal.
        _, _, node = heapq.heappop(heap)
        explored.append(node)

        # Step 2 (rule 3): check for the goal when you POP it.
        if node == goal:
            path = [goal]
            # TODO: while the last node in path has a parent, append that parent.
            #       (parent[start] is None, so you stop at start.)
            # TODO: path runs goal -> start right now. Reverse it.
            return path, explored

        # Step 3: discover the neighbors, in the order get_neighbors gives them.
        for neighbor, weight in graph.get_neighbors(node):
            # (Notice greedy never uses weight. It only cares how close things LOOK.)

            # TODO (rule 2): if neighbor was already discovered, skip it.
            #                Hint: continue jumps to the next neighbor.

            # TODO: record where neighbor was discovered from.

            # TODO (rule 1): add 1 to counter, then push
            #                (guess(neighbor), counter, neighbor)
            pass

    # The heap ran out and we never reached the goal.
    return None, explored


# ── Quick check ──────────────────────────────────────────────────────────────
# Same as in greedy.py. Run it after copying this file over greedy.py.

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
