import ast


def parse_python_symbols(source: str) -> dict:
    tree = ast.parse(source)
    return {
        "classes": [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)],
        "functions": [node.name for node in ast.walk(tree) if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))],
    }
