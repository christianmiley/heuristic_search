"""
================================================================================
 trap_the_tourist.py  —  Challenge: design a neighborhood that fools greedy
================================================================================

 The tourist walks toward the pin on their phone: greedy search using the
 pigeon's straight-line guess (euclidean). Draw a neighborhood where the
 tourist's route is at least 1.5 times as long as the shortest route.

 Rules:
   - Use the same symbols as the README:  .  #  S  G
   - Exactly one S and one G, and a route between them must exist.
   - At most 12 lines, each with at most 12 symbols, all the same length.

 Bonus: can your map ALSO trap the New Yorker (greedy with manhattan)?

 Check your map from run_all_tests.py after greedy passes its tests.
 Hint: look at the race. Which neighborhood fooled greedy, and why?
================================================================================
"""

MY_MAP = [
    ". . . . . .",
    ". S . . . .",
    ". . . # . .",
    ". . . # G .",
    ". . . . . .",
]
