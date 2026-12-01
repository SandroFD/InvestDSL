from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from antlr4 import CommonTokenStream, FileStream, InputStream

from ast_builder import ASTBuilder
from ast_nodes import Program
from diagnostics import ErrorCollector
from generated.InvestDSLLexer import InvestDSLLexer
from generated.InvestDSLParser import InvestDSLParser
from semantic_analyzer import SemanticAnalyzer, SemanticResult


@dataclass(frozen=True)
class FrontendResult:
    stage: str
    lexical_errors: tuple[str, ...] = ()
    syntax_errors: tuple[str, ...] = ()
    program: Optional[Program] = None
    semantic: Optional[SemanticResult] = None

    @property
    def ok(self) -> bool:
        return (
            not self.lexical_errors
            and not self.syntax_errors
            and self.semantic is not None
            and self.semantic.is_valid
        )


def _analyze_stream(stream) -> FrontendResult:
    lexer = InvestDSLLexer(stream)
    lexical_errors = ErrorCollector()
    lexer.removeErrorListeners()
    lexer.addErrorListener(lexical_errors)

    tokens = CommonTokenStream(lexer)
    tokens.fill()

    if lexical_errors.errors:
        return FrontendResult(
            stage="lexico",
            lexical_errors=tuple(lexical_errors.errors),
        )

    parser = InvestDSLParser(tokens)
    syntax_errors = ErrorCollector()
    parser.removeErrorListeners()
    parser.addErrorListener(syntax_errors)

    parse_tree = parser.program()

    if syntax_errors.errors:
        return FrontendResult(
            stage="sintactico",
            syntax_errors=tuple(syntax_errors.errors),
        )

    ast_program = ASTBuilder().visit(parse_tree)
    semantic_result = SemanticAnalyzer().analyze(ast_program)

    if not semantic_result.is_valid:
        return FrontendResult(
            stage="semantico",
            program=ast_program,
            semantic=semantic_result,
        )

    return FrontendResult(
        stage="ok",
        program=ast_program,
        semantic=semantic_result,
    )


def analyze_file(path: str) -> FrontendResult:
    stream = FileStream(path, encoding="utf-8")
    return _analyze_stream(stream)


def analyze_source(source: str) -> FrontendResult:
    stream = InputStream(source)
    return _analyze_stream(stream)
