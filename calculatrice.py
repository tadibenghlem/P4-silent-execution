"""Calcul sûr : on analyse l'expression au lieu d'utiliser eval()."""
import ast
import operator

OPERATIONS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
}


def calculer(expression):
    """Évalue +, -, *, / et les parenthèses. Lève ValueError sinon."""
    def evaluer(noeud):
        if isinstance(noeud, ast.Constant) and type(noeud.value) in (int, float):
            return noeud.value
        if isinstance(noeud, ast.BinOp) and type(noeud.op) in OPERATIONS:
            return OPERATIONS[type(noeud.op)](evaluer(noeud.left), evaluer(noeud.right))
        if isinstance(noeud, ast.UnaryOp) and isinstance(noeud.op, ast.USub):
            return -evaluer(noeud.operand)
        raise ValueError("Expression non autorisée")

    try:
        return evaluer(ast.parse(expression, mode="eval").body)
    except (SyntaxError, ZeroDivisionError, OverflowError, RecursionError) as erreur:
        raise ValueError("Calcul impossible") from erreur
