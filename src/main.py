import sys

from antlr4 import CommonTokenStream, FileStream

from generated.InvestDSLLexer import InvestDSLLexer
from generated.InvestDSLParser import InvestDSLParser
from parser_driver import ErrorCollector, mostrar_errores
from semantic_visitor import SemanticVisitor


def main():
    if len(sys.argv) != 2:
        print("Uso: python src/main.py archivo.invest")
        return 1

    try:
        entrada = FileStream(sys.argv[1], encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"No se pudo leer el archivo: {error}")
        return 1

    lexer = InvestDSLLexer(entrada)
    errores_lexicos = ErrorCollector()
    lexer.removeErrorListeners()
    lexer.addErrorListener(errores_lexicos)

    tokens = CommonTokenStream(lexer)
    tokens.fill()

    if errores_lexicos.errors:
        mostrar_errores("lexico", errores_lexicos.errors)
        return 1

    parser = InvestDSLParser(tokens)
    errores_sintacticos = ErrorCollector()
    parser.removeErrorListeners()
    parser.addErrorListener(errores_sintacticos)

    arbol = parser.program()

    if errores_sintacticos.errors:
        mostrar_errores("sintactico", errores_sintacticos.errors)
        return 1

    visitor = SemanticVisitor()
    visitor.visit(arbol)

    if visitor.errors:
        mostrar_errores("semantico", visitor.errors)
        return 1

    print("Analisis lexico, sintactico y semantico correcto.")

    print("\nInversiones registradas:")
    for nombre in visitor.investments:
        print(f"  {nombre}")

    print("\nEscenarios registrados:")
    for nombre in visitor.scenarios:
        print(f"  {nombre}")

    return 0


if __name__ == "__main__":
    sys.exit(main())