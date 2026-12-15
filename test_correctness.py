"""Correctness checks for the heuristic search lab. Students run run_all_tests.py.

Isolated groups test one student function at a time, using a trusted graph
built by these tests, so each task can be finished in any order. Integration
groups then run the student's pieces together.

Standard library only, so it runs in local Python and on Pickcode.
"""
from contextlib import redirect_stdout, redirect_stderr
from dataclasses import dataclass
import dis
import heapq
import importlib
import math
import os
import sys
import time
import traceback
from types import MethodType
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
STUDENT_FILES = ('city_map.py', 'greedy.py', 'a_star.py', 'solution.py')

# Emoji and box characters: print them as UTF-8 even when output is piped.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, ValueError):
        pass

# Instructor check: `python run_all_tests.py --solution` sets this variable and
# tests the gitignored instructor/solution.py instead of the student files.
USE_SOLUTION = os.environ.get('HS_USE_SOLUTION') == '1'
USE_COLOR = 'NO_COLOR' not in os.environ
TIME_LIMIT = 2.0
INF = math.inf


def paint(text, color):
    if not USE_COLOR:
        return str(text)
    codes = {'green': '92', 'red': '91', 'yellow': '93', 'cyan': '96', 'dim': '2'}
    return f'\033[{codes[color]}m{text}\033[0m'


# ── Running one case safely ──────────────────────────────────────────────────

class TestTimeout(BaseException):
    """BaseException, so a student's `except Exception` can't swallow it."""


def run_with_timeout(function, seconds=TIME_LIMIT):
    """Stop ordinary Python loops after `seconds`. Restores any debugger trace."""
    deadline = time.monotonic() + seconds
    previous = sys.gettrace()

    def check_time(frame, event, arg):
        if time.monotonic() >= deadline:
            raise TestTimeout(f'Stopped after {seconds:g}s: possibly an infinite loop.')
        return check_time

    try:
        sys.settrace(check_time)
        return function()
    finally:
        sys.settrace(previous)


class CapturedOutput:
    """Keep student print() output out of the results, but limit its size."""

    def __init__(self):
        self.text = ''

    def write(self, text):
        self.text += text[:max(0, 2000 - len(self.text))]
        return len(text)

    def flush(self):
        pass


@dataclass
class Result:
    group: str
    name: str
    status: str        # PASS, FAIL or ERROR
    detail: str = ''


NONE_HINT = ('hint: None is what a function gives back when it ends without `return`.\n'
             '      Is the function written yet, and does every branch return a value?')
COUNTER_HINT = ('hint: Python tried to compare two nodes to break a tie. Push\n'
                '      (priority, counter, node) and add 1 to counter on every push.')
KEY_ERROR_HINTS = {
    'get_neighbors': 'a node that is not on the map should give [], not an error.',
    'a_star': "a KeyError means looking up a node that isn't in the dictionary yet.\n"
              '      Rule 1: a node you haven\'t reached counts as math.inf, e.g. dist.get(node, math.inf).',
    'greedy_best_first': "a KeyError means looking up a node that isn't in the dictionary yet.\n"
                         '      Is every node you push given a parent first?',
}


def student_location(exc):
    frames = [f for f in traceback.extract_tb(exc.__traceback__)
              if os.path.basename(f.filename) in STUDENT_FILES]
    if not frames:
        return ''
    frame = frames[-1]
    return f'\n      at {os.path.basename(frame.filename)}:{frame.lineno} in {frame.name}: {frame.line}'


def run_case(group, name, function):
    output = CapturedOutput()

    def no_input(*args, **kwargs):
        raise RuntimeError('input() was called during a test. Tested functions should '
                           'use their arguments, not ask for typing.')

    try:
        with redirect_stdout(output), redirect_stderr(output), patch('builtins.input', no_input):
            run_with_timeout(function)
        return Result(group, name, 'PASS')
    except AssertionError as exc:
        detail = str(exc)
        status = 'FAIL'
    except (Exception, TestTimeout) as exc:
        status = 'ERROR'
        detail = f'{type(exc).__name__}: {exc}' + student_location(exc)
        if isinstance(exc, TypeError) and 'not supported between instances' in str(exc):
            detail += '\n' + COUNTER_HINT
        elif isinstance(exc, TypeError) and 'NoneType' in str(exc):
            detail += '\n' + NONE_HINT
        elif isinstance(exc, KeyError) and group in KEY_ERROR_HINTS:
            detail += '\nhint: ' + KEY_ERROR_HINTS[group]
        elif isinstance(exc, TestTimeout):
            detail += '\nhint: check that every loop moves forward, and that the search stops.'
    if output.text.strip():
        detail += '\n      your code printed:\n        ' + output.text.strip().replace('\n', '\n        ')
    return Result(group, name, status, detail)


def require(condition, message):
    # Checks stay on even under python -O.
    if not condition:
        raise AssertionError(message)


def expect(got, expected, label):
    if got != expected:
        message = f'{label}\n      expected: {expected!r}\n      got:      {got!r}'
        if got is None and expected is not None:
            message += '\n' + NONE_HINT
        raise AssertionError(message)


# ── Loading student files ────────────────────────────────────────────────────

def load(name):
    """Import a student file (or, in instructor mode, the reference solution)."""
    if USE_SOLUTION:
        folder = os.path.join(HERE, 'instructor')
        if folder not in sys.path:
            sys.path.insert(0, folder)
        return importlib.import_module('solution')
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    return importlib.import_module(name)


# ── A trusted graph, so tests never depend on the student's MapGraph ─────────

