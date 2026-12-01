from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Union

from ast_nodes import (
    CompareStmt,
    InvestmentDecl,
    Program,
    ScenarioDecl,
    SimulateStmt,
    SourceLocation,
)
from symbol_table import InvestmentSymbol, ScenarioSymbol, SymbolTable

ExecutableStmt = Union[SimulateStmt, CompareStmt]
MAX_YEARS = 1000


@dataclass(frozen=True)
class SemanticError:
    code: str
    loc: SourceLocation
    message: str

    def format(self) -> str:
        return (
            f"Linea {self.loc.line}, columna {self.loc.column}: "
            f"[{self.code}] {self.message}"
        )


@dataclass(frozen=True)
class SemanticResult:
    symbols: SymbolTable
    operations: tuple[ExecutableStmt, ...]
    errors: tuple[SemanticError, ...]

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0


class SemanticAnalyzer:
    """Analizador semantico sobre el AST de InvestDSL.

    Reglas verificadas:
      SEM01: Declaracion duplicada de inversion.
      SEM02: Declaracion duplicada de escenario.
      SEM03: Referencia a inversion no declarada.
      SEM04: Referencia a escenario no declarado.
      SEM05: Incompatibilidad de categoria (tipo de simbolo).
      SEM06: Monto financiero negativo (initial o monthly < 0).
      SEM07: Tasa de rendimiento negativa (annual_rate o rate < 0%).
      SEM08: Duracion no positiva (years <= 0).
      SEM09: Comparacion de un escenario consigo mismo.
    """

    def analyze(self, program: Program) -> SemanticResult:
        symbols = SymbolTable()
        operations: list[ExecutableStmt] = []
        errors: list[SemanticError] = []

        for stmt in program.statements:
            if isinstance(stmt, InvestmentDecl):
                self._check_investment_decl(stmt, symbols, errors)
            elif isinstance(stmt, ScenarioDecl):
                self._check_scenario_decl(stmt, symbols, errors)
            elif isinstance(stmt, SimulateStmt):
                self._check_simulate_stmt(stmt, symbols, errors)
                operations.append(stmt)
            elif isinstance(stmt, CompareStmt):
                self._check_compare_stmt(stmt, symbols, errors)
                operations.append(stmt)

        return SemanticResult(
            symbols=symbols,
            operations=tuple(operations),
            errors=tuple(errors),
        )

    def _add_error(
        self,
        errors: list[SemanticError],
        code: str,
        loc: SourceLocation,
        message: str,
    ) -> None:
        errors.append(SemanticError(code=code, loc=loc, message=message))

    def _check_non_negative_amount(
        self,
        value: Decimal,
        loc: SourceLocation,
        param: str,
        errors: list[SemanticError],
    ) -> None:
        if value < 0:
            self._add_error(
                errors,
                "SEM06",
                loc,
                f"El parametro '{param}' no puede ser negativo.",
            )

    def _check_non_negative_rate(
        self,
        value: Decimal,
        loc: SourceLocation,
        param: str,
        errors: list[SemanticError],
    ) -> None:
        if value < 0:
            self._add_error(
                errors,
                "SEM07",
                loc,
                f"El parametro '{param}' no puede ser negativo.",
            )

    def _check_investment_ref(
        self,
        name: str,
        loc: SourceLocation,
        symbols: SymbolTable,
        errors: list[SemanticError],
    ) -> None:
        if symbols.has_investment(name):
            return
        if symbols.has_scenario(name):
            self._add_error(
                errors,
                "SEM05",
                loc,
                f"'{name}' es un escenario, pero se esperaba una inversion.",
            )
            return
        self._add_error(
            errors,
            "SEM03",
            loc,
            f"La inversion '{name}' no esta declarada.",
        )

    def _check_scenario_ref(
        self,
        name: str,
        loc: SourceLocation,
        symbols: SymbolTable,
        errors: list[SemanticError],
    ) -> None:
        if symbols.has_scenario(name):
            return
        if symbols.has_investment(name):
            self._add_error(
                errors,
                "SEM05",
                loc,
                f"'{name}' es una inversion, pero se esperaba un escenario.",
            )
            return
        self._add_error(
            errors,
            "SEM04",
            loc,
            f"El escenario '{name}' no esta declarado.",
        )

    def _check_investment_decl(
        self,
        stmt: InvestmentDecl,
        symbols: SymbolTable,
        errors: list[SemanticError],
    ) -> None:
        self._check_non_negative_amount(
            stmt.initial, stmt.initial_loc, "initial", errors
        )
        self._check_non_negative_amount(
            stmt.monthly, stmt.monthly_loc, "monthly", errors
        )
        self._check_non_negative_rate(
            stmt.annual_rate, stmt.annual_rate_loc, "annual_rate", errors
        )

        if stmt.years <= 0:
            self._add_error(
                errors,
                "SEM08",
                stmt.years_loc,
                "El parametro 'years' debe ser mayor que 0.",
            )
        elif stmt.years > MAX_YEARS:
            self._add_error(
                errors,
                "SEM08",
                stmt.years_loc,
                f"El parametro 'years' no puede exceder {MAX_YEARS} anios.",
            )

        symbol = InvestmentSymbol(
            name=stmt.name,
            initial=stmt.initial,
            monthly=stmt.monthly,
            annual_rate=stmt.annual_rate,
            years=stmt.years,
            declared_at=stmt.loc,
        )
        if not symbols.define_investment(symbol):
            self._add_error(
                errors,
                "SEM01",
                stmt.loc,
                f"La inversion '{stmt.name}' ya esta declarada.",
            )

    def _check_scenario_decl(
        self,
        stmt: ScenarioDecl,
        symbols: SymbolTable,
        errors: list[SemanticError],
    ) -> None:
        self._check_non_negative_rate(
            stmt.rate, stmt.rate_loc, "rate", errors
        )

        symbol = ScenarioSymbol(
            name=stmt.name,
            rate=stmt.rate,
            declared_at=stmt.loc,
        )
        if not symbols.define_scenario(symbol):
            self._add_error(
                errors,
                "SEM02",
                stmt.loc,
                f"El escenario '{stmt.name}' ya esta declarado.",
            )

    def _check_simulate_stmt(
        self,
        stmt: SimulateStmt,
        symbols: SymbolTable,
        errors: list[SemanticError],
    ) -> None:
        self._check_investment_ref(
            stmt.investment_name, stmt.investment_loc, symbols, errors
        )
        if stmt.scenario_name is not None and stmt.scenario_loc is not None:
            self._check_scenario_ref(
                stmt.scenario_name, stmt.scenario_loc, symbols, errors
            )

    def _check_compare_stmt(
        self,
        stmt: CompareStmt,
        symbols: SymbolTable,
        errors: list[SemanticError],
    ) -> None:
        self._check_scenario_ref(
            stmt.left_scenario, stmt.left_scenario_loc, symbols, errors
        )
        self._check_scenario_ref(
            stmt.right_scenario, stmt.right_scenario_loc, symbols, errors
        )
        self._check_investment_ref(
            stmt.investment_name, stmt.investment_loc, symbols, errors
        )

        if stmt.left_scenario == stmt.right_scenario:
            self._add_error(
                errors,
                "SEM09",
                stmt.right_scenario_loc,
                "La comparacion debe utilizar dos escenarios diferentes.",
            )
