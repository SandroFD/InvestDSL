from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional, Union


@dataclass(frozen=True)
class SourceLocation:
    """Ubicacion 1-based en el archivo fuente."""

    line: int
    column: int


@dataclass(frozen=True)
class InvestmentDecl:
    name: str
    initial: Decimal
    monthly: Decimal
    annual_rate: Decimal
    years: int
    loc: SourceLocation
    initial_loc: SourceLocation
    monthly_loc: SourceLocation
    annual_rate_loc: SourceLocation
    years_loc: SourceLocation


@dataclass(frozen=True)
class ScenarioDecl:
    name: str
    rate: Decimal
    loc: SourceLocation
    rate_loc: SourceLocation


@dataclass(frozen=True)
class SimulateStmt:
    investment_name: str
    scenario_name: Optional[str]
    loc: SourceLocation
    investment_loc: SourceLocation
    scenario_loc: Optional[SourceLocation]


@dataclass(frozen=True)
class CompareStmt:
    left_scenario: str
    right_scenario: str
    investment_name: str
    loc: SourceLocation
    left_scenario_loc: SourceLocation
    right_scenario_loc: SourceLocation
    investment_loc: SourceLocation


Statement = Union[InvestmentDecl, ScenarioDecl, SimulateStmt, CompareStmt]


@dataclass(frozen=True)
class Program:
    statements: tuple[Statement, ...]


def format_ast(program: Program) -> str:
    """Representacion legible del AST para inspeccion y depuracion."""
    lines = ["Program"]
    for stmt in program.statements:
        if isinstance(stmt, InvestmentDecl):
            lines.append(
                f"  InvestmentDecl(name={stmt.name!r}, "
                f"initial={stmt.initial}, monthly={stmt.monthly}, "
                f"annual_rate={stmt.annual_rate}%, years={stmt.years})"
            )
        elif isinstance(stmt, ScenarioDecl):
            lines.append(
                f"  ScenarioDecl(name={stmt.name!r}, rate={stmt.rate}%)"
            )
        elif isinstance(stmt, SimulateStmt):
            if stmt.scenario_name is not None:
                lines.append(
                    f"  SimulateStmt(investment={stmt.investment_name!r}, "
                    f"scenario={stmt.scenario_name!r})"
                )
            else:
                lines.append(
                    f"  SimulateStmt(investment={stmt.investment_name!r})"
                )
        elif isinstance(stmt, CompareStmt):
            lines.append(
                f"  CompareStmt(left_scenario={stmt.left_scenario!r}, "
                f"right_scenario={stmt.right_scenario!r}, "
                f"investment={stmt.investment_name!r})"
            )
    return "\n".join(lines)
