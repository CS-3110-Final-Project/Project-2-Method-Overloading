# CS 3110 - Combined Group Project
# Turnstile DFA + Method Overloading Checker
#
# Group Members:
# Jacob Lee
# Justin Li
# Cecilia Nguyen
# Hope Gomez

from pathlib import Path

from turnstile import (
    Turnstile,
    INPUTS,
    ACCEPTING_STATES
)

from syntax_checker import (
    check_program,
    SyntaxErrorCheck
)

# Map method arguments to turnstile operations
ACTIONS = {
    1: 'push_attempt',
    2: 'pass_through',
    3: 'emergency_trigger',
    4: 'reset_emergency'
}


# Validate method calls before controlling the DFA
def execute_script(machine, source):
    calls = check_program(source)

    # Check action codes before changing states
    for name, values, signature in calls:
        if name == 'action' and signature == ('int',):
            if values[0] not in ACTIONS:
                raise SyntaxErrorCheck(
                    'Unknown action code: '
                    + str(values[0])
                )

    print('Syntax valid.')
    print('Overloaded method calls resolved:')

    for name, values, signature in calls:

        if name == 'access' and signature == ('int',):
            event = 'coin_inserted'

        elif name == 'access' and signature == ('float',):
            event = 'pass_scanned'

        elif name == 'action' and signature == ('int',):
            event = ACTIONS[values[0]]

        else:
            # Validate other methods without executing them
            print(
                'Checked:', name, signature,
                '(no turnstile action)'
            )
            continue

        # Apply the validated input to the DFA
        before, after = machine.handle(event)

        print(
            f'{name}{signature}: '
            f'{before} --{event}--> {after}'
        )

    return calls


# Main menu
def main():
    machine = Turnstile()

    print('CS 3110 - Combined Project')
    print('Turnstile + Method Overloading Checker')

    while True:
        print('\nCurrent state:', machine.state)
        print(
            'Accepting state:',
            machine.state in ACCEPTING_STATES
        )

        print('\n1. Operate turnstile manually')
        print('2. Validate and execute example program')
        print('3. Validate and execute a .txt program')
        print('0. Exit')

        choice = input('Choice: ').strip()

        if choice == '0':
            print('Exiting program.')
            break

        elif choice == '1':
            # Display available DFA inputs
            for index, event in enumerate(INPUTS, 1):
                print(f'{index}. {event}')

            selection = input(
                'Input number: '
            ).strip()

            if (
                not selection.isdigit()
                or not 1 <= int(selection) <= len(INPUTS)
            ):
                print('Invalid selection.')
                continue

            event = INPUTS[int(selection) - 1]

            before, after = machine.handle(event)

            print(
                f'{before} --{event}--> {after}'
            )

        elif choice in ('2', '3'):
            try:
                if choice == '2':
                    # Read the included example program
                    source = Path(__file__).with_name(
                        'example_program.txt'
                    ).read_text(encoding='utf-8')

                else:
                    # Read a user-provided program
                    path = input(
                        'Enter .txt file path: '
                    ).strip()

                    source = Path(path).read_text(
                        encoding='utf-8'
                    )

                # Start a fresh DFA for each program
                machine = Turnstile()

                execute_script(machine, source)

            except (
                SyntaxErrorCheck,
                OSError,
                ValueError
            ) as error:
                print('Checker error:', error)

        else:
            print('Invalid selection.')


# Start the combined program
if __name__ == '__main__':
    main()
