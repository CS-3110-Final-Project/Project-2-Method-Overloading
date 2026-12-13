# CS 3110 - Method Overloading Syntax Checker
# Group Members:
# Jacob Lee, Justin Li, Cecilia Nguyen, Hope Gomez

import re

# Recognize identifiers, numbers, and symbols
TOKEN = re.compile(
    r'\s*(?:(//[^\n]*)|([A-Za-z_]\w*)|'
    r'(\d+\.\d+|\d+)|([{}(),;.=+\-]))'
)

KEYWORDS = {
    'class', 'new', 'int',
    'float', 'void', 'return'
}


class SyntaxErrorCheck(ValueError):
    pass


# Convert source code into tokens
def tokenize(source):
    tokens = []
    pos = 0

    while pos < len(source):
        if source[pos:].strip() == '':
            break

        match = TOKEN.match(source, pos)

        if not match:
            raise SyntaxErrorCheck(
                'Unexpected character at position '
                + str(pos)
            )

        pos = match.end()

        if not match.group(1):
            tokens.append(
                match.group(2)
                or match.group(3)
                or match.group(4)
            )

    return tokens


# Checker for method declarations and calls
class Checker:

    def __init__(self, source):
        self.tokens = tokenize(source)
        self.pos = 0
        self.methods = {}
        self.class_name = None
        self.object_name = None
        self.calls = []

    def peek(self, offset=0):
        index = self.pos + offset

        if index < len(self.tokens):
            return self.tokens[index]

        return None

    def take(self, expected=None):
        item = self.peek()

        if item is None or (
            expected is not None
            and item != expected
        ):
            raise SyntaxErrorCheck(
                f'Expected {expected or "token"}, '
                f'got {item or "end of file"}'
            )

        self.pos += 1
        return item

    # Check that a name is a valid identifier
    def identifier(self):
        value = self.take()

        if not re.fullmatch(
            r'[A-Za-z_]\w*', value
        ) or value in KEYWORDS:
            raise SyntaxErrorCheck(
                'Expected identifier, got ' + value
            )

        return value

    # Accept supported parameter types
    def data_type(self):
        value = self.take()

        if value not in ('int', 'float'):
            raise SyntaxErrorCheck(
                'Expected int or float, got ' + value
            )

        return value

    # Identify integer or float arguments
    def argument(self):
        sign = ''

        if self.peek() == '-':
            sign = self.take()

        value = self.take()

        if re.fullmatch(r'\d+', value):
            return 'int', int(sign + value)

        if re.fullmatch(r'\d+\.\d+', value):
            return 'float', float(sign + value)

        raise SyntaxErrorCheck(
            'Arguments must be numeric literals: '
            + value
        )

    def arguments(self):
        args = []

        if self.peek() != ')':
            args.append(self.argument())

            while self.peek() == ',':
                self.take(',')
                args.append(self.argument())

        return args

    # Parse the class, object, and method calls
    def parse(self):
        self.take('class')
        self.class_name = self.identifier()
        self.take('{')

        if self.peek() == '}':
            raise SyntaxErrorCheck(
                'Class must declare at least one method'
            )

        while self.peek() != '}':
            self.method_declaration()

        self.take('}')

        declared = self.identifier()
        self.object_name = self.identifier()

        self.take('=')
        self.take('new')

        created = self.identifier()

        self.take('(')
        self.take(')')
        self.take(';')

        if (
            declared != self.class_name
            or created != self.class_name
        ):
            raise SyntaxErrorCheck(
                'Object type must match declared class'
            )

        if self.peek() is None:
            raise SyntaxErrorCheck(
                'Program needs at least one method invocation'
            )

        while self.peek() is not None:
            self.method_invocation()

        return self.calls

    # Validate declarations and overloaded signatures
    def method_declaration(self):
        return_type = self.take()

        if return_type not in (
            'int', 'float', 'void'
        ):
            raise SyntaxErrorCheck(
                'Invalid method return type: '
                + return_type
            )

        name = self.identifier()
        self.take('(')

        types = []

        if self.peek() != ')':
            types.append(self.data_type())
            self.identifier()

            while self.peek() == ',':
                self.take(',')
                types.append(self.data_type())
                self.identifier()

        self.take(')')

        signature = tuple(types)

        if signature in self.methods.get(
            name, set()
        ):
            raise SyntaxErrorCheck(
                'Duplicate overload: '
                + name + str(signature)
            )

        self.methods.setdefault(
            name, set()
        ).add(signature)

        # Validate statements inside the method body
        self.take('{')

        while self.peek() != '}':
            if self.peek() is None:
                raise SyntaxErrorCheck(
                    'Unclosed method body'
                )

            if self.peek() == 'return':
                self.take('return')
                self.expression()
                self.take(';')

            elif self.peek(1) == '=':
                self.identifier()
                self.take('=')
                self.expression()
                self.take(';')

            elif self.peek(1) == '.':
                self.identifier()
                self.take('.')
                self.identifier()
                self.take('(')
                self.arguments()
                self.take(')')
                self.take(';')

            else:
                raise SyntaxErrorCheck(
                    'Invalid statement in method body'
                )

        self.take('}')

    # Validate simple expressions
    def expression(self):
        value = self.take()

        pattern = r'[A-Za-z_]\w*|\d+(?:\.\d+)?'

        if not re.fullmatch(pattern, value):
            raise SyntaxErrorCheck(
                'Invalid expression: ' + value
            )

        while self.peek() in ('+', '-'):
            self.take()
            value = self.take()

            if not re.fullmatch(pattern, value):
                raise SyntaxErrorCheck(
                    'Invalid expression: ' + value
                )

    # Find the matching overloaded method
    def method_invocation(self):
        obj = self.identifier()

        self.take('.')
        name = self.identifier()
        self.take('(')

        args = self.arguments()

        self.take(')')
        self.take(';')

        if obj != self.object_name:
            raise SyntaxErrorCheck(
                'Unknown object: ' + obj
            )

        signature = tuple(
            arg_type for arg_type, _ in args
        )

        if signature not in self.methods.get(
            name, set()
        ):
            raise SyntaxErrorCheck(
                'No matching overload for '
                + name + str(signature)
            )

        self.calls.append((
            name,
            [value for _, value in args],
            signature
        ))


# Run the syntax checker
def check_program(source):
    return Checker(source).parse()
