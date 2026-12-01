from __future__ import annotations

from decimal import Decimal

from ast_nodes import (
    CompareStmt,
    InvestmentDecl,
    Program,
    ScenarioDecl,
    SimulateStmt,
    SourceLocation,
    Statement,
)
from generated.InvestDSLParserVisitor import InvestDSLParserVisitor


def _loc_from_token(token) -> SourceLocation:
    return SourceLocation(line=token.line, column=token.column + 1)


class ASTBuilder(InvestDSLParserVisitor):
    """Convierte el arbol de analisis de ANTLR4 en un AST de InvestDSL."""

    def visitProgram(self, ctx) -> Program:
        statements: list[Statement] = []
        for stmt_ctx in ctx.statement():
            statements.append(self.visit(stmt_ctx))
        return Program(statements=tuple(statements))

    def visitStatement(self, ctx) -> Statement:
        if ctx.investmentDecl() is not None:
            return self.visit(ctx.investmentDecl())
        if ctx.scenarioDecl() is not None:
            return self.visit(ctx.scenarioDecl())
        if ctx.simulateStmt() is not None:
            return self.visit(ctx.simulateStmt())
        return self.visit(ctx.compareStmt())

    def visitInvestmentDecl(self, ctx) -> InvestmentDecl:
        name_node = ctx.ID()
        initial_ctx = ctx.number(0)
        monthly_ctx = ctx.number(1)
        rate_node = ctx.PERCENTAGE()
        years_node = ctx.INTEGER()

        return InvestmentDecl(
            name=name_node.getText(),
            initial=Decimal(initial_ctx.getText()),
            monthly=Decimal(monthly_ctx.getText()),
            annual_rate=Decimal(rate_node.getText()[:-1]),
            years=int(years_node.getText()),
            loc=_loc_from_token(name_node.symbol),
            initial_loc=_loc_from_token(initial_ctx.start),
            monthly_loc=_loc_from_token(monthly_ctx.start),
            annual_rate_loc=_loc_from_token(rate_node.symbol),
            years_loc=_loc_from_token(years_node.symbol),
        )

    def visitScenarioDecl(self, ctx) -> ScenarioDecl:
        name_node = ctx.ID()
        rate_node = ctx.PERCENTAGE()

        return ScenarioDecl(
            name=name_node.getText(),
            rate=Decimal(rate_node.getText()[:-1]),
            loc=_loc_from_token(name_node.symbol),
            rate_loc=_loc_from_token(rate_node.symbol),
        )

    def visitSimulateStmt(self, ctx) -> SimulateStmt:
        investment_node = ctx.ID(0)
        scenario_name = None
        scenario_loc = None

        if ctx.USING() is not None:
            scenario_node = ctx.ID(1)
            scenario_name = scenario_node.getText()
            scenario_loc = _loc_from_token(scenario_node.symbol)

        return SimulateStmt(
            investment_name=investment_node.getText(),
            scenario_name=scenario_name,
            loc=_loc_from_token(ctx.SIMULATE().symbol),
            investment_loc=_loc_from_token(investment_node.symbol),
            scenario_loc=scenario_loc,
        )

    def visitCompareStmt(self, ctx) -> CompareStmt:
        left_node = ctx.ID(0)
        right_node = ctx.ID(1)
        investment_node = ctx.ID(2)

        return CompareStmt(
            left_scenario=left_node.getText(),
            right_scenario=right_node.getText(),
            investment_name=investment_node.getText(),
            loc=_loc_from_token(ctx.COMPARE().symbol),
            left_scenario_loc=_loc_from_token(left_node.symbol),
            right_scenario_loc=_loc_from_token(right_node.symbol),
            investment_loc=_loc_from_token(investment_node.symbol),
        )
