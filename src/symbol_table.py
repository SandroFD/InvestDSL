from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from ast_nodes import SourceLocation


@dataclass(frozen=True)
class InvestmentSymbol:
    name: str
    initial: Decimal
    monthly: Decimal
    annual_rate: Decimal
    years: int
    declared_at: SourceLocation


@dataclass(frozen=True)
class ScenarioSymbol:
    name: str
    rate: Decimal
    declared_at: SourceLocation


class SymbolTable:
    """Tabla de simbolos con espacios de nombres separados por categoria."""

    def __init__(self) -> None:
        self._investments: dict[str, InvestmentSymbol] = {}
        self._scenarios: dict[str, ScenarioSymbol] = {}

    @property
    def investments(self) -> dict[str, InvestmentSymbol]:
        return self._investments

    @property
    def scenarios(self) -> dict[str, ScenarioSymbol]:
        return self._scenarios

    def has_investment(self, name: str) -> bool:
        return name in self._investments

    def has_scenario(self, name: str) -> bool:
        return name in self._scenarios

    def get_investment(self, name: str) -> Optional[InvestmentSymbol]:
        return self._investments.get(name)

    def get_scenario(self, name: str) -> Optional[ScenarioSymbol]:
        return self._scenarios.get(name)

    def define_investment(self, symbol: InvestmentSymbol) -> bool:
        if symbol.name in self._investments:
            return False
        self._investments[symbol.name] = symbol
        return True

    def define_scenario(self, symbol: ScenarioSymbol) -> bool:
        if symbol.name in self._scenarios:
            return False
        self._scenarios[symbol.name] = symbol
        return True
