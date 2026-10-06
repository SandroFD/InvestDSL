# Generated from ./grammar/InvestDSLParser.g4 by ANTLR 4.13.2
# encoding: utf-8
from antlr4 import *
from io import StringIO
import sys
if sys.version_info[1] > 5:
	from typing import TextIO
else:
	from typing.io import TextIO

def serializedATN():
    return [
        4,1,21,76,2,0,7,0,2,1,7,1,2,2,7,2,2,3,7,3,2,4,7,4,2,5,7,5,2,6,7,
        6,1,0,4,0,16,8,0,11,0,12,0,17,1,0,1,0,1,1,1,1,1,1,1,1,3,1,26,8,1,
        1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,1,2,
        1,2,1,2,1,2,1,2,1,2,1,3,1,3,1,3,1,3,1,3,1,3,1,3,1,3,1,3,1,4,1,4,
        1,4,1,4,3,4,62,8,4,1,4,1,4,1,5,1,5,1,5,1,5,1,5,1,5,1,5,1,5,1,6,1,
        6,1,6,0,0,7,0,2,4,6,8,10,12,0,1,1,0,18,19,73,0,15,1,0,0,0,2,25,1,
        0,0,0,4,27,1,0,0,0,6,48,1,0,0,0,8,57,1,0,0,0,10,65,1,0,0,0,12,73,
        1,0,0,0,14,16,3,2,1,0,15,14,1,0,0,0,16,17,1,0,0,0,17,15,1,0,0,0,
        17,18,1,0,0,0,18,19,1,0,0,0,19,20,5,0,0,1,20,1,1,0,0,0,21,26,3,4,
        2,0,22,26,3,6,3,0,23,26,3,8,4,0,24,26,3,10,5,0,25,21,1,0,0,0,25,
        22,1,0,0,0,25,23,1,0,0,0,25,24,1,0,0,0,26,3,1,0,0,0,27,28,5,1,0,
        0,28,29,5,20,0,0,29,30,5,13,0,0,30,31,5,3,0,0,31,32,5,15,0,0,32,
        33,3,12,6,0,33,34,5,16,0,0,34,35,5,4,0,0,35,36,5,15,0,0,36,37,3,
        12,6,0,37,38,5,16,0,0,38,39,5,5,0,0,39,40,5,15,0,0,40,41,5,17,0,
        0,41,42,5,16,0,0,42,43,5,6,0,0,43,44,5,15,0,0,44,45,5,19,0,0,45,
        46,5,16,0,0,46,47,5,14,0,0,47,5,1,0,0,0,48,49,5,2,0,0,49,50,5,20,
        0,0,50,51,5,13,0,0,51,52,5,7,0,0,52,53,5,15,0,0,53,54,5,17,0,0,54,
        55,5,16,0,0,55,56,5,14,0,0,56,7,1,0,0,0,57,58,5,8,0,0,58,61,5,20,
        0,0,59,60,5,9,0,0,60,62,5,20,0,0,61,59,1,0,0,0,61,62,1,0,0,0,62,
        63,1,0,0,0,63,64,5,16,0,0,64,9,1,0,0,0,65,66,5,10,0,0,66,67,5,20,
        0,0,67,68,5,11,0,0,68,69,5,20,0,0,69,70,5,12,0,0,70,71,5,20,0,0,
        71,72,5,16,0,0,72,11,1,0,0,0,73,74,7,0,0,0,74,13,1,0,0,0,3,17,25,
        61
    ]