class TrustedMapGraph:
    def __init__(self, adj=None, pos=None):
        self._adj = {n: dict(nbrs) for n, nbrs in (adj or {}).items()}
        self._pos = dict(pos or {})

    def add_node(self, node, position):
        self._pos[node] = position
        self._adj.setdefault(node, {})

    def add_edge(self, u, v, weight, directed=False):
        for end in (u, v):
            if end not in self._pos:
                raise AssertionError(
                    f'add_edge({u!r}, {v!r}, ...) was called before {end!r} was added.\n'
                    'hint: add every intersection with add_node first, then connect them.')
        self._adj[u][v] = weight
        if not directed:
            self._adj[v][u] = weight

    def get_neighbors(self, node):
        return list(self._adj.get(node, {}).items())

    def get_nodes(self):
        return list(self._adj)

    def get_position(self, node):
        return self._pos[node]


METHODS = ('add_node', 'add_edge', 'get_neighbors', 'get_nodes', 'get_position')


def isolated(cls, target, adj=None, pos=None):
    """A student MapGraph whose methods are all trusted except `target`."""
    graph = object.__new__(cls)
    graph._adj = {n: dict(nbrs) for n, nbrs in (adj or {}).items()}
    graph._pos = dict(pos or {})
    for name in METHODS:
        if name != target:
            setattr(graph, name, MethodType(getattr(TrustedMapGraph, name), graph))
    return graph


def expect_state(graph, adj, pos):
    got_adj, got_pos = getattr(graph, '_adj', None), getattr(graph, '_pos', None)
    require(isinstance(got_adj, dict) and isinstance(got_pos, dict),
            'self._adj and self._pos must both be dictionaries.')
    expect(got_pos, pos, 'Stored positions (self._pos)')
    expect(got_adj, adj, 'Stored edges (self._adj)')


# ── MapGraph ─────────────────────────────────────────────────────────────────

def mapgraph_cases(mod):
    cls = mod.MapGraph
    cases = []

    def add(group, name, check):
        cases.append((group, name, check))

    def constructor():
        graph = isolated(cls, '__init__')
        cls.__init__(graph)
        expect_state(graph, {}, {})

    def separate():
        a, b = isolated(cls, '__init__'), isolated(cls, '__init__')
        cls.__init__(a)
        cls.__init__(b)
        a._adj['probe'], a._pos['probe'] = {}, (0, 0)
        expect_state(b, {}, {})

    add('MapGraph()', 'a new map starts empty', constructor)
    add('MapGraph()', 'each map has its own dictionaries', separate)

    def mutation(target, name, adj, pos, args, want_adj, want_pos, kwargs=None):
        def check():
            graph = isolated(cls, target, adj, pos)
            getattr(graph, target)(*args, **(kwargs or {}))
            try:
                expect_state(graph, want_adj, want_pos)
            except AssertionError as exc:
                node = args[0]
                if target == 'add_node' and want_adj.get(node) and graph._adj.get(node) == {}:
                    raise AssertionError(f'{exc}\n      hint: adding {node!r} again erased its edges. '
                                         'Only give a node {} if it is new.') from None
                raise
        add(target, name, check)

    mutation('add_node', 'add the first node', {}, {}, ('A', (2, 3)),
             {'A': {}}, {'A': (2, 3)})
    mutation('add_node', 'keep the nodes already there', {'A': {}}, {'A': (0, 0)}, ('B', (1, 4)),
             {'A': {}, 'B': {}}, {'A': (0, 0), 'B': (1, 4)})
    mutation('add_node', 'adding a node again keeps its edges and updates its position',
             {'A': {'B': 4}, 'B': {'A': 4}}, {'A': (0, 0), 'B': (1, 0)}, ('A', (5, 5)),
             {'A': {'B': 4}, 'B': {'A': 4}}, {'A': (5, 5), 'B': (1, 0)})
    mutation('add_node', 'a node can be named by its position', {}, {}, ((3, 1), (3, 1)),
             {(3, 1): {}}, {(3, 1): (3, 1)})

    two = ({'A': {}, 'B': {}}, {'A': (0, 0), 'B': (3, 4)})
    mutation('add_edge', 'connect both ways by default', *two, ('A', 'B', 5),
             {'A': {'B': 5}, 'B': {'A': 5}}, two[1])
    mutation('add_edge', 'directed=True connects one way only', *two, ('A', 'B', 5),
             {'A': {'B': 5}, 'B': {}}, two[1], {'directed': True})
    mutation('add_edge', 'keep edges already there',
             {'A': {'C': 2}, 'B': {}, 'C': {'A': 2}}, {'A': (0, 0), 'B': (1, 0), 'C': (0, 1)},
             ('A', 'B', 7),
             {'A': {'C': 2, 'B': 7}, 'B': {'A': 7}, 'C': {'A': 2}},
             {'A': (0, 0), 'B': (1, 0), 'C': (0, 1)})
    mutation('add_edge', 'weights can be 0 or fractional', *two, ('A', 'B', 1.5),
             {'A': {'B': 1.5}, 'B': {'A': 1.5}}, two[1])

    for missing_first in (False, True):
        def missing(missing_first=missing_first):
            graph = isolated(cls, 'add_edge', {'A': {}}, {'A': (0, 0)})
            args = ('Z', 'A', 1) if missing_first else ('A', 'Z', 1)
            try:
                graph.add_edge(*args)
            except KeyError:
                pass
            except Exception as exc:
                raise AssertionError(f'add_edge{args} raised {type(exc).__name__}; raise a KeyError instead.')
            else:
                raise AssertionError(
                    f'add_edge{args} should raise a KeyError: "Z" is not on the map,\n'
                    '      and add_edge has no position to give it.\n'
                    '      hint: check `if u not in self._pos:` (and the same for v) before connecting.')
            expect_state(graph, {'A': {}}, {'A': (0, 0)})
        side = 'u' if missing_first else 'v'
        add('add_edge', f'raise KeyError if {side} is not on the map, and change nothing', missing)

    for name, adj, node, want in [
        ('a node with no edges', {'A': {}}, 'A', []),
        ('a node that is not on the map', {'A': {}}, 'nowhere', []),
        ('every (neighbor, weight) pair once',
         {'A': {'B': 4, 'C': 0, 'D': 1.5}, 'B': {}, 'C': {}, 'D': {}}, 'A',
         [('B', 4), ('C', 0), ('D', 1.5)]),
    ]:
        def check(adj=adj, node=node, want=want):
            pos = {n: (i, 0) for i, n in enumerate(adj)}
            graph = isolated(cls, 'get_neighbors', adj, pos)
            got = graph.get_neighbors(node)
            require(isinstance(got, list), f'get_neighbors must return a list; got {got!r}'
                    + ('\n' + NONE_HINT if got is None else ''))
            require(sorted(got, key=repr) == sorted(want, key=repr),
                    f'get_neighbors({node!r})\n      expected (any order): {want!r}\n      got:      {got!r}')
            expect_state(graph, adj, pos)
        add('get_neighbors', name, check)

    for name, adj in [('an empty map', {}),
                      ('every node, including ones with no edges', {'A': {'B': 1}, 'B': {}, (2, 3): {}})]:
        def check(adj=adj):
            pos = {n: (i, 0) for i, n in enumerate(adj)}
            graph = isolated(cls, 'get_nodes', adj, pos)
            got = graph.get_nodes()
            require(isinstance(got, list), f'get_nodes must return a list; got {got!r}'
                    + ('\n' + NONE_HINT if got is None else ''))
            require(sorted(got, key=repr) == sorted(adj, key=repr),
                    f'get_nodes()\n      expected (any order): {list(adj)!r}\n      got:      {got!r}')
        add('get_nodes', name, check)

    for name, node, place in [('a named place', 'Union Sq', (4, 2)),
                              ('a node named by its position', (3, 1), (3, 1))]:
        def check(node=node, place=place):
            pos = {node: place, 'other': (9, 9)}
            graph = isolated(cls, 'get_position', {node: {}, 'other': {}}, pos)
            expect(graph.get_position(node), place, f'get_position({node!r})')
        add('get_position', name, check)
    return cases


# ── build_grid_graph ─────────────────────────────────────────────────────────

def grid_layout(rows, flip=True, swap=False, off_by_one=False):
    """Expected (positions, edges, start, goal); the options model common slips."""
    grid = [row.split() for row in rows]
    height = len(grid)

    def place(r, c):
        y = (height - (0 if off_by_one else 1) - r) if flip else r
        return (y, c) if swap else (c, y)

    cells, start, goal = {}, None, None
    for r, line in enumerate(grid):
        for c, symbol in enumerate(line):
            if symbol != '#':
                cells[(r, c)] = place(r, c)
                if symbol == 'S':
                    start = place(r, c)
                elif symbol == 'G':
                    goal = place(r, c)
    adj = {p: {} for p in cells.values()}
    for (r, c), p in cells.items():
        for nr, nc in ((r, c + 1), (r - 1, c)):
            if (nr, nc) in cells:
                q = cells[(nr, nc)]
                adj[p][q] = adj[q][p] = 1
    return adj, {p: p for p in adj}, start, goal


def build_trusted(mod, rows):
    """Run the student's builder, with TrustedMapGraph standing in for MapGraph."""
    with patch.object(mod, 'MapGraph', TrustedMapGraph):
        result = mod.build_grid_graph(list(rows))
    require(isinstance(result, tuple) and len(result) == 3,
            f'build_grid_graph must return (graph, start, goal); got {result!r}'
            + ('\n' + NONE_HINT if result is None else ''))
    graph, start, goal = result
    require(hasattr(graph, '_adj') and hasattr(graph, '_pos'),
            f'The graph returned should be a MapGraph; got {graph!r}.\n'
            '      hint: create it with graph = MapGraph().')
    return graph, start, goal


def diagnose_layout(rows, got_nodes, start, goal):
    """Name the slip if the student's layout matches exactly one common wrong one.
    (Some small maps look the same under two slips; then no hint is better than a wrong one.)"""
    matches = []
    for options, hint in [
        (dict(flip=False, swap=True), 'these are (row, column) pairs. Positions are (x, y): '
                                      'x is the column, y counts up from the bottom line.'),
        (dict(flip=False), 'your map is upside down: y should count up from the BOTTOM line.\n'
                           '      The top line of text is the farthest north, so it has the largest y.'),
        (dict(swap=True), 'x and y look swapped: x is the column (east), y comes from the row (north).'),
        (dict(off_by_one=True), 'every y is 1 too big. With 3 lines, y goes 2, 1, 0 '
                                '(number_of_lines - 1 - row).'),
    ]:
        adj, _, wrong_start, wrong_goal = grid_layout(rows, **options)
        if set(got_nodes) == set(adj) and (start, goal) == (wrong_start, wrong_goal):
            matches.append(hint)
    return 'hint: ' + matches[0] if len(matches) == 1 else ''


