"""List the W1/W2 server-side functions in the pinned Weblate source with line ranges and a complexity estimate.

    python scripts/source_inventory.py

For each function: file, first and last line, statements, decision points and an estimated cyclomatic complexity
V(G) = decisions + 1. Decisions counted: if/elif, conditional expression, for/while, except, `and`/`or`
(operands - 1), comprehension `if`, match case, assert. This is an estimate for planning only. Phase 03 compares
it with a hand-drawn CFG and SonarQube. Standard library only; reads upstream/weblate, never changes it.
"""

import ast
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'upstream', 'weblate', 'weblate')

# (ID, file, qualified name) -- the candidate functions on the W1/W2 call paths (see docs/test-basis.md section 5)
FUNCTIONS = [
    ('F01', 'api/views.py', 'UnitViewSet.perform_update'),
    ('F02', 'api/views.py', 'UnitViewSet._perform_unit_update'),
    ('F03', 'api/serializers.py', 'UnitWriteSerializer.to_internal_value'),
    ('F04', 'api/serializers.py', 'UnitWriteSerializer.validate_target'),
    ('F05', 'trans/views/edit.py', 'handle_translate'),
    ('F06', 'trans/views/edit.py', 'perform_translation'),
    ('F07', 'trans/forms.py', 'TranslationForm.__init__'),
    ('F08', 'trans/forms.py', 'TranslationForm.clean'),
    ('F09', 'trans/models/unit.py', 'Unit.translate'),
    ('F10', 'trans/models/unit.py', 'Unit.prepare_translation_update'),
    ('F11', 'trans/models/unit.py', 'Unit.validate_review_state'),
    ('F12', 'trans/models/unit.py', 'Unit.get_max_length'),
    ('F13', 'trans/validators.py', 'get_translation_text_max_length'),
    ('F14', 'trans/validators.py', 'validate_translation_text_length'),
    ('F15', 'trans/validators.py', 'validate_translation_text_change'),
    ('F16', 'trans/validators.py', 'validate_multivalue_size'),
    ('F17', 'auth/permissions.py', 'check_unit_review'),
    ('F18', 'auth/permissions.py', 'check_edit_approved'),
    ('F19', 'auth/permissions.py', 'check_can_edit'),
    ('F20', 'trans/models/translation.py', 'Translation.enable_review'),
    ('F21', 'checks/chars.py', 'MaxLengthCheck.check_target_params'),
    ('F22', 'trans/models/unit.py', 'Unit.save_backend'),
    ('F23', 'auth/permissions.py', 'check_direct_editing'),
    ('F24', 'auth/permissions.py', 'check_enforced_2fa'),
    ('F25', 'trans/models/unit.py', 'Unit.adjust_plurals'),
    ('F26', 'auth/permissions.py', 'check_permission'),
    ('F27', 'auth/permissions.py', 'get_glossary_permission_denial'),
]


class Decisions(ast.NodeVisitor):
    def __init__(self):
        self.n = 0

    def generic_visit(self, node):
        if isinstance(node, (ast.If, ast.IfExp, ast.For, ast.AsyncFor, ast.While, ast.ExceptHandler, ast.Assert, ast.match_case)):
            self.n += 1
        elif isinstance(node, ast.BoolOp):
            self.n += len(node.values) - 1
        elif isinstance(node, ast.comprehension):
            self.n += len(node.ifs)
        super().generic_visit(node)


def find(tree, qualname):
    parts = qualname.split('.')
    nodes = tree.body
    for i, part in enumerate(parts):
        match = [n for n in nodes if isinstance(n, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == part]
        if not match:
            return None
        if i == len(parts) - 1:
            return match[0]
        nodes = match[0].body
    return None


def main():
    print('| ID | File | Function | Lines | Statements | Decisions | V(G) estimate |')
    print('|---|---|---|---|---|---|---|')
    for fid, path, qual in FUNCTIONS:
        tree = ast.parse(open(os.path.join(ROOT, path), encoding='utf-8').read())
        node = find(tree, qual)
        if node is None:
            print(f'| {fid} | `{path}` | `{qual}` | NOT FOUND | | | |')
            continue
        first = min([d.lineno for d in node.decorator_list] + [node.lineno])
        v = Decisions()
        v.visit(node)
        stmts = sum(isinstance(n, ast.stmt) for n in ast.walk(node)) - 1
        print(f'| {fid} | `{path}` | `{qual}` | {first}-{node.end_lineno} | {stmts} | {v.n} | {v.n + 1} |')


if __name__ == '__main__':
    main()
