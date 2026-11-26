"""Small dependency-free KiCad S-expression reader/writer for project tooling."""
import json
import re


class Atom(str):
    pass


def parse(text):
    tokens = re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', text)
    stack = []
    root = None
    for token in tokens:
        if token == '(':
            node = []
            if stack:
                stack[-1].append(node)
            else:
                if root is not None:
                    raise ValueError('Multiple roots')
                root = node
            stack.append(node)
        elif token == ')':
            if not stack:
                raise ValueError('Unbalanced close')
            stack.pop()
        else:
            if not stack:
                raise ValueError('Atom outside root')
            stack[-1].append(json.loads(token, strict=False) if token.startswith('"') else Atom(token))
    if stack:
        raise ValueError('Unclosed expression')
    return root


def children(node, tag):
    return [x for x in node if isinstance(x, list) and x and x[0] == tag]


def child(node, tag, default=None):
    return next(iter(children(node, tag)), default)


def dumps(node, level=0):
    if not isinstance(node, list):
        return str(node) if isinstance(node, Atom) else json.dumps(str(node), ensure_ascii=False)
    if not any(isinstance(x, list) for x in node):
        return '('+' '.join(dumps(x) for x in node)+')'
    result = '('+dumps(node[0])
    for x in node[1:]:
        result += ('\n'+'  '*(level+1) if isinstance(x, list) else ' ')+dumps(x, level+1)
    return result+')'


def a(value):
    return Atom(str(value))


def expr(tag, *values):
    return [a(tag), *values]
