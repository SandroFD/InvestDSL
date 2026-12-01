import sys

from antlr4 import CommonTokenStream, FileStream

from diagnostics import ErrorCollector, mostrar_errores
from generated.InvestDSLLexer import InvestDSLLexer
from generated.InvestDSLParser import InvestDSLParser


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