def grid_case(mod, rows):
    def check():
        want_adj, want_pos, want_start, want_goal = grid_layout(rows)
        graph, start, goal = build_trusted(mod, rows)
        picture = '\n        '.join(rows)
        layout_hint = diagnose_layout(rows, graph._pos, start, goal)
        where = f'for the map\n        {picture}'
        if (start, goal) != (want_start, want_goal):
            raise AssertionError(
                f'start and goal {where}\n      expected: start {want_start}, goal {want_goal}\n'
                f'      got:      start {start!r}, goal {goal!r}' + ('\n      ' + layout_hint if layout_hint else ''))
        if graph._pos != want_pos:
            missing = sorted(set(want_pos) - set(graph._pos))
            extra = sorted(set(graph._pos) - set(want_pos), key=repr)
            wrong = sorted(n for n in want_pos if n in graph._pos and graph._pos[n] != want_pos[n])
            lines = [f'Intersections {where}']
            if missing:
                lines.append(f'      missing: {missing}')
            if extra:
                lines.append(f'      should not be there: {extra}' +
                             ('  (buildings "#" are not intersections)' if any(isinstance(e, tuple) for e in extra) else ''))
            if wrong:
                lines.append(f'      wrong position stored for: {wrong[:4]} (a grid node\'s position is its own name)')
            if layout_hint:
                lines.append('      ' + layout_hint)
            raise AssertionError('\n'.join(lines))
        if graph._adj != want_adj:
            missing, extra = [], []
            for u in want_adj:
                for v in want_adj[u]:
                    if v not in graph._adj.get(u, {}):
                        missing.append((u, v))
            for u in graph._adj:
                for v in graph._adj[u]:
                    if v not in want_adj.get(u, {}):
                        extra.append((u, v))
            weights = {graph._adj[u][v] for u in graph._adj for v in graph._adj[u]}
            lines = [f'Streets (edges) {where}']
            if missing:
                lines.append(f'      missing: {missing[:4]}' + (' ...' if len(missing) > 4 else ''))
            if extra:
                lines.append(f'      should not be there: {extra[:4]}' + (' ...' if len(extra) > 4 else '') +
                             '\n      (only straight east/west/north/south neighbors, and never off the edge of a line)')
            if weights - {1}:
                lines.append(f'      every block of street has weight 1; found weights {sorted(weights)}')
            if missing and not extra and all((v, u) not in missing for u, v in missing):
                lines.append('      hint: some streets only go one way. Leave directed as False.')
            raise AssertionError('\n'.join(lines))
    return check


GRID_CASES = [
    ('one street', ['S . G']),
    ('the example in the docstring', ['. . G', '. # .', 'S . .']),
    ('north is up: the top line has the largest y', ['G', '.', '.', 'S']),
    ('a wide map (more columns than lines)', ['. . . . G', 'S . # . .']),
    ('buildings are not intersections', ['S # G', '. # .', '. . .']),
    ('streets never cut diagonally', ['G #', '# S']),
    ('the courtyard', ['. . . . . . .', '. # # # # # .', '. # . G . # .',
                       '. . . . . # .', '. # # # # # S', '. . . . . . .']),
]


def grid_cases(mod):
    return [('build_grid_graph', name, grid_case(mod, rows)) for name, rows in GRID_CASES]


# ── Heuristics ───────────────────────────────────────────────────────────────

def heuristic_cases(mod):
    cases = []
    table = {
        'manhattan': [((1, 2), (4, 6), 7), ((4, 6), (1, 2), 7), ((3, 3), (3, 3), 0),
                      ((-2, 3), (1, -1), 7), ((0.5, 0), (2, 1.5), 3.0)],
        'euclidean': [((1, 2), (4, 6), 5.0), ((4, 6), (1, 2), 5.0), ((3, 3), (3, 3), 0.0),
                      ((-1, -1), (2, 3), 5.0), ((0, 0), (1, 1), math.sqrt(2))],
        'zero': [((1, 2), (4, 6), 0), ((-5, 8), (2, 2), 0)],
    }
    for name, rows in table.items():
        for a, b, want in rows:
            def check(name=name, a=a, b=b, want=want):
                got = getattr(mod, name)(a, b)
                label = f'{name}({a}, {b})'
                require(isinstance(got, (int, float)) and not isinstance(got, bool),
                        f'{label} should return a number; got {got!r}' + ('\n' + NONE_HINT if got is None else ''))
                if not math.isclose(got, want, abs_tol=1e-9):
                    message = f'{label}\n      expected: {want!r}\n      got:      {got!r}'
                    dx, dy = b[0] - a[0], b[1] - a[1]
                    if name == 'manhattan' and math.isclose(got, dx + dy):
                        message += '\n      hint: a difference can be negative. abs() makes it a distance.'
                    elif name == 'euclidean' and math.isclose(got, dx * dx + dy * dy):
                        message += '\n      hint: that is the distance SQUARED. Take the square root.'
                    elif name == 'euclidean' and math.isclose(got, abs(dx) + abs(dy)):
                        message += "\n      hint: that's the New Yorker's block count. The pigeon flies straight."
                    raise AssertionError(message)
            cases.append((name, f'{name}({a}, {b}) = {want:g}', check))
    return cases


