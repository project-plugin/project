"""Find literal setting references without executing Python source."""

import ast
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import dropwhile
import os
from pathlib import Path

from local import physical_path


@dataclass(frozen=True)
class Origin:
    kind: str
    section: str | None = None
    source: ast.AST | None = None
    possible: frozenset[ast.AST] = frozenset()


READ_ONLY = {"get", "keys", "items", "values", "copy", "__contains__", "__getitem__", "__iter__", "__len__"}
# A public string method on a possible leaf (e.g. view["data"]["key"].strip())
# cannot mutate a TOML dictionary, even if the view's depth is uncertain.
READ_ONLY.update(name for name in vars(str) if not name.startswith("_") and name not in vars(dict))
BUILTIN = {"open": Origin("open")}
TRACKED = {"shared", "config", "parameter", "config_section", "parameter_section"}


def literal(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    return None


def selection(node):
    if isinstance(node, ast.Subscript):
        return node.value, literal(node.slice)
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr == "get" and not node.keywords and 1 <= len(node.args) <= 2:
            if len(node.args) == 1 or simple_default(node.args[1]):
                return node.func.value, literal(node.args[0])
    return None, None


def simple_default(node):
    return isinstance(node, ast.Constant) or isinstance(node, ast.Dict) and not node.keys


def guarded_parameter(node, env):
    """Keep a possible section through x if isinstance(x, dict) else {}."""
    if not isinstance(node.body, ast.Name) or not isinstance(node.orelse, ast.Dict) or node.orelse.keys:
        return None
    test = node.test
    if not (isinstance(test, ast.Call) and isinstance(test.func, ast.Name)
            and test.func.id == "isinstance" and len(test.args) == 2 and not test.keywords):
        return None
    value, kind = test.args
    if not (isinstance(value, ast.Name) and value.id == node.body.id
            and isinstance(kind, ast.Name) and kind.id == "dict"):
        return None
    source = env.get(value.id)
    return source if source and source.kind == "parameter_section" else None


class Bindings(ast.NodeVisitor):
    """Assignments in one lexical scope, including names Python shadows before assignment."""

    def __init__(self, statements):
        self.names = Counter()
        for statement in statements:
            self.visit(statement)

    def visit_Name(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.names[node.id] += 1

    def visit_FunctionDef(self, node):
        self.names[node.name] += 1

    visit_AsyncFunctionDef = visit_FunctionDef
    visit_ClassDef = visit_FunctionDef

    def visit_Lambda(self, node):
        # The lambda body has its own locals. Defaults run in this scope.
        for default in [*node.args.defaults, *node.args.kw_defaults]:
            if default is not None:
                self.visit(default)

    def visit_Import(self, node):
        for alias in node.names:
            self.names[alias.asname or alias.name.split(".")[0]] += 1

    visit_ImportFrom = visit_Import

    def visit_ExceptHandler(self, node):
        if node.name:
            self.names[node.name] += 1
        self.generic_visit(node)

    def visit_MatchAs(self, node):
        self.visit_ExceptHandler(node)

    visit_MatchStar = visit_MatchAs

    def visit_MatchMapping(self, node):
        if node.rest:
            self.names[node.rest] += 1
        self.generic_visit(node)

    def visit_Global(self, node):
        self.names.update(node.names)

    visit_Nonlocal = visit_Global

    def visit_ListComp(self, node):
        for child in ast.walk(node):
            if isinstance(child, ast.NamedExpr):
                self.visit(child.target)

    visit_SetComp = visit_ListComp
    visit_DictComp = visit_ListComp
    visit_GeneratorExp = visit_ListComp


def external_bindings(body):
    # A nested scope can rebind a name even if the local assignment count is one.
    # Include declarations in sibling closures and methods, regardless of call order.
    return {name for statement in body for node in ast.walk(statement)
            if isinstance(node, (ast.Global, ast.Nonlocal)) for name in node.names}


class Analyzer(ast.NodeVisitor):
    def __init__(self, root, config, budget):
        self.root = root
        self.config = config
        self.budget = budget
        self.env = BUILTIN.copy()
        self.function = None
        self.class_outer = None
        self.pending = []
        self.references = set()
        self.captured_sources = set()
        self.unstable_sources = set()
        self.history = defaultdict(set)
        self.external = set()
        self.outer_envs = []

    def visit(self, node):
        self.budget.remaining()
        return super().visit(node)

    def origin(self, node):
        if isinstance(node, ast.Name):
            return None if node.id in self.external else self.env.get(node.id)
        if isinstance(node, ast.IfExp):
            return guarded_parameter(node, self.env)
        value, key = selection(node)
        if isinstance(value, ast.Name) and key is not None:
            base = self.origin(value)
            if base and base.possible:
                return base
            if base and base.kind in ("config", "parameter"):
                return Origin(f"{base.kind}_section", key, base.source)
        if isinstance(node, ast.Call):
            return self.call_origin(node) or self.shared_origin(node)
        return self.shared_origin(node)

    def shared_origin(self, node):
        # Copies and views may expose mutable sections. Follow these only for
        # writes, never as proof that a read came from the original mapping.
        if isinstance(node, ast.Subscript):
            return self.shared_child(self.origin(node.value))
        if not isinstance(node, ast.Call):
            return None
        if isinstance(node.func, ast.Attribute) and node.func.attr in (
            "copy", "items", "values", "__getitem__", "get"
        ):
            return self.shared_child(self.origin(node.func.value))
        if isinstance(node.func, ast.Name) and node.func.id in (
            "dict", "list", "tuple", "next", "iter", "enumerate", "reversed", "sorted"
        ) and node.args:
            return self.shared(self.origin(node.args[0]))
        return None

    def shared_child(self, origin):
        # A two-part key selects the value. Operating on that value does not
        # replace the section in its parent dictionary.
        if origin and origin.kind in ("config_section", "parameter_section"):
            return None
        return self.shared(origin)

    @staticmethod
    def shared(origin):
        if origin and origin.kind in TRACKED:
            return Origin("shared", source=origin.source)
        if origin and origin.possible:
            return origin
        return None

    def iteration_origin(self, iterable):
        origin = self.origin(iterable)
        if origin and (origin.kind == "shared" or origin.possible):
            return origin
        return None

    def call_origin(self, node):
        if self.opens_config(node):
            return Origin("file")
        if not isinstance(node.func, ast.Attribute) or node.keywords or len(node.args) != 1:
            return None
        if (node.func.attr == "load" and self.origin(node.func.value) == Origin("tomllib")
                and self.origin(node.args[0]) == Origin("file")):
            return Origin("config", source=node)
        return None

    def record(self, node):
        base, key = selection(node)
        if key is None:
            return
        origin = self.origin(base)
        if origin and origin.kind in ("config_section", "parameter_section"):
            row = (origin.section, key, node.lineno, self.function, origin.kind == "parameter_section")
            self.references.add((origin.source, row))

    def visit_Call(self, node):
        self.generic_visit(node)
        self.record(node)
        if isinstance(node.func, ast.Attribute) and node.func.attr not in READ_ONLY:
            self.invalidate_object(node.func.value)

    def visit_Subscript(self, node):
        self.generic_visit(node)
        if isinstance(node.ctx, ast.Load):
            self.record(node)

    def invalidate_object(self, node):
        origin = self.origin(node)
        if origin and origin.possible:
            self.unstable_sources.update(origin.possible)
        if origin and origin.kind in TRACKED:
            # A deferred body may mutate a captured dictionary before a read
            # already visited in the enclosing scope or a sibling closure.
            if origin.source in self.captured_sources:
                self.unstable_sources.add(origin.source)
            # Class bodies and comprehension targets have their own names,
            # but an assignment through a shared object also affects its aliases.
            for env in [self.env, *self.outer_envs]:
                for key, value in list(env.items()):
                    if value.source is origin.source:
                        del env[key]

    def unpack_origin(self, value):
        if value and value.kind == "iteration":
            return value
        return self.shared(value)

    def set_target(self, target, value=None):
        if isinstance(target, ast.Name):
            self.env.pop(target.id, None)
            if value:
                self.env[target.id] = value
                self.remember(target.id, value)
        elif isinstance(target, ast.Starred):
            self.set_target(target.value, self.unpack_origin(value))
        elif isinstance(target, (ast.List, ast.Tuple)):
            for item in target.elts:
                self.set_target(item, self.unpack_origin(value))
        elif isinstance(target, (ast.Subscript, ast.Attribute)):
            self.invalidate_object(target.value)

    def assign(self, targets, value):
        origin = None
        if value is not None:
            self.visit(value)
            origin = self.origin(value)
        for target in targets:
            self.visit(target)
            self.set_target(target, origin)

    def visit_Assign(self, node):
        self.assign(node.targets, node.value)

    def visit_AnnAssign(self, node):
        self.visit(node.annotation)
        if node.value is not None:
            self.assign([node.target], node.value)

    def visit_AugAssign(self, node):
        self.visit(node.value)
        self.invalidate_object(node.target)
        self.assign([node.target], None)

    def visit_Delete(self, node):
        self.assign(node.targets, None)

    def visit_NamedExpr(self, node):
        self.assign([node.target], node.value)

    def visit_Import(self, node):
        for alias in node.names:
            name = alias.asname or alias.name.split(".")[0]
            self.env.pop(name, None)
            if alias.name == "tomllib":
                self.env[name] = Origin("tomllib")
            elif alias.name == "pathlib":
                self.env[name] = Origin("pathlib")

    def visit_ImportFrom(self, node):
        origins = {("builtins", "open"): "open", ("pathlib", "Path"): "path"}
        for alias in node.names:
            name = alias.asname or alias.name
            if name == "*":
                self.env.clear()
            else:
                self.env.pop(name, None)
            kind = origins.get((node.module, alias.name))
            if kind and not node.level:
                self.env[name] = Origin(kind)

    def is_path_constructor(self, node):
        return self.origin(node) == Origin("path") or (
            isinstance(node, ast.Attribute) and node.attr == "Path"
            and self.origin(node.value) == Origin("pathlib")
        )

    def explicit_path(self, node):
        if isinstance(node, ast.Call) and self.is_path_constructor(node.func):
            if len(node.args) == 1 and not node.keywords:
                return literal(node.args[0])
        return literal(node)

    def opens_config(self, node):
        if not isinstance(node, ast.Call):
            return False
        if self.origin(node.func) == Origin("open") and node.args:
            path, args = self.explicit_path(node.args[0]), node.args[1:]
        elif isinstance(node.func, ast.Attribute) and node.func.attr == "open":
            if not isinstance(node.func.value, ast.Call):
                return False
            path, args = self.explicit_path(node.func.value), node.args
        else:
            return False
        return binary_mode(args, node.keywords) and self.matches_config(path)

    def matches_config(self, path):
        if not path or "\0" in path:
            return False
        if ".." in dropwhile(lambda part: part == "..", Path(path).parts):
            return False
        return physical_path(Path(os.path.normpath(self.root / path))) == self.config

    def visit_With(self, node):
        handles = []
        for item in node.items:
            self.visit(item.context_expr)
            target = item.optional_vars
            if target is not None:
                value = Origin("file") if self.opens_config(item.context_expr) else None
                self.set_target(target, value)
                if value:
                    handles.append(value)
        for statement in node.body:
            self.visit(statement)
        self.env = {name: value for name, value in self.env.items()
                    if all(value is not handle for handle in handles)}

    visit_AsyncWith = visit_With

    def visit_FunctionDef(self, node):
        for expression in [*node.decorator_list, *node.args.defaults, *node.args.kw_defaults]:
            if expression is not None:
                self.visit(expression)
        self.env.pop(node.name, None)
        self.pending.append((node.body, node.args, node.name, None))

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_ClassDef(self, node):
        for expression in [*node.bases, *node.decorator_list, *node.keywords]:
            self.visit(expression)
        # A method closes over the enclosing function/module, never its class namespace.
        # Defer its body to the same binding check as a sibling function.
        outer, enclosing = self.env, self.class_outer
        self.outer_envs.append(outer)
        if enclosing is None:
            self.class_outer = outer
        self.env = self.class_outer.copy()
        for statement in node.body:
            self.visit(statement)
        self.outer_envs.pop()
        self.env, self.class_outer = outer, enclosing
        self.env.pop(node.name, None)

    def visit_Lambda(self, node):
        for expression in [*node.args.defaults, *node.args.kw_defaults]:
            if expression is not None:
                self.visit(expression)
        # Like def, a lambda reads closure cells at call time. Remember which
        # names were visible here so a comprehension target cannot reappear
        # as an outer setting after the comprehension scope has been restored.
        captured = self.env if self.class_outer is None else self.class_outer
        self.pending.append(([node.body], node.args, self.function, captured.copy()))

    def function_env(self, arguments, body, outer):
        names = Bindings(body).names
        env = {name: value for name, value in outer.items() if name not in names}
        for argument in [*arguments.posonlyargs, *arguments.args, *arguments.kwonlyargs]:
            env[argument.arg] = Origin("parameter", source=argument)
        for argument in (arguments.vararg, arguments.kwarg):
            if argument:
                env.pop(argument.arg, None)
        return env

    def remember(self, name, origin):
        if origin.kind in TRACKED:
            self.history[name].add(origin.source)
        if origin.possible:
            self.history[name].update(origin.possible)

    def deferred_env(self, visible, captured):
        # A later rebind prevents positive evidence from that name. Keep
        # previous sources for invalidation only, since an earlier call could
        # have changed any one of them through the cell or an alias.
        closure = {key: value for key, value in visible.items()
                   if captured is None or captured.get(key) == value}
        if captured is not None:
            for key, value in captured.items():
                if value.kind == "iteration":
                    closure[key] = value
        for key, sources in self.history.items():
            if key not in closure:
                closure[key] = Origin("uncertain", possible=frozenset(sources))
        return closure

    def scope(self, body, env, function):
        saved = self.env, self.function, self.pending, self.external
        previous_history, self.history = self.history, defaultdict(set)
        for key, origin in env.items():
            self.remember(key, origin)
        self.external = external_bindings(body)
        self.env, self.function, self.pending = env, function, []
        for statement in body:
            self.visit(statement)
        counts = Bindings(body).names
        visible = {
            name: origin for name, origin in self.env.items()
            if name not in self.external and counts[name] < 2 and origin.kind != "file"
        }
        for statements, arguments, name, captured in self.pending:
            closure = self.deferred_env(visible, captured)
            captured_sources = self.captured_sources
            self.captured_sources = {value.source for value in closure.values() if value.kind in TRACKED}
            if arguments is not None:
                closure = self.function_env(arguments, statements, closure)
            self.scope(statements, closure, name)
            self.captured_sources = captured_sources
        self.history = previous_history
        self.env, self.function, self.pending, self.external = saved

    def visit_If(self, node):
        self.visit(node.test)
        original = self.env.copy()
        for statement in node.body:
            self.visit(statement)
        positive = self.env
        self.env = original
        for statement in node.orelse:
            self.visit(statement)
        self.env = {key: value for key, value in self.env.items() if positive.get(key) == value}

    def visit_IfExp(self, node):
        self.visit_If(ast.If(test=node.test, body=[node.body], orelse=[node.orelse]))

    def visit_comprehension_expr(self, node):
        # Only the leftmost iterable runs in the enclosing scope. All iteration
        # variables are local throughout the rest, even before their first store.
        first, *rest = node.generators
        self.visit(first.iter)
        outer, enclosing = self.env, self.class_outer
        self.outer_envs.append(outer)
        self.env = (outer if enclosing is None else enclosing).copy()
        self.class_outer = None
        for generator in node.generators:
            # Only a comprehension has its own iteration scope. A normal
            # for-loop shares the surrounding cells with later assignments.
            iteration = self.iteration_origin(generator.iter) or Origin("iteration")
            self.set_target(generator.target, iteration)
        expressions = list(first.ifs)
        for generator in rest:
            expressions.extend([generator.iter, *generator.ifs])
        if isinstance(node, ast.DictComp):
            expressions.extend([node.key, node.value])
        else:
            expressions.append(node.elt)

        if isinstance(node, ast.GeneratorExp):
            # Share the deferred binding check used by lambdas. Only names
            # still bound to the same source at scope exit can supply evidence.
            self.pending.append((expressions, None, self.function, self.env))
        else:
            for expr in expressions:
                self.visit(expr)
        self.outer_envs.pop()
        self.env, self.class_outer = outer, enclosing
        for name in Bindings([node]).names:
            self.env.pop(name, None)

    visit_ListComp = visit_comprehension_expr
    visit_SetComp = visit_comprehension_expr
    visit_DictComp = visit_comprehension_expr
    visit_GeneratorExp = visit_comprehension_expr

    def visit_uncertain_block(self, node, skip=(), iteration=None):
        visible = {key: value for key, value in self.env.items() if key not in Bindings([node]).names}
        self.env = visible.copy()
        # Analyze each arm in isolation. Assignments in loops, handlers and match arms
        # are not carried into other arms or past the compound statement.
        for field, children in ast.iter_fields(node):
            if field in skip:
                continue
            self.env = visible.copy()
            if field == "body" and iteration:
                self.set_target(node.target, iteration)
            for child in children if isinstance(children, list) else [children]:
                if isinstance(child, ast.AST):
                    self.visit(child)
            visible = {key: value for key, value in visible.items() if key in self.env}
        self.env = visible

    def visit_For(self, node):
        self.visit(node.iter)
        iteration = self.iteration_origin(node.iter)
        self.visit(node.target)
        self.set_target(node.target)
        self.visit_uncertain_block(node, skip=("iter", "target"), iteration=iteration)

    visit_AsyncFor = visit_For
    visit_While = visit_uncertain_block
    visit_Try = visit_uncertain_block
    visit_TryStar = visit_uncertain_block
    visit_Match = visit_uncertain_block

    def visit_ExceptHandler(self, node):
        if node.name:
            self.env.pop(node.name, None)
        self.generic_visit(node)


def binary_mode(args, keywords):
    if not keywords:
        return len(args) == 1 and literal(args[0]) == "rb"
    return not args and len(keywords) == 1 and keywords[0].arg == "mode" and (
        literal(keywords[0].value) == "rb"
    )


def references(source, root, config, budget):
    tree = ast.parse(source)
    analyzer = Analyzer(root, config, budget)
    analyzer.scope(tree.body, BUILTIN.copy(), None)
    # 분석 도중 재할당 등으로 출처가 불확실해지면 앞에서 수집한 참조도 결과에서 뺀다.
    stable = {row for source, row in analyzer.references if source not in analyzer.unstable_sources}
    return sorted(stable, key=lambda row: (row[2], row[:2], row[3] or "", row[4]))
