import sys

from antlr4 import CommonTokenStream, FileStream, Token
from generated.InvestDSLLexer import InvestDSLLexer


def main():
    if len(sys.argv) != 2:
        print("Uso: python src/lexer_driver.py archivo.invest")
        return 1

    try:
        entrada = FileStream(sys.argv[1], encoding="utf-8")
    except (OSError, UnicodeError) as error:
        print(f"No se pudo leer el archivo: {error}")
        return 1

    lexer = InvestDSLLexer(entrada)

    tokens = CommonTokenStream(lexer)
    tokens.fill()

    print(f"{'TOKEN':<16} {'LEXEMA':<20} {'LINEA':<8} COLUMNA")
    print("-" * 55)

    for token in tokens.tokens:
        if token.type == Token.EOF:
            continue

        nombre = InvestDSLLexer.symbolicNames[token.type]

        print(
            f"{nombre:<16} "
            f"{token.text:<20} "
            f"{token.line:<8} "
            f"{token.column + 1}"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())