def t_manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def t_euclidean(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def t_zero(a, b):
    return 0


def positions_only(heuristic):
    """Wrap a heuristic so passing it nodes instead of positions fails clearly."""
    def h(a, b):
        for p in (a, b):
            if not (isinstance(p, tuple) and len(p) == 2
                    and all(isinstance(v, (int, float)) for v in p)):
                raise AssertionError(
                    f'The heuristic was called with ({a!r}, {b!r}).\n'
                    '      Heuristics take two POSITIONS:\n'
                    '        heuristic(graph.get_position(node), graph.get_position(goal))')
        return heuristic(a, b)
    h.__name__ = heuristic.__name__
    return h


# ── Reference search (used to explain mistakes and for integration) ─────────

class VariantGaveUp(Exception):
    pass


def reference_search(graph, start, goal, heuristic, priority, discovery, *,
                     goal_on_push=False, skip_finished=True, ties='counter'):
    """One search with switches. priority: 'h', 'g' or 'g+h'. discovery:
    'first' (keep the first parent), 'overwrite' (re-push when seen again),
    or 'relax' (update when cheaper). The default switches follow the rules
    in greedy.py (priority 'h', discovery 'first') and a_star.py ('g+h', 'relax');
    the others model common mistakes so the tests can name them."""
    goal_pos = graph.get_position(goal)

    def entry(cost, node):
        h = heuristic(graph.get_position(node), goal_pos)
        value = {'h': h, 'g': cost, 'g+h': cost + h}[priority]
        return (value, counter, node) if ties == 'counter' else (value, node)

    counter = 0
    best, parent, finished, explored = {start: 0}, {start: None}, set(), []
    heap = [entry(0, start)]
    pops = 0
    while heap:
        node = heapq.heappop(heap)[-1]
        pops += 1
        if pops > 500:
            raise VariantGaveUp()
        if skip_finished and node in finished:
            continue
        finished.add(node)
        explored.append(node)
        if node == goal and not goal_on_push:
            return trace_path(parent, goal), explored
        for neighbor, weight in graph.get_neighbors(node):
            cost = best[node] + weight
            if discovery == 'first':
                if neighbor in parent:
                    continue
            elif discovery == 'overwrite':
                if neighbor in finished:
                    continue
            elif discovery == 'relax_or_equal':
                if cost > best.get(neighbor, INF):
                    continue
            elif cost >= best.get(neighbor, INF):
                continue
            best[neighbor] = cost
            parent[neighbor] = node
            counter += 1
            heapq.heappush(heap, entry(cost, neighbor))
            if goal_on_push and neighbor == goal:
                return trace_path(parent, goal), explored
    return None, explored


def trace_path(parent, goal):
    path, node = [], goal
    while node is not None:
        path.append(node)
        node = parent[node]
    return path[::-1]


GREEDY = dict(priority='h', discovery='first')
ASTAR = dict(priority='g+h', discovery='relax')

MISTAKES = {
    'greedy_best_first': [
        (dict(GREEDY, goal_on_push=True),
         'your result matches a search that checks for the goal when it PUSHES a node.\n'
         '      Rule 3: check when you pop it.'),
        (dict(priority='h', discovery='overwrite', skip_finished=False),
         'your result matches a search that changes a node\'s parent when it finds the node again.\n'
         '      Rule 2: push each node only the first time, and keep that first parent.'),
        (dict(GREEDY, ties='node'),
         'your result matches a search that breaks ties by comparing the nodes themselves.\n'
         '      Rule 1: push (priority, counter, node), so ties go to whichever was pushed first.'),
        (dict(priority='g', discovery='relax'),
         'your result matches a search ordered by cost so far. That\'s Dijkstra!\n'
         '      Greedy\'s priority is only the heuristic\'s guess.'),
        (dict(ASTAR),
         'your result matches A*, which adds cost so far to the guess. Save that for a_star.py!\n'
         '      Greedy\'s priority is only the heuristic\'s guess.'),
    ],
    'a_star': [
        (dict(priority='g', discovery='relax'),
         'your result matches Dijkstra: the heap is ordered by cost so far only.\n'
         '      Rule 2: the priority is cost so far + the heuristic\'s guess.'),
        (dict(priority='h', discovery='relax'),
         'your result matches a search ordered by the heuristic only (like greedy).\n'
         '      Rule 2: the priority is cost so far + the heuristic\'s guess.'),
        (dict(GREEDY),
         'your result matches your greedy search. A* also tracks the cost so far,\n'
         '      and updates a neighbor when it finds a cheaper way there (rule 5).'),
        (dict(ASTAR, goal_on_push=True),
         'your result matches a search that checks for the goal when it PUSHES a node.\n'
         '      Rule 4: check when you finish it. A cheaper way to the goal might still be waiting.'),
        (dict(ASTAR, skip_finished=False),
         'a node was explored twice. Rule 3: when you pop a node you already finished,\n'
         '      skip it, BEFORE adding it to explored.'),
        (dict(ASTAR, discovery='relax_or_equal'),
         'your result matches a search that also updates a neighbor when the new cost is EQUAL.\n'
         '      Rule 5: update only when going through this node is cheaper (<, not <=).'),
        (dict(ASTAR, ties='node'),
         'your result matches a search that breaks ties by comparing the nodes themselves.\n'
         '      Rule 2: push (priority, counter, node), so ties go to whichever was pushed first.'),
    ],
}


def explain(function_name, graph, start, goal, heuristic, got):
    for options, hint in MISTAKES[function_name]:
        try:
            if reference_search(graph, start, goal, heuristic, **options) == got:
                return 'hint: ' + hint
        except (TypeError, VariantGaveUp):
            continue
    path, explored = got
    want_path, want_explored = reference_search(graph, start, goal, heuristic,
                                                **(GREEDY if function_name == 'greedy_best_first' else ASTAR))
    if len(set(map(repr, explored))) < len(explored):
        twice = next(n for i, n in enumerate(explored) if n in explored[:i])
        return f'hint: {twice!r} was explored twice. Each node should be explored at most once.'
    if explored and explored[0] != start:
        return 'hint: explored should begin with start, the first node you pop.'
    if explored == want_explored and path and want_path:
        if path == want_path[::-1]:
            return 'hint: explored is right, but the path is backwards. Reverse it before returning.'
        if path == [goal]:
            return ('hint: explored is right, but the path is only the goal. Does the loop that\n'
                    '      follows the parents finish before you return?')
        return 'hint: explored is right; only the path is wrong. Check how you record and follow parents.'
    return ''


# ── Search fixtures (hand-checked) ───────────────────────────────────────────
# Each: (name, adj, pos, start, goal, heuristic, expected path, expected explored)

def directed(*edges):
    adj = {}
    for u, v, w in edges:
        adj.setdefault(u, {})[v] = w
        adj.setdefault(v, {})
    return adj


def undirected(*edges):
    adj = {}
    for u, v, w in edges:
        adj.setdefault(u, {})[v] = w
        adj.setdefault(v, {})[u] = w
    return adj


LINE = (undirected(('A', 'B', 1), ('B', 'C', 1), ('C', 'D', 1)),
        {'A': (0, 0), 'B': (1, 0), 'C': (2, 0), 'D': (3, 0)})
TIES_MIXED = (undirected(('S', 1, 1), ('S', 'Q', 1), (1, 'G', 1), ('Q', 'G', 1)),
              {'S': (0, 0), 1: (1, 0), 'Q': (0, 1), 'G': (1, 1)})
TIES_LETTERS = (undirected(('S', 'Z', 1), ('S', 'A', 1), ('Z', 'G', 1), ('A', 'G', 1)),
                {'S': (0, 0), 'Z': (1, 0), 'A': (0, 1), 'G': (1, 1)})
SUBWAY = (undirected(('S', 'A', 1), ('S', 'B', 1), ('S', 'G', 1)),
          {'S': (0, 0), 'A': (1, 0), 'B': (0, 1), 'G': (5, 5)})
UNREACHABLE = ({**undirected(('S', 'A', 1)), 'G': {}}, {'S': (0, 0), 'A': (1, 0), 'G': (5, 0)})
SQUARES = (undirected(('Union Sq', 'Madison Sq', 2), ('Madison Sq', 'Herald Sq', 3),
                      ('Madison Sq', 'Bryant Park', 4), ('Herald Sq', 'Times Sq', 2),
                      ('Bryant Park', 'Times Sq', 3)),
           {'Union Sq': (4, 2), 'Madison Sq': (4, 4), 'Herald Sq': (3, 6),
            'Bryant Park': (5, 7), 'Times Sq': (3, 8)})
SQUARES_ROUTE = ['Union Sq', 'Madison Sq', 'Herald Sq', 'Times Sq']

GREEDY_FIXTURES = [
    ('start is the goal', {'A': {}}, {'A': (0, 0)}, 'A', 'A', t_manhattan, ['A'], ['A']),
    ('a straight street', *LINE, 'A', 'D', t_manhattan, ['A', 'B', 'C', 'D'], ['A', 'B', 'C', 'D']),
    ('greedy ignores road costs: it should take the EXPENSIVE route here',
     undirected(('S', 'A', 10), ('S', 'B', 1), ('A', 'G', 10), ('B', 'G', 1)),
     {'S': (0, 0), 'A': (2, 0), 'B': (1, 1), 'G': (3, 0)}, 'S', 'G', t_manhattan,
     ['S', 'A', 'G'], ['S', 'A', 'G']),
    ('a node keeps the first parent it was found from',
     undirected(('S', 'A', 1), ('S', 'B', 1), ('A', 'N', 1), ('B', 'N', 1), ('N', 'G', 1)),
     {'S': (0, 0), 'A': (1, 0), 'B': (0, 1), 'N': (1, -1), 'G': (4, 4)}, 'S', 'G', t_manhattan,
     ['S', 'A', 'N', 'G'], ['S', 'A', 'B', 'N', 'G']),
    ('ties go to whichever was pushed first ("Z" before "A")', *TIES_LETTERS, 'S', 'G', t_manhattan,
     ['S', 'Z', 'G'], ['S', 'Z', 'G']),
    ('ties between different kinds of names (needs the counter)', *TIES_MIXED, 'S', 'G', t_manhattan,
     ['S', 1, 'G'], ['S', 1, 'G']),
    ('the subway rider (h = 0): the goal is checked when popped', *SUBWAY, 'S', 'G', t_zero,
     ['S', 'G'], ['S', 'A', 'B', 'G']),
    ('the goal cannot be reached', *UNREACHABLE, 'S', 'G', t_manhattan, None, ['S', 'A']),
    ('named places: the heuristic gets positions', *SQUARES, 'Union Sq', 'Times Sq', t_manhattan,
     SQUARES_ROUTE, SQUARES_ROUTE),
]

ASTAR_FIXTURES = [
    ('start is the goal', {'A': {}}, {'A': (0, 0)}, 'A', 'A', t_manhattan, ['A'], ['A']),
    ('a straight street', *LINE, 'A', 'D', t_manhattan, ['A', 'B', 'C', 'D'], ['A', 'B', 'C', 'D']),
    ('the cheaper route takes more blocks',
     undirected(('S', 'G', 10), ('S', 'A', 1), ('A', 'G', 1)),
     {'S': (0, 0), 'A': (1, 0), 'G': (2, 0)}, 'S', 'G', t_manhattan, ['S', 'A', 'G'], ['S', 'A', 'G']),
    ('the heuristic steers the search east, toward the goal',
     undirected(('S', 'W1', 1), ('S', 'E1', 1), ('W1', 'W2', 1), ('E1', 'E2', 1), ('E2', 'G', 1)),
     {'S': (0, 0), 'W1': (-1, 0), 'W2': (-2, 0), 'E1': (1, 0), 'E2': (2, 0), 'G': (3, 0)},
     'S', 'G', t_manhattan, ['S', 'E1', 'E2', 'G'], ['S', 'E1', 'E2', 'G']),
    ('improve an earlier estimate, and skip nodes already finished',
     directed(('A', 'B', 9), ('A', 'C', 1), ('B', 'D', 1), ('B', 'E', 20), ('C', 'B', 1), ('C', 'D', 8)),
     {'A': (0, 0), 'B': (1, 0), 'C': (0, 1), 'D': (1, 1), 'E': (2, 2)}, 'A', 'E', t_zero,
     ['A', 'C', 'B', 'E'], ['A', 'C', 'B', 'D', 'E']),
    ('the goal is checked when finished, not when first pushed',
     directed(('S', 'G', 5), ('S', 'A', 1), ('A', 'G', 1)),
     {'S': (0, 0), 'A': (1, 0), 'G': (2, 0)}, 'S', 'G', t_zero, ['S', 'A', 'G'], ['S', 'A', 'G']),
    ('ties go to whichever was pushed first ("Z" before "A")', *TIES_LETTERS, 'S', 'G', t_manhattan,
     ['S', 'Z', 'G'], ['S', 'Z', 'A', 'G']),
    ('ties between different kinds of names (needs the counter)', *TIES_MIXED, 'S', 'G', t_manhattan,
     ['S', 1, 'G'], ['S', 1, 'Q', 'G']),
    ('the goal cannot be reached', *UNREACHABLE, 'S', 'G', t_manhattan, None, ['S', 'A']),
    ('named places: the heuristic gets positions', *SQUARES, 'Union Sq', 'Times Sq', t_manhattan,
     SQUARES_ROUTE, SQUARES_ROUTE),
]


def check_result_shape(function_name, result):
    require(isinstance(result, tuple) and len(result) == 2,
            f'{function_name} must return (path, explored); got {result!r}'
            + ('\n' + NONE_HINT if result is None else ''))
    path, explored = result
    require(path is None or isinstance(path, list), f'path must be a list or None; got {path!r}')
    require(isinstance(explored, list), f'explored must be a list; got {explored!r}')
    return path, explored


def search_case(mod, function_name, adj, pos, start, goal, heuristic, want_path, want_explored):
    def check():
        graph = TrustedMapGraph(adj, pos)
        got = check_result_shape(function_name, getattr(mod, function_name)(
            graph, start, goal, positions_only(heuristic)))
        if got != (want_path, want_explored):
            lines = [f'{function_name}(graph, {start!r}, {goal!r}, {heuristic.__name__[2:]})',
                     f'      expected path:     {want_path!r}',
                     f'      got path:          {got[0]!r}',
                     f'      expected explored: {want_explored!r}',
                     f'      got explored:      {got[1]!r}']
            hint = explain(function_name, TrustedMapGraph(adj, pos), start, goal, heuristic, got)
            if hint:
                lines.append('      ' + hint)
            raise AssertionError('\n'.join(lines))
        expect_state(graph, adj, pos)
    return check


def search_cases(mod, function_name):
    fixtures = GREEDY_FIXTURES if function_name == 'greedy_best_first' else ASTAR_FIXTURES
    return [(function_name, name, search_case(mod, function_name, *rest))
            for name, *rest in fixtures]


# ── Integration: the student's pieces working together ───────────────────────

INTEGRATION_MAPS = {
    'the courtyard': ['. . . . . . .', '. # # # # # .', '. # . G . # .',
                      '. . . . . # .', '. # # # # # S', '. . . . . . .'],
    'a small maze': ['S . . # . . .', '# # . # . # .', '. . . . . # .',
                     '. # # # # # .', '. . . . . . G'],
    'Times Square (open grid)': ['. . . . . . G', '. . . . . . .', '. . . . . . .',
                                 '. . . . . . .', 'S . . . . . .'],
    'no way through': ['S . # . G', '. . # . .'],
}


def snapshot(graph):
    return ({n: dict(v) for n, v in graph._adj.items()}, dict(graph._pos))


def integration_cases(mods, cycle):
    city = mods['city_map']
    function_name = 'greedy_best_first' if cycle == 1 else 'a_star'
    search = getattr(mods['greedy' if cycle == 1 else 'a_star'], function_name)
    standard = GREEDY if cycle == 1 else ASTAR
    group = 'together: ' + ('greedy' if cycle == 1 else 'A*')
    heuristics = ['manhattan', 'euclidean'] + (['zero'] if cycle == 2 else [])
    cases = []

    def named_places():
        graph = city.MapGraph()
        for place, xy in SQUARES[1].items():
            graph.add_node(place, xy)
        for u, nbrs in SQUARES[0].items():
            for v, w in nbrs.items():
                graph.add_edge(u, v, w, directed=True)
        got = check_result_shape(function_name, search(graph, 'Union Sq', 'Times Sq', city.manhattan))
        expect(got, (SQUARES_ROUTE, SQUARES_ROUTE), 'Your MapGraph + your search on named places (path, explored)')

    cases.append((group, 'named places: your MapGraph and your search', named_places))

    for map_name, rows in INTEGRATION_MAPS.items():
        for h_name in heuristics:
            def check(rows=rows, h_name=h_name, map_name=map_name):
                graph, start, goal = city.build_grid_graph(list(rows))
                heuristic = getattr(city, h_name)
                before = snapshot(graph)
                want = reference_search(graph, start, goal, heuristic, **standard)
                got = check_result_shape(function_name, search(graph, start, goal, heuristic))
                if got != want:
                    lines = [f'{map_name} with {h_name}:', '        ' + '\n        '.join(rows),
                             f'      expected path:     {want[0]!r}', f'      got path:          {got[0]!r}',
                             f'      expected explored: {len(want[1])} nodes, starting {want[1][:5]!r}',
                             f'      got explored:      {len(got[1])} nodes, starting {got[1][:5]!r}']
                    hint = explain(function_name, graph, start, goal, heuristic, got)
                    lines.append('      ' + (hint or 'hint: the isolated tests above use small maps; '
                                             'compare your code with each numbered rule in the docstring.'))
                    raise AssertionError('\n'.join(lines))
                if cycle == 2 and want[0] is not None:
                    shortest = reference_search(graph, start, goal, t_zero, priority='g', discovery='relax')[0]
                    require(len(got[0]) == len(shortest),
                            f'A* found a {len(got[0]) - 1}-block route; the shortest is {len(shortest) - 1}.')
                require(snapshot(graph) == before, 'The search changed the graph. It should only read it.')
            cases.append((group, f'{map_name}, {h_name}', check))

    def repeated():
        graph, start, goal = city.build_grid_graph(list(INTEGRATION_MAPS['a small maze']))
        first = search(graph, start, goal, city.manhattan)
        second = search(graph, start, goal, city.manhattan)
        expect(second, first, 'Searching the same map twice should give the same answer')

    cases.append((group, 'searching twice gives the same answer', repeated))
    return cases


# ── Groups and display ───────────────────────────────────────────────────────

FILE_OF = {'MapGraph': 'city_map', 'build_grid_graph': 'city_map', 'heuristics': 'city_map',
           'greedy_best_first': 'greedy', 'a_star': 'a_star'}


def group_cases(group, mods):
    mod = mods[FILE_OF[group]]
    if group == 'MapGraph':
        return mapgraph_cases(mod)
    if group == 'build_grid_graph':
        return grid_cases(mod)
    if group == 'heuristics':
        return heuristic_cases(mod)
    return search_cases(mod, group)


def load_files(names, mods):
    """Import each file once; return an ERROR result for each that fails."""
    problems = []
    for name in names:
        if name in mods:
            continue
        box = []
        result = run_case('setup', f'load {name}.py', lambda name=name: box.append(load(name)))
        if result.status == 'PASS':
            mods[name] = box[0]
        else:
            result.detail += ('\nhint: a file must load before it can be tested. Fix this error first;'
                              '\n      the line number above shows where.')
            problems.append(result)
    return problems


def unwritten(function):
    """True if a function's body is still just `pass` (and maybe a docstring)."""
    try:
        ops = [(i.opname, i.argval) for i in dis.get_instructions(function)
               if i.opname not in ('RESUME', 'NOP', 'CACHE')]
    except TypeError:
        return False
    return ops in ([('RETURN_CONST', None)], [('LOAD_CONST', None), ('RETURN_VALUE', None)])


def target_function(mods, case_group):
    city = mods.get('city_map')
    if case_group == 'MapGraph()':
        return city.MapGraph.__init__
    if case_group in METHODS:
        return getattr(city.MapGraph, case_group, None)
    for name in ('city_map', 'greedy', 'a_star'):
        function = getattr(mods.get(name), case_group, None)
        if callable(function):
            return function
    return None


def run_group(title, cases, mods=None):
    """Run cases and print one line, plus details for anything that needs work.
    Functions that are still just `pass` get one "not written yet" line."""
    results = []
    for group, name, check in cases:
        function = target_function(mods, group) if mods else None
        if function is not None and unwritten(function):
            results.append(Result(group, name, 'TODO'))
        else:
            results.append(run_case(group, name, check))
    show(title, results)
    return results


SHOW_IN_FULL = 3  # failures shown in full per group; fixing those usually fixes the rest


def cause(result):
    """What a failure has in common with others: its hint, or where an error happened."""
    for line in result.detail.split('\n'):
        stripped = line.strip()
        if stripped.startswith('hint:') or (stripped.startswith('at ') and '.py:' in stripped):
            return stripped
    return None


def show(title, results):
    """One line for the group. While it is unfinished, one line per function under it
    (✅ done, ❌ needs work, ⬜ not written), so finished work never disappears from view.
    Failures are listed under their own function."""
    passed = sum(r.status == 'PASS' for r in results)
    ok = passed == len(results)
    print(paint(f"{'✅' if ok else '❌'} {title}: {passed}/{len(results)} passed", 'green' if ok else 'red'))
    if ok:
        return ok
    by_function = {}  # in test order, which follows the task list in the student's file
    for r in results:
        by_function.setdefault(r.group, []).append(r)
    one_function = len(by_function) == 1  # the group line already says it all
    state = {'shown': 0, 'causes': set()}
    for group, rs in by_function.items():
        name = 'MapGraph.__init__' if group == 'MapGraph()' else group
        count = len(rs)
        done = sum(r.status == 'PASS' for r in rs)
        if all(r.status == 'TODO' for r in rs):
            print(paint(f'   ⬜ {name}: not written yet ({count} test{"s" if count > 1 else ""} waiting)', 'dim'))
            continue
        if one_function:
            show_failures(rs, state, indent='   ')
        elif done == count:
            given = ' (already written for you)' if group == 'MapGraph()' else ''
            print(paint(f'   ✅ {name}: {done}/{count} passed{given}', 'green'))
        else:
            print(paint(f'   ❌ {name}: {done}/{count} passed', 'red'))
            show_failures(rs, state, indent='      ')
    return ok


def show_failures(results, state, indent):
    """Print failed cases; repeats of one cause, and anything past SHOW_IN_FULL, get one line."""
    for r in results:
        if r.status in ('PASS', 'TODO'):
            continue
        icon, color = ('💥', 'yellow') if r.status == 'ERROR' else ('❌', 'red')
        reason = cause(r)
        if reason and reason in state['causes']:
            print(paint(f'{indent}{icon} {r.name}', color) + paint('  (same problem as above)', 'dim'))
            continue
        if state['shown'] >= SHOW_IN_FULL:
            print(paint(f'{indent}{icon} {r.name}', color) + paint('  (fix the ones above first)', 'dim'))
            continue
        state['shown'] += 1
        state['causes'].add(reason)
        print(paint(f'{indent}{icon} {r.name}', color))
        for line in r.detail.split('\n'):
            # Continuation lines already carry six spaces of their own.
            print(indent + ('' if line.startswith('      ') else '   ') + line)


def check_files(groups, mods):
    """Load the files these groups need. Returns True if they all loaded."""
    files = list(dict.fromkeys(FILE_OF[g] for g in groups))
    problems = load_files(files, mods)
    if problems:
        show('loading your files', problems)
    return not problems


if __name__ == '__main__':
    print('Run run_all_tests.py for the guided tests. Running every group once, without pauses:\n')
    mods = {}
    groups = ['MapGraph', 'build_grid_graph', 'heuristics', 'greedy_best_first', 'a_star']
    check_files(groups, mods)
    for group in groups:
        if FILE_OF[group] in mods:
            run_group(group, group_cases(group, mods), mods)
