"""
================================================================================
 city_map_scaffold.py  —  city_map.py with more of the structure filled in
================================================================================

 Stuck? This is city_map.py with the outline of each task written for you.
 Fill in the lines marked TODO.

 The tests only check city_map.py in the main folder, so either:
   - copy the parts you need into your own city_map.py, or
   - copy this whole file over city_map.py (save your version first if you
     want to keep it).

 The full rules for each function are in the docstrings in city_map.py.

================================================================================
"""

import math


class MapGraph:
    """
    A weighted graph where every node has a position on the map.

        self._adj   node -> {neighbor: weight, ...}
        self._pos   node -> (x, y)
    """

    def __init__(self):
        self._adj = {}
        self._pos = {}

    def add_node(self, node, position):
        # Step 1: store the node's position (or replace the old one).
        # TODO: self._pos[node] = ...

        # Step 2: give the node an empty edge dictionary, but ONLY if it's new.
        #         If it's already on the map, its edges must survive.
        if node not in self._adj:
            # TODO
            pass

    def add_edge(self, u, v, weight, directed=False):
        # Step 1: both ends must already be on the map (they need positions).
        if u not in self._pos:
            raise KeyError(f"{u!r} is not on the map. Add it with add_node first.")
        # TODO: the same check for v

        # Step 2: store the edge u -> v. self._adj[u] is a dict {neighbor: weight}.
        # TODO

        # Step 3: unless the edge is directed, also store v -> u.
        if not directed:
            # TODO
            pass

    def get_neighbors(self, node):
        # .get(node, {}) gives an empty dict when node isn't on the map.
        edges = self._adj.get(node, {})
        # TODO: return a LIST of (neighbor, weight) tuples.
        #       Hint: edges.items() gives (key, value) pairs.

    def get_nodes(self):
        # TODO: return a list of every node. Every node has a position, so
        #       the keys of self._pos are exactly the nodes.
        pass

    def get_position(self, node):
        # TODO: look up node's (x, y)
        pass


def build_grid_graph(rows):
    graph = MapGraph()
    start = None
    goal = None
    height = len(rows)  # how many lines the map has

    # ── Pass 1: add every intersection as a node ─────────────────────────────
    for row_num, row in enumerate(rows):  # row_num 0 is the TOP line of text
        symbols = row.split()             # ". # S" -> [".", "#", "S"]
        for col, symbol in enumerate(symbols):
            if symbol == "#":
                continue                  # buildings aren't intersections

            x = col
            y = None  # TODO: row_num counts DOWN from the top line, but y counts
            #                 UP from the bottom line. Top line -> y = height - 1.
            #                 Bottom line -> y = 0. Check your formula on both.
            pos = (x, y)

            # TODO: add pos to the graph as a node, at position pos
            # TODO: if symbol is "S", remember pos as start. If "G", as goal.

    # ── Pass 2: connect each intersection to its east and north neighbors ────
    # Why a second pass? add_edge needs BOTH ends to be on the map already.
    for (x, y) in list(graph._pos):  # every intersection added in pass 1
        east = (x + 1, y)
        north = (x, y + 1)
        # TODO: if east is an intersection, connect (x, y) to it with weight 1.
        #       "Is it an intersection?" means "is it a node on the map?"
        #       Hint: east in graph._pos
        # TODO: the same for north

    return graph, start, goal


# ── Heuristics ───────────────────────────────────────────────────────────────
# Each takes two POSITIONS, a and b, as (x, y) tuples.


def manhattan(a, b):
    dx = a[0] - b[0]  # blocks east/west (can be negative!)
    dy = a[1] - b[1]  # blocks north/south (can be negative!)
    # TODO: return the total number of blocks. A distance is never negative.


def euclidean(a, b):
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    # TODO: Pythagoras: the straight line is the square root of dx² + dy².


def zero(a, b):
    # TODO: the subway rider has no idea, so their guess is always 0.
    pass


# ── Quick check ──────────────────────────────────────────────────────────────
# Same as in city_map.py. Run it after copying this file over city_map.py.

if __name__ == "__main__":
    rows = [
        ". . . . . . .",
        ". # # # # # .",
        ". # . G . # .",
        ". . . . . # .",
        ". # # # # # S",
        ". . . . . . .",
    ]
    result = build_grid_graph(rows)
    if result is None:
        raise SystemExit("build_grid_graph returned None. Write it first (see its docstring).")
    graph, start, goal = result
    print("start:", start)                        # start: (6, 1)
    print("goal:", goal)                          # goal: (3, 3)
    print("intersections:", len(graph.get_nodes()))  # intersections: 29
    print("next to start:", sorted(graph.get_neighbors(start)))
    #                                 next to start: [((6, 0), 1), ((6, 2), 1)]
    print("New Yorker's guess:", manhattan(start, goal))        # 5
    print("pigeon's guess:", round(euclidean(start, goal), 3))  # 3.606
    print("subway rider's guess:", zero(start, goal))           # 0