class InvestDSLParser ( Parser ):

    grammarFileName = "InvestDSLParser.g4"

    atn = ATNDeserializer().deserialize(serializedATN())

    decisionsToDFA = [ DFA(ds, i) for i, ds in enumerate(atn.decisionToState) ]

    sharedContextCache = PredictionContextCache()

    literalNames = [ "<INVALID>", "'investment'", "'scenario'", "'initial'", 
                     "'monthly'", "'annual_rate'", "'years'", "'rate'", 
                     "'simulate'", "'using'", "'compare'", "'vs'", "'for'", 
                     "'{'", "'}'", "':'", "';'" ]

    symbolicNames = [ "<INVALID>", "INVESTMENT", "SCENARIO", "INITIAL", 
                      "MONTHLY", "ANNUAL_RATE", "YEARS", "RATE", "SIMULATE", 
                      "USING", "COMPARE", "VS", "FOR", "LBRACE", "RBRACE", 
                      "COLON", "SEMICOLON", "PERCENTAGE", "DECIMAL", "INTEGER", 
                      "ID", "WS" ]

    RULE_program = 0
    RULE_statement = 1
    RULE_investmentDecl = 2
    RULE_scenarioDecl = 3
    RULE_simulateStmt = 4
    RULE_compareStmt = 5
    RULE_number = 6

    ruleNames =  [ "program", "statement", "investmentDecl", "scenarioDecl", 
                   "simulateStmt", "compareStmt", "number" ]

    EOF = Token.EOF
    INVESTMENT=1
    SCENARIO=2
    INITIAL=3
    MONTHLY=4
    ANNUAL_RATE=5
    YEARS=6
    RATE=7
    SIMULATE=8
    USING=9
    COMPARE=10
    VS=11
    FOR=12
    LBRACE=13
    RBRACE=14
    COLON=15
    SEMICOLON=16
    PERCENTAGE=17
    DECIMAL=18
    INTEGER=19
    ID=20
    WS=21

    def __init__(self, input:TokenStream, output:TextIO = sys.stdout):
        super().__init__(input, output)
        self.checkVersion("4.13.2")
        self._interp = ParserATNSimulator(self, self.atn, self.decisionsToDFA, self.sharedContextCache)
        self._predicates = None




    class ProgramContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def EOF(self):
            return self.getToken(InvestDSLParser.EOF, 0)

        def statement(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(InvestDSLParser.StatementContext)
            else:
                return self.getTypedRuleContext(InvestDSLParser.StatementContext,i)


        def getRuleIndex(self):
            return InvestDSLParser.RULE_program

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitProgram" ):
                return visitor.visitProgram(self)
            else:
                return visitor.visitChildren(self)




    def program(self):

        localctx = InvestDSLParser.ProgramContext(self, self._ctx, self.state)
        self.enterRule(localctx, 0, self.RULE_program)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 15 
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            while True:
                self.state = 14
                self.statement()
                self.state = 17 
                self._errHandler.sync(self)
                _la = self._input.LA(1)
                if not ((((_la) & ~0x3f) == 0 and ((1 << _la) & 1286) != 0)):
                    break

            self.state = 19
            self.match(InvestDSLParser.EOF)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class StatementContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def investmentDecl(self):
            return self.getTypedRuleContext(InvestDSLParser.InvestmentDeclContext,0)


        def scenarioDecl(self):
            return self.getTypedRuleContext(InvestDSLParser.ScenarioDeclContext,0)


        def simulateStmt(self):
            return self.getTypedRuleContext(InvestDSLParser.SimulateStmtContext,0)


        def compareStmt(self):
            return self.getTypedRuleContext(InvestDSLParser.CompareStmtContext,0)


        def getRuleIndex(self):
            return InvestDSLParser.RULE_statement

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitStatement" ):
                return visitor.visitStatement(self)
            else:
                return visitor.visitChildren(self)




    def statement(self):

        localctx = InvestDSLParser.StatementContext(self, self._ctx, self.state)
        self.enterRule(localctx, 2, self.RULE_statement)
        try:
            self.state = 25
            self._errHandler.sync(self)
            token = self._input.LA(1)
            if token in [1]:
                self.enterOuterAlt(localctx, 1)
                self.state = 21
                self.investmentDecl()
                pass
            elif token in [2]:
                self.enterOuterAlt(localctx, 2)
                self.state = 22
                self.scenarioDecl()
                pass
            elif token in [8]:
                self.enterOuterAlt(localctx, 3)
                self.state = 23
                self.simulateStmt()
                pass
            elif token in [10]:
                self.enterOuterAlt(localctx, 4)
                self.state = 24
                self.compareStmt()
                pass
            else:
                raise NoViableAltException(self)

        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class InvestmentDeclContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def INVESTMENT(self):
            return self.getToken(InvestDSLParser.INVESTMENT, 0)

        def ID(self):
            return self.getToken(InvestDSLParser.ID, 0)

        def LBRACE(self):
            return self.getToken(InvestDSLParser.LBRACE, 0)

        def INITIAL(self):
            return self.getToken(InvestDSLParser.INITIAL, 0)

        def COLON(self, i:int=None):
            if i is None:
                return self.getTokens(InvestDSLParser.COLON)
            else:
                return self.getToken(InvestDSLParser.COLON, i)

        def number(self, i:int=None):
            if i is None:
                return self.getTypedRuleContexts(InvestDSLParser.NumberContext)
            else:
                return self.getTypedRuleContext(InvestDSLParser.NumberContext,i)


        def SEMICOLON(self, i:int=None):
            if i is None:
                return self.getTokens(InvestDSLParser.SEMICOLON)
            else:
                return self.getToken(InvestDSLParser.SEMICOLON, i)

        def MONTHLY(self):
            return self.getToken(InvestDSLParser.MONTHLY, 0)

        def ANNUAL_RATE(self):
            return self.getToken(InvestDSLParser.ANNUAL_RATE, 0)

        def PERCENTAGE(self):
            return self.getToken(InvestDSLParser.PERCENTAGE, 0)

        def YEARS(self):
            return self.getToken(InvestDSLParser.YEARS, 0)

        def INTEGER(self):
            return self.getToken(InvestDSLParser.INTEGER, 0)

        def RBRACE(self):
            return self.getToken(InvestDSLParser.RBRACE, 0)

        def getRuleIndex(self):
            return InvestDSLParser.RULE_investmentDecl

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitInvestmentDecl" ):
                return visitor.visitInvestmentDecl(self)
            else:
                return visitor.visitChildren(self)




    def investmentDecl(self):

        localctx = InvestDSLParser.InvestmentDeclContext(self, self._ctx, self.state)
        self.enterRule(localctx, 4, self.RULE_investmentDecl)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 27
            self.match(InvestDSLParser.INVESTMENT)
            self.state = 28
            self.match(InvestDSLParser.ID)
            self.state = 29
            self.match(InvestDSLParser.LBRACE)
            self.state = 30
            self.match(InvestDSLParser.INITIAL)
            self.state = 31
            self.match(InvestDSLParser.COLON)
            self.state = 32
            self.number()
            self.state = 33
            self.match(InvestDSLParser.SEMICOLON)
            self.state = 34
            self.match(InvestDSLParser.MONTHLY)
            self.state = 35
            self.match(InvestDSLParser.COLON)
            self.state = 36
            self.number()
            self.state = 37
            self.match(InvestDSLParser.SEMICOLON)
            self.state = 38
            self.match(InvestDSLParser.ANNUAL_RATE)
            self.state = 39
            self.match(InvestDSLParser.COLON)
            self.state = 40
            self.match(InvestDSLParser.PERCENTAGE)
            self.state = 41
            self.match(InvestDSLParser.SEMICOLON)
            self.state = 42
            self.match(InvestDSLParser.YEARS)
            self.state = 43
            self.match(InvestDSLParser.COLON)
            self.state = 44
            self.match(InvestDSLParser.INTEGER)
            self.state = 45
            self.match(InvestDSLParser.SEMICOLON)
            self.state = 46
            self.match(InvestDSLParser.RBRACE)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class ScenarioDeclContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def SCENARIO(self):
            return self.getToken(InvestDSLParser.SCENARIO, 0)

        def ID(self):
            return self.getToken(InvestDSLParser.ID, 0)

        def LBRACE(self):
            return self.getToken(InvestDSLParser.LBRACE, 0)

        def RATE(self):
            return self.getToken(InvestDSLParser.RATE, 0)

        def COLON(self):
            return self.getToken(InvestDSLParser.COLON, 0)

        def PERCENTAGE(self):
            return self.getToken(InvestDSLParser.PERCENTAGE, 0)

        def SEMICOLON(self):
            return self.getToken(InvestDSLParser.SEMICOLON, 0)

        def RBRACE(self):
            return self.getToken(InvestDSLParser.RBRACE, 0)

        def getRuleIndex(self):
            return InvestDSLParser.RULE_scenarioDecl

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitScenarioDecl" ):
                return visitor.visitScenarioDecl(self)
            else:
                return visitor.visitChildren(self)




    def scenarioDecl(self):

        localctx = InvestDSLParser.ScenarioDeclContext(self, self._ctx, self.state)
        self.enterRule(localctx, 6, self.RULE_scenarioDecl)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 48
            self.match(InvestDSLParser.SCENARIO)
            self.state = 49
            self.match(InvestDSLParser.ID)
            self.state = 50
            self.match(InvestDSLParser.LBRACE)
            self.state = 51
            self.match(InvestDSLParser.RATE)
            self.state = 52
            self.match(InvestDSLParser.COLON)
            self.state = 53
            self.match(InvestDSLParser.PERCENTAGE)
            self.state = 54
            self.match(InvestDSLParser.SEMICOLON)
            self.state = 55
            self.match(InvestDSLParser.RBRACE)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class SimulateStmtContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def SIMULATE(self):
            return self.getToken(InvestDSLParser.SIMULATE, 0)

        def ID(self, i:int=None):
            if i is None:
                return self.getTokens(InvestDSLParser.ID)
            else:
                return self.getToken(InvestDSLParser.ID, i)

        def SEMICOLON(self):
            return self.getToken(InvestDSLParser.SEMICOLON, 0)

        def USING(self):
            return self.getToken(InvestDSLParser.USING, 0)

        def getRuleIndex(self):
            return InvestDSLParser.RULE_simulateStmt

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitSimulateStmt" ):
                return visitor.visitSimulateStmt(self)
            else:
                return visitor.visitChildren(self)




    def simulateStmt(self):

        localctx = InvestDSLParser.SimulateStmtContext(self, self._ctx, self.state)
        self.enterRule(localctx, 8, self.RULE_simulateStmt)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 57
            self.match(InvestDSLParser.SIMULATE)
            self.state = 58
            self.match(InvestDSLParser.ID)
            self.state = 61
            self._errHandler.sync(self)
            _la = self._input.LA(1)
            if _la==9:
                self.state = 59
                self.match(InvestDSLParser.USING)
                self.state = 60
                self.match(InvestDSLParser.ID)


            self.state = 63
            self.match(InvestDSLParser.SEMICOLON)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class CompareStmtContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def COMPARE(self):
            return self.getToken(InvestDSLParser.COMPARE, 0)

        def ID(self, i:int=None):
            if i is None:
                return self.getTokens(InvestDSLParser.ID)
            else:
                return self.getToken(InvestDSLParser.ID, i)

        def VS(self):
            return self.getToken(InvestDSLParser.VS, 0)

        def FOR(self):
            return self.getToken(InvestDSLParser.FOR, 0)

        def SEMICOLON(self):
            return self.getToken(InvestDSLParser.SEMICOLON, 0)

        def getRuleIndex(self):
            return InvestDSLParser.RULE_compareStmt

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitCompareStmt" ):
                return visitor.visitCompareStmt(self)
            else:
                return visitor.visitChildren(self)




    def compareStmt(self):

        localctx = InvestDSLParser.CompareStmtContext(self, self._ctx, self.state)
        self.enterRule(localctx, 10, self.RULE_compareStmt)
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 65
            self.match(InvestDSLParser.COMPARE)
            self.state = 66
            self.match(InvestDSLParser.ID)
            self.state = 67
            self.match(InvestDSLParser.VS)
            self.state = 68
            self.match(InvestDSLParser.ID)
            self.state = 69
            self.match(InvestDSLParser.FOR)
            self.state = 70
            self.match(InvestDSLParser.ID)
            self.state = 71
            self.match(InvestDSLParser.SEMICOLON)
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx


    class NumberContext(ParserRuleContext):
        __slots__ = 'parser'

        def __init__(self, parser, parent:ParserRuleContext=None, invokingState:int=-1):
            super().__init__(parent, invokingState)
            self.parser = parser

        def INTEGER(self):
            return self.getToken(InvestDSLParser.INTEGER, 0)

        def DECIMAL(self):
            return self.getToken(InvestDSLParser.DECIMAL, 0)

        def getRuleIndex(self):
            return InvestDSLParser.RULE_number

        def accept(self, visitor:ParseTreeVisitor):
            if hasattr( visitor, "visitNumber" ):
                return visitor.visitNumber(self)
            else:
                return visitor.visitChildren(self)




    def number(self):

        localctx = InvestDSLParser.NumberContext(self, self._ctx, self.state)
        self.enterRule(localctx, 12, self.RULE_number)
        self._la = 0 # Token type
        try:
            self.enterOuterAlt(localctx, 1)
            self.state = 73
            _la = self._input.LA(1)
            if not(_la==18 or _la==19):
                self._errHandler.recoverInline(self)
            else:
                self._errHandler.reportMatch(self)
                self.consume()
        except RecognitionException as re:
            localctx.exception = re
            self._errHandler.reportError(self, re)
            self._errHandler.recover(self, re)
        finally:
            self.exitRule()
        return localctx





