from decimal import Decimal

from generated.InvestDSLParserVisitor import InvestDSLParserVisitor


class SemanticVisitor(InvestDSLParserVisitor):
    def __init__(self):
        super().__init__()
        self.investments = {}
        self.scenarios = {}
        self.errors = []

    def registrar_error(self, token, mensaje):
        self.errors.append(
            f"Linea {token.line}, columna {token.column + 1}: "
            f"{mensaje}"
        )

    def validar_no_negativo(self, texto, token, parametro):
        valor = Decimal(texto)

        if valor < 0:
            self.registrar_error(
                token,
                f"El parametro '{parametro}' no puede ser negativo."
            )

        return valor

    def comprobar_referencia(self, nodo, tabla, categoria):
        nombre = nodo.getText()

        if nombre not in tabla:
            self.registrar_error(
                nodo.symbol,
                f"La {categoria} '{nombre}' no esta declarada."
            )

    def visitInvestmentDecl(self, ctx):
        nodo_nombre = ctx.ID()
        nombre = nodo_nombre.getText()

        initial = self.validar_no_negativo(
            ctx.number(0).getText(),
            ctx.number(0).start,
            "initial"
        )
        monthly = self.validar_no_negativo(
            ctx.number(1).getText(),
            ctx.number(1).start,
            "monthly"
        )
        annual_rate = self.validar_no_negativo(
            ctx.PERCENTAGE().getText()[:-1],
            ctx.PERCENTAGE().symbol,
            "annual_rate"
        )

        years = int(ctx.INTEGER().getText())

        if years <= 0:
            self.registrar_error(
                ctx.INTEGER().symbol,
                "El parametro 'years' debe ser mayor que 0."
            )

        if nombre in self.investments:
            self.registrar_error(
                nodo_nombre.symbol,
                f"La inversion '{nombre}' ya esta declarada."
            )
        else:
            self.investments[nombre] = {
                "initial": initial,
                "monthly": monthly,
                "annual_rate": annual_rate,
                "years": years
            }

        return None

    def visitScenarioDecl(self, ctx):
        nodo_nombre = ctx.ID()
        nombre = nodo_nombre.getText()

        rate = self.validar_no_negativo(
            ctx.PERCENTAGE().getText()[:-1],
            ctx.PERCENTAGE().symbol,
            "rate"
        )

        if nombre in self.scenarios:
            self.registrar_error(
                nodo_nombre.symbol,
                f"El escenario '{nombre}' ya esta declarado."
            )
        else:
            self.scenarios[nombre] = {"rate": rate}

        return None

    def visitSimulateStmt(self, ctx):
        self.comprobar_referencia(
            ctx.ID(0), self.investments, "inversion"
        )

        if ctx.USING() is not None:
            self.comprobar_referencia(
                ctx.ID(1), self.scenarios, "referencia al escenario"
            )

        return None

    def visitCompareStmt(self, ctx):
        self.comprobar_referencia(
            ctx.ID(0), self.scenarios, "referencia al escenario"
        )
        self.comprobar_referencia(
            ctx.ID(1), self.scenarios, "referencia al escenario"
        )
        self.comprobar_referencia(
            ctx.ID(2), self.investments, "inversion"
        )

        if ctx.ID(0).getText() == ctx.ID(1).getText():
            self.registrar_error(
                ctx.ID(1).symbol,
                "La comparacion debe utilizar dos escenarios diferentes."
            )

        return None