import re
from typing import Any, Dict, List, Optional, Tuple

TOKEN = re.compile(
    r"""\s*(?:(?P<punct>[{}()\[\]:$!=])|(?P<string>"(?:[^"\\]|\\.)*")|(?P<number>-?\d+(?:\.\d+)?)|(?P<name>[_A-Za-z][_0-9A-Za-z]*)|(?P<comma>,)|(?P<comment>\#[^\n]*))"""
)


class QueryError(Exception):
    pass


def tokenize(document: str) -> List[Tuple[str, str]]:
    tokens: List[Tuple[str, str]] = []
    position = 0
    length = len(document)
    while position < length:
        match = TOKEN.match(document, position)
        if not match:
            if document[position].isspace():
                position += 1
                continue
            raise QueryError("Unexpected character at position " + str(position))
        position = match.end()
        kind = match.lastgroup
        value = match.group(kind)
        if kind in {"comma", "comment"}:
            continue
        tokens.append((kind, value))
    return tokens


class Parser:
    def __init__(self, tokens: List[Tuple[str, str]]) -> None:
        self.tokens = tokens
        self.index = 0

    def peek(self) -> Optional[Tuple[str, str]]:
        return self.tokens[self.index] if self.index < len(self.tokens) else None

    def take(self) -> Tuple[str, str]:
        if self.index >= len(self.tokens):
            raise QueryError("The document ended too early.")
        token = self.tokens[self.index]
        self.index += 1
        return token

    def expect(self, value: str) -> None:
        kind, found = self.take()
        if found != value:
            raise QueryError("Expected " + value + " but found " + found)

    def parse_document(self) -> Tuple[str, List[Dict[str, Any]]]:
        operation = "query"
        token = self.peek()
        if token and token[0] == "name" and token[1] in {"query", "mutation"}:
            operation = self.take()[1]
            nxt = self.peek()
            if nxt and nxt[0] == "name":
                self.take()
            nxt = self.peek()
            if nxt and nxt[1] == "(":
                self.skip_group("(", ")")
        selections = self.parse_selection_set()
        return operation, selections

    def skip_group(self, open_token: str, close_token: str) -> None:
        self.expect(open_token)
        depth = 1
        while depth > 0:
            kind, value = self.take()
            if value == open_token:
                depth += 1
            elif value == close_token:
                depth -= 1

    def parse_selection_set(self) -> List[Dict[str, Any]]:
        self.expect("{")
        fields: List[Dict[str, Any]] = []
        while True:
            token = self.peek()
            if token is None:
                raise QueryError("A selection set was never closed.")
            if token[1] == "}":
                self.take()
                break
            fields.append(self.parse_field())
        if not fields:
            raise QueryError("A selection set must ask for at least one field.")
        return fields

    def parse_field(self) -> Dict[str, Any]:
        kind, name = self.take()
        if kind != "name":
            raise QueryError("Expected a field name but found " + name)
        alias = name
        token = self.peek()
        if token and token[1] == ":":
            self.take()
            kind, name = self.take()
        arguments: Dict[str, Any] = {}
        token = self.peek()
        if token and token[1] == "(":
            arguments = self.parse_arguments()
        selections: List[Dict[str, Any]] = []
        token = self.peek()
        if token and token[1] == "{":
            selections = self.parse_selection_set()
        return {"name": name, "alias": alias, "arguments": arguments, "selections": selections}

    def parse_arguments(self) -> Dict[str, Any]:
        self.expect("(")
        arguments: Dict[str, Any] = {}
        while True:
            token = self.peek()
            if token is None:
                raise QueryError("An argument list was never closed.")
            if token[1] == ")":
                self.take()
                break
            kind, key = self.take()
            self.expect(":")
            arguments[key] = self.parse_value()
        return arguments

    def parse_value(self) -> Any:
        kind, value = self.take()
        if kind == "string":
            return value[1:-1].replace('\\"', '"')
        if kind == "number":
            return float(value) if "." in value else int(value)
        if value == "$":
            kind, name = self.take()
            return {"variable": name}
        if kind == "name":
            if value == "true":
                return True
            if value == "false":
                return False
            if value == "null":
                return None
            return value
        if value == "[":
            items: List[Any] = []
            while True:
                token = self.peek()
                if token is None:
                    raise QueryError("A list value was never closed.")
                if token[1] == "]":
                    self.take()
                    break
                items.append(self.parse_value())
            return items
        raise QueryError("Unsupported argument value " + value)


def resolve_arguments(arguments: Dict[str, Any], variables: Dict[str, Any]) -> Dict[str, Any]:
    resolved: Dict[str, Any] = {}
    for key, value in arguments.items():
        if isinstance(value, dict) and "variable" in value:
            name = value["variable"]
            if name not in variables:
                raise QueryError("Variable " + name + " was never supplied.")
            resolved[key] = variables[name]
        else:
            resolved[key] = value
    return resolved


def shape(source: Any, selections: List[Dict[str, Any]]) -> Any:
    if source is None:
        return None
    if isinstance(source, list):
        return [shape(item, selections) for item in source]
    if not selections:
        return source
    result: Dict[str, Any] = {}
    for field in selections:
        name = field["name"]
        if name == "__typename":
            result[field["alias"]] = source.get("__typename", "Object")
            continue
        if name not in source:
            raise QueryError("The type has no field named " + name)
        result[field["alias"]] = shape(source[name], field["selections"])
    return result


def parse(document: str) -> Tuple[str, List[Dict[str, Any]]]:
    return Parser(tokenize(document)).parse_document()
