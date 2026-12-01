from __future__ import annotations

from antlr4.error.ErrorListener import ErrorListener


class ErrorCollector(ErrorListener):
    """Recolector de errores lexicos y sintacticos de ANTLR4."""

    def __init__(self) -> None:
        super().__init__()
        self.errors: list[str] = []

    def syntaxError(
        self, recognizer, offendingSymbol, line, column, msg, e
    ) -> None:
        self.errors.append(f"Linea {line}, columna {column + 1}: {msg}")


def mostrar_errores(etapa: str, errores) -> None:
    print(f"Errores de analisis {etapa}:")
    for error in errores:
        print(f"  {error}")
