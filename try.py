import ast

content = '''name = "I am Yuta."
birthplace = (
    "I was born in "
    "Fujisawa."
)
prin
tf("d")

a = (1 +
1
)
'''

tree = ast.parse(content)

for node in tree.body:
    print(type(node), node.lineno, node.end_lineno)
