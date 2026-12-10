"""Run this file (locally, or with Pickcode's Run button) for guided tests.

    python run_all_tests.py              press Enter for Cycle 1, or type astar for Cycle 2
    python run_all_tests.py --astar      go straight to Cycle 2
    python run_all_tests.py --no-pause   correctness only for both cycles, no prompts
"""
import argparse
import os
import sys


class Finish(Exception):
    """The student typed q: a normal way to stop, not a failure."""


def ask(message, allowed=('',)):
    """Wait for Enter (or another allowed answer). q always finishes."""
    while True:
        try:
            answer = input(message).strip().lower()
        except (EOFError, OSError):
            raise Finish()
        if answer in ('q', 'quit'):
            raise Finish()
        if answer in allowed:
            return answer
        print('Choose ' + ', '.join('Enter' if a == '' else a for a in allowed) + ', or q to finish.')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--astar', action='store_true', help='start with Cycle 2 (A*)')
    parser.add_argument('--no-pause', action='store_true', help='correctness only, no prompts')
    parser.add_argument('--solution', action='store_true', help='instructor check: test instructor/solution.py')
    args = parser.parse_args(argv)

    here = os.path.dirname(os.path.abspath(__file__))
    if args.solution:
        if not os.path.isfile(os.path.join(here, 'instructor', 'solution.py')):
            print('--solution is an instructor option; instructor/solution.py is not here.')
            return 1
        os.environ['HS_USE_SOLUTION'] = '1'
    try:
        import test_correctness as tc
    except (ImportError, SyntaxError) as exc:
        print('Could not load the tests:', type(exc).__name__, exc)
        print('Keep run_all_tests.py and test_correctness.py together in the project folder.')
        return 1

    mods, passed = {}, set()
    paint = tc.paint
    pause = (lambda *a, **k: '') if args.no_pause else ask

    def header(text):
        print(paint('\n' + '=' * 64 + '\n' + text + '\n' + '=' * 64, 'cyan'))

    def cycle(number):
        search = 'greedy_best_first' if number == 1 else 'a_star'
        groups = ['MapGraph', 'build_grid_graph', 'heuristics', search]
        header(f'CYCLE {number}: ' + ('city_map.py and greedy.py' if number == 1 else 'a_star.py'))
        print('Each group tests one task on its own, so you can work on them in any order.\n')
        if not tc.check_files(groups, mods):
            return False
        ok = True
        for index, group in enumerate(groups):
            if group in passed:
                print(paint(f'✅ {group}: passed earlier in this run', 'green'))
                continue
            results = tc.run_group(group, tc.group_cases(group, mods), mods)
            if all(r.status == 'PASS' for r in results):
                passed.add(group)
            else:
                ok = False
                # Pause only after a group that needs work: a passing group is one line.
                if index < len(groups) - 1:
                    pause('\nPress Enter for the next group, or q to finish: ')
        if not ok:
            print(paint('\nThe "putting it together" checks run once every group above passes.', 'yellow'))
            return False
        print(paint('\nEvery group passed. Now your pieces together:', 'green'))
        results = tc.run_group('putting it together', tc.integration_cases(mods, number))
        return all(r.status == 'PASS' for r in results)

    def activity(title, action):
        """An investigation that crashes doesn't undo the correctness results."""
        header(title)
        try:
            action()
        except Finish:
            raise
        except Exception as exc:
            print(f'\n💥 This activity stopped: {type(exc).__name__}: {exc}')
            print('Your correctness results above still stand.')

    try:
        print('HEURISTIC SEARCH LAB: guided tests')
        print('Type q at any prompt to finish.')
        if args.astar:
            start = 'astar'
        elif args.no_pause:
            start = ''
        else:
            start = ask('\nPress Enter for Cycle 1 (greedy), or type astar for Cycle 2: ', ('', 'astar'))

        if start == '':
            if not cycle(1):
                if args.no_pause:
                    cycle(2)
                    return 1
                answer = ask('\nPress Enter to finish and fix these, or type astar to check A* anyway: ',
                             ('', 'astar'))
                if answer == '':
                    return 1
            elif not args.no_pause:
                from demonstrations import race, trap
                city, greedy = mods['city_map'], mods['greedy'].greedy_best_first
                pause('\nCycle 1 correctness passed! Press Enter for the race: ')
                activity('THE RACE: greedy vs Dijkstra', lambda: race.run_race(city, greedy, prompt=ask))
                pause('\nPress Enter for the Trap the Tourist challenge: ')
                activity('TRAP THE TOURIST (challenge)', lambda: trap.run_trap(city, greedy, prompt=ask))
                print('\nNext: write a_star.py. When you are ready, run this file and type astar.')
                pause('Press Enter to check a_star.py now, or q to finish: ')

        if not cycle(2):
            return 1
        if args.no_pause:
            return 0
        from demonstrations import race
        city = mods['city_map']
        greedy = mods.get('greedy') or tc.load('greedy')
        a_star = mods['a_star'].a_star
        pause('\nCycle 2 correctness passed! Press Enter for the three-way race: ')
        activity('THE THREE-WAY RACE', lambda: race.run_race(city, greedy.greedy_best_first, a_star, prompt=ask))
        pause('\nPress Enter for the subway rider: ')
        activity('THE SUBWAY RIDER (h = 0)',
                 lambda: race.run_subway_rider(city, greedy.greedy_best_first, a_star, prompt=ask))
        pause('\nPress Enter for Broadway: ')
        from demonstrations import broadway
        activity('BROADWAY', lambda: broadway.run_broadway(city, a_star, prompt=ask))
        print('\nLab session complete. Bring your predictions and results to your teacher.')
        return 0
    except Finish:
        print('\nFinished. Run this file again whenever you are ready.')
        return 0


if __name__ == '__main__':
    sys.exit(main())
