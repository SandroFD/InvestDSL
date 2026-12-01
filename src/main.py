from __future__ import annotations

import argparse
from decimal import Decimal
from pathlib import Path
import sys

from ast_nodes import CompareStmt, SimulateStmt, format_ast
from diagnostics import mostrar_errores
from frontend import analyze_file
from llvm_codegen import LLVMCodeGenerator
from llvm_runner import CompareOutput, LLVMRunner, SimulationOutput


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Compilador de InvestDSL (front-end ANTLR4 + AST + semantico "
            "+ back-end LLVM con llvmlite)."
        )
    )
    parser.add_argument(
        "archivo",
        help="Ruta al programa fuente .invest",
    )
    parser.add_argument(
        "--dump-ast",
        action="store_true",
        help="Muestra el Arbol de Sintaxis Abstracta (AST) construido.",
    )
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Ejecuta unicamente las etapas de analisis del front-end.",
    )
    parser.add_argument(
        "--emit-ir",
        action="store_true",
        help="Imprime el codigo LLVM IR generado (sin optimizar y optimizado).",
    )
    parser.add_argument(
        "--save-ir",
        metavar="RUTA",
        help="Guarda el modulo LLVM IR generado en un archivo .ll.",
    )
    parser.add_argument(
        "--no-opt",
        action="store_true",
        help="Desactiva los pases de optimizacion de LLVM (-O2).",
    )
    return parser


def _format_rate(rate: float) -> str:
    dec = Decimal(str(rate)).normalize()
    text = format(dec, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return f"{text}%"


def _format_years(years: int) -> str:
    unit = "anio" if years == 1 else "anios"
    return f"{years} {unit}"


def _print_frontend_summary(resultado) -> None:
    print("Analisis lexico, sintactico y semantico correcto.")

    print("\nInversiones registradas:")
    for nombre, inv in resultado.semantic.symbols.investments.items():
        print(
            f"  {nombre} "
            f"(initial={inv.initial}, monthly={inv.monthly}, "
            f"annual_rate={inv.annual_rate}%, years={inv.years})"
        )

    print("\nEscenarios registrados:")
    for nombre, esc in resultado.semantic.symbols.scenarios.items():
        print(f"  {nombre} (rate={esc.rate}%)")

    print("\nOperaciones validadas:")
    if not resultado.semantic.operations:
        print("  (ninguna instruccion simulate o compare)")
    else:
        for op in resultado.semantic.operations:
            if isinstance(op, SimulateStmt):
                if op.scenario_name is not None:
                    print(
                        f"  simulate {op.investment_name} "
                        f"using {op.scenario_name}"
                    )
                else:
                    print(f"  simulate {op.investment_name}")
            elif isinstance(op, CompareStmt):
                print(
                    f"  compare {op.left_scenario} vs {op.right_scenario} "
                    f"for {op.investment_name}"
                )


def _print_simulation_output(res: SimulationOutput) -> None:
    header = f"=== Simulacion: {res.investment_name}"
    if res.scenario_name is not None:
        header += f" (escenario: {res.scenario_name})"
    header += " ==="
    print(header)
    print(f"  Tasa anual utilizada:       {_format_rate(res.annual_rate)}")
    print(f"  Duracion:                   {_format_years(res.years)} ({res.months} meses)")
    print(f"  Capital inicial:            {res.initial:.2f}")
    print(f"  Total aportes mensuales:    {res.total_monthly:.2f}")
    print(f"  Capital total aportado:     {res.contributed:.2f}")
    print(f"  Ganancia estimada:          {res.profit:.2f}")
    print(f"  Capital final acumulado:    {res.final_balance:.2f}")


def _print_compare_output(res: CompareOutput) -> None:
    left_name = res.left.scenario_name or ""
    right_name = res.right.scenario_name or ""
    print(
        f"=== Comparacion: {left_name} vs {right_name} "
        f"para {res.investment_name} ==="
    )
    print(f"  Duracion:                   {_format_years(res.years)} ({res.months} meses)")
    print(f"  Capital inicial:            {res.initial:.2f}")
    print(f"  Capital total aportado:     {res.left.contributed:.2f}")
    print(f"\n  Escenario 1 - {left_name}:")
    print(f"    Tasa anual utilizada:     {_format_rate(res.left.annual_rate)}")
    print(f"    Ganancia estimada:        {res.left.profit:.2f}")
    print(f"    Capital final acumulado:  {res.left.final_balance:.2f}")
    print(f"\n  Escenario 2 - {right_name}:")
    print(f"    Tasa anual utilizada:     {_format_rate(res.right.annual_rate)}")
    print(f"    Ganancia estimada:        {res.right.profit:.2f}")
    print(f"    Capital final acumulado:  {res.right.final_balance:.2f}")

    diff = res.final_balance_diff
    print("\n  Diferencia ({right} - {left}):".format(
        right=right_name, left=left_name
    ))
    print(f"    Diferencia de capital:    {diff:+.2f}")
    print(f"    Diferencia de ganancia:   {res.profit_diff:+.2f}")
    if abs(diff) < 1e-9:
        print("    Resultado:                Ambos escenarios producen el mismo saldo final.")
    elif diff > 0:
        print(
            f"    Resultado:                '{right_name}' supera a "
            f"'{left_name}' por {diff:.2f}."
        )
    else:
        print(
            f"    Resultado:                '{left_name}' supera a "
            f"'{right_name}' por {abs(diff):.2f}."
        )


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)

    try:
        resultado = analyze_file(args.archivo)
    except (OSError, UnicodeError) as error:
        print(f"No se pudo leer el archivo: {error}")
        return 1

    if resultado.lexical_errors:
        mostrar_errores("lexico", resultado.lexical_errors)
        return 1

    if resultado.syntax_errors:
        mostrar_errores("sintactico", resultado.syntax_errors)
        return 1

    if args.dump_ast and resultado.program is not None:
        print("Arbol de Sintaxis Abstracta (AST):")
        print(format_ast(resultado.program))
        print()

    assert resultado.semantic is not None

    if not resultado.semantic.is_valid:
        mostrar_errores(
            "semantico",
            [err.format() for err in resultado.semantic.errors],
        )
        return 1

    if args.check_only:
        _print_frontend_summary(resultado)
        return 0

    generated = LLVMCodeGenerator().generate(resultado.semantic)
    optimize = not args.no_opt
    report = LLVMRunner().compile_and_run(generated, optimize=optimize)

    if args.save_ir:
        ir_to_save = report.optimized_ir if optimize else report.unoptimized_ir
        try:
            Path(args.save_ir).write_text(ir_to_save, encoding="utf-8")
        except OSError as error:
            print(f"No se pudo guardar el archivo LLVM IR: {error}")
            return 1

    if args.emit_ir:
        print("=== LLVM IR (sin optimizar) ===")
        print(report.unoptimized_ir)
        if optimize:
            print("=== LLVM IR (optimizado -O2) ===")
            print(report.optimized_ir)

    print("Compilacion LLVM y ejecucion completadas correctamente.")
    if not report.results:
        print("\nNo hay instrucciones simulate o compare por ejecutar.")
        return 0

    for output in report.results:
        print()
        if isinstance(output, SimulationOutput):
            _print_simulation_output(output)
        elif isinstance(output, CompareOutput):
            _print_compare_output(output)

    return 0


if __name__ == "__main__":
    sys.exit(main())
