"""Text maps of a few stylized Manhattan neighborhoods, used by the investigations.

Same symbols as the README:  .  intersection   #  building or park   S start   G goal
"""

NEIGHBORHOODS = {
    "Midtown": [
        ". . . . . . . . . .",
        ". . . . . . . . G .",
        ". . . . . . . . . .",
        ". . . . . . . . . .",
        ". . . . . . . . . .",
        ". . . . . . . . . .",
        ". S . . . . . . . .",
        ". . . . . . . . . .",
    ],
    # Transverse roads cut across the park, like 65th, 79th, 86th and 97th.
    # The goal is on the East Side, right where the upper transverse comes out.
    "Central Park": [
        ". . . . . . . . . . .",
        ". . . # # # # # . . .",
        ". . . # # # # # . . .",
        ". . . . . . . . . G .",
        ". . . # # # # # . . .",
        ". . . # # # # # . . .",
        ". . . . . . . . . . .",
        ". S . # # # # # . . .",
        ". . . # # # # # . . .",
        ". . . . . . . . . . .",
    ],
    "Dead-end streets": [
        ". . . . . . . . .",
        ". # # # # # # # .",
        ". . . . . . G # .",
        ". # # # # # # # .",
        ". S . . . . . . .",
    ],
    # The halal cart is in a courtyard whose only gate is on the far side.
    "The courtyard": [
        ". . . . . . . .",
        ". # # # # # # .",
        ". # . G . . # .",
        ". # . . . . # .",
        ". # . . . . # .",
        ". . . . . . # .",
        ". # # # # # # S",
        ". . . . . . . .",
    ],
}
