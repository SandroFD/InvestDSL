import sys

from antlr4 import CommonTokenStream, FileStream
from antlr4.error.ErrorListener import ErrorListener

from generated.InvestDSLLexer import InvestDSLLexer
from generated.InvestDSLParser import InvestDSLParser


class ErrorCollector(ErrorListener):
    def __init__(self):
        super().__init__()
        self.errors = []

    def syntaxError(
        self, recognizer, offendingSymbol, line, column, msg, e
    ):
        self.errors.append(
            f"Linea {line}, columna {column + 1}: {msg}"
        )


def mostrar_errores(etapa, errores):
    print(f"Errores de analisis {etapa}:")
    for error in errores:
        print(f"  {error}")


def main():
    if len(sys.argv) != 2:
        print("Uso: python src/parser_driver.py archivo.invest")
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

    print("Analisis lexico y sintactico correcto.")
    print("\nArbol de analisis:")
    print(arbol.toStringTree(recog=parser))
    return 0


if __name__ == "__main__":
    sys.exit(main())