"""
================================================================================
 city_map.py  —  The map your searches will explore
================================================================================

 Dijkstra only needed to know which corners connect and how far apart they
 are. A heuristic also needs to know WHERE each corner is, so it can guess
 how far the goal is. This file builds that kind of map.

================================================================================
 YOUR TASKS  (recommended order; each has its own test group)
================================================================================

   [ ] MapGraph            a weighted graph where every node has an (x, y) position
   [ ] build_grid_graph    turn a text map (see README) into a MapGraph
   [ ] manhattan           the New Yorker's guess: blocks east/west + blocks north/south
   [ ] euclidean           the pigeon's guess: straight-line distance
   [ ] zero                the subway rider's guess: always 0

 The unit tests check each task on its own, so you can test the heuristics
 before MapGraph works.

 Need a refresher?
   Dictionaries:  https://www.w3schools.com/python/python_dictionaries.asp
   Tuples:        https://www.w3schools.com/python/python_tuples.asp
   raise:         https://www.w3schools.com/python/gloss_python_raise.asp

================================================================================
 CHECKING YOUR WORK
================================================================================

   python city_map.py          quick check at the bottom of this file
   python run_all_tests.py     full guided tests

================================================================================
"""

import math


class MapGraph:
    """
    A weighted graph where every node has a position on the map.

    Two dictionaries hold everything:
        self._adj   node -> {neighbor: weight, ...}   (same as the Dijkstra lab)
        self._pos   node -> (x, y)                    (new: where the node is)

    Example:
        g = MapGraph()
        g.add_node("Union Sq", (4, 2))
        g.add_node("Herald Sq", (3, 6))
        g.add_edge("Union Sq", "Herald Sq", 5)
        g.get_neighbors("Union Sq")    # -> [("Herald Sq", 5)]
        g.get_position("Herald Sq")    # -> (3, 6)
    """

    def __init__(self):
        self._adj = {}
        self._pos = {}

    def add_node(self, node, position):
        """
        Put a node on the map at position (x, y).

        If the node is already on the map, keep its edges and update its
        position.
        """
        pass

    def add_edge(self, u, v, weight, directed=False):
        """
        Connect u to v with the given weight (the cost to travel it).

        Both nodes must already be on the map: a new node needs a position,
        and add_edge doesn't have one to give it. If u or v is missing,
        raise a KeyError.

        If directed is False (the default), also connect v back to u.
        """
        pass

    def get_neighbors(self, node):
        """
        Return a list of (neighbor, weight) tuples for every edge leaving node.
        Return [] if the node has no edges or isn't on the map.
        """
        pass

    def get_nodes(self):
        """Return a list of every node on the map."""
        pass

    def get_position(self, node):
        """Return the (x, y) position of node."""
        pass


def build_grid_graph(rows):
    """
    Turn a text map into a MapGraph. Returns (graph, start, goal).

    rows is a list of strings, one per line of the map, with a space between
    symbols:
        rows = [
            ". . G",
            ". # .",
            "S . .",
        ]

    Rules:
      - Every symbol except "#" is an intersection. Add each one as a node.
        Name each node by its position, so the node IS its (x, y) tuple.
      - x is the column, counting from 0 on the left.
      - y counts from 0 on the BOTTOM line, so the top line has the largest y.
        (The text above has 3 lines: its top line is y = 2, its bottom is y = 0.)
      - Connect each intersection to the intersection directly east of it and
        directly north of it (if those are intersections too), weight 1,
        undirected. Since add_edge connects both ways, that covers every
        block of street exactly once.
      - start is the position of "S"; goal is the position of "G".
        Every map has exactly one of each.

    For the map above:  start = (0, 0),  goal = (2, 2)

    Hint: row.split() turns ". # ." into [".", "#", "."].
      https://www.w3schools.com/python/ref_string_split.asp
    """
    pass


# ── Heuristics ───────────────────────────────────────────────────────────────
# Each heuristic takes two POSITIONS, a and b, as (x, y) tuples, and returns a
# number: a guess at the distance between them. They never see the graph.


def manhattan(a, b):
    """
    The New Yorker's guess: blocks east/west plus blocks north/south.

        manhattan((1, 2), (4, 6))  ->  3 + 4  =  7

    Hint: abs() turns a negative difference positive.
      https://www.w3schools.com/python/ref_func_abs.asp
    """
    pass


def euclidean(a, b):
    """
    The pigeon's guess: the straight-line distance.

        euclidean((1, 2), (4, 6))  ->  5.0      (a 3-4-5 triangle)

    Hint: math.sqrt or math.hypot.
      https://docs.python.org/3/library/math.html#math.hypot
    """
    pass


def zero(a, b):
    """The subway rider's guess: no idea, so always 0."""
    pass


# ── Quick check ──────────────────────────────────────────────────────────────
# Run this file to see your work on a small map. Expected output is in the
# comments. For the full tests, run run_all_tests.py.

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
