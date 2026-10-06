# Generated from ./grammar/InvestDSLParser.g4 by ANTLR 4.13.2
from antlr4 import *
if "." in __name__:
    from .InvestDSLParser import InvestDSLParser
else:
    from InvestDSLParser import InvestDSLParser

# This class defines a complete generic visitor for a parse tree produced by InvestDSLParser.

class InvestDSLParserVisitor(ParseTreeVisitor):

    # Visit a parse tree produced by InvestDSLParser#program.
    def visitProgram(self, ctx:InvestDSLParser.ProgramContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by InvestDSLParser#statement.
    def visitStatement(self, ctx:InvestDSLParser.StatementContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by InvestDSLParser#investmentDecl.
    def visitInvestmentDecl(self, ctx:InvestDSLParser.InvestmentDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by InvestDSLParser#scenarioDecl.
    def visitScenarioDecl(self, ctx:InvestDSLParser.ScenarioDeclContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by InvestDSLParser#simulateStmt.
    def visitSimulateStmt(self, ctx:InvestDSLParser.SimulateStmtContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by InvestDSLParser#compareStmt.
    def visitCompareStmt(self, ctx:InvestDSLParser.CompareStmtContext):
        return self.visitChildren(ctx)


    # Visit a parse tree produced by InvestDSLParser#number.
    def visitNumber(self, ctx:InvestDSLParser.NumberContext):
        return self.visitChildren(ctx)



del InvestDSLParser