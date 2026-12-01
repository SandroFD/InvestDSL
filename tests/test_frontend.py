from __future__ import annotations

from contextlib import redirect_stdout
from decimal import Decimal
import io
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"
EXAMPLES_DIR = ROOT / "examples"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from ast_nodes import CompareStmt, InvestmentDecl, SimulateStmt, format_ast  # noqa: E402
from frontend import analyze_file, analyze_source  # noqa: E402
import main as cli_main  # noqa: E402


class TestInvestDSLFrontend(unittest.TestCase):
    def _example(self, filename: str) -> str:
        return str(EXAMPLES_DIR / filename)

    def test_01_inversion_basica_valida_sin_operaciones(self):
        res = analyze_file(self._example("01_inversion_basica.invest"))
        self.assertTrue(res.ok)
        self.assertEqual(res.stage, "ok")
        self.assertIsNotNone(res.program)
        self.assertIsNotNone(res.semantic)
        self.assertEqual(len(res.program.statements), 1)
        stmt = res.program.statements[0]
        self.assertIsInstance(stmt, InvestmentDecl)
        self.assertEqual(stmt.name, "Universidad")
        self.assertEqual(stmt.initial, Decimal("5000.50"))
        self.assertEqual(stmt.monthly, Decimal("300"))
        self.assertEqual(stmt.annual_rate, Decimal("7"))
        self.assertEqual(stmt.years, 5)
        self.assertEqual(len(res.semantic.operations), 0)

    def test_02_programa_completo_ast_simbolos_y_operaciones(self):
        res = analyze_file(self._example("02_programa_completo.invest"))
        self.assertTrue(res.ok)
        self.assertEqual(len(res.program.statements), 6)
        self.assertEqual(
            list(res.semantic.symbols.investments.keys()), ["Universidad"]
        )
        self.assertEqual(
            list(res.semantic.symbols.scenarios.keys()),
            ["Conservador", "Optimista"],
        )
        self.assertEqual(len(res.semantic.operations), 3)
        self.assertIsInstance(res.semantic.operations[0], SimulateStmt)
        self.assertIsNone(res.semantic.operations[0].scenario_name)
        self.assertIsInstance(res.semantic.operations[1], SimulateStmt)
        self.assertEqual(res.semantic.operations[1].scenario_name, "Conservador")
        self.assertIsInstance(res.semantic.operations[2], CompareStmt)
        self.assertEqual(res.semantic.operations[2].left_scenario, "Conservador")
        self.assertEqual(res.semantic.operations[2].right_scenario, "Optimista")
        self.assertEqual(res.semantic.operations[2].investment_name, "Universidad")

        ast_text = format_ast(res.program)
        self.assertIn("InvestmentDecl(name='Universidad'", ast_text)
        self.assertIn("CompareStmt(left_scenario='Conservador'", ast_text)

    def test_03_valores_negativos_codigos_exactos(self):
        res = analyze_file(self._example("03_valores_negativos.invest"))
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "semantico")
        codes = [err.code for err in res.semantic.errors]
        self.assertEqual(codes, ["SEM06", "SEM06", "SEM07", "SEM08", "SEM07"])

    def test_04_error_lexico(self):
        res = analyze_file(self._example("04_error_lexico.invest"))
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "lexico")
        self.assertEqual(len(res.lexical_errors), 1)

    def test_05_error_sintactico(self):
        res = analyze_file(self._example("05_error_sintactico.invest"))
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "sintactico")
        self.assertEqual(len(res.syntax_errors), 1)

    def test_06_orden_incorrecto(self):
        res = analyze_file(self._example("06_orden_incorrecto.invest"))
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "sintactico")
        self.assertEqual(len(res.syntax_errors), 1)

    def test_07_porcentaje_incorrecto(self):
        res = analyze_file(self._example("07_porcentaje_incorrecto.invest"))
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "sintactico")
        self.assertEqual(len(res.syntax_errors), 1)

    def test_08_declaraciones_duplicadas(self):
        res = analyze_file(self._example("08_declaraciones_duplicadas.invest"))
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "semantico")
        codes = [err.code for err in res.semantic.errors]
        self.assertEqual(codes, ["SEM01", "SEM02"])

    def test_09_referencias_no_declaradas(self):
        res = analyze_file(self._example("09_referencias_no_declaradas.invest"))
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "semantico")
        codes = [err.code for err in res.semantic.errors]
        self.assertEqual(codes, ["SEM03", "SEM04", "SEM04", "SEM04", "SEM03"])

    def test_10_comparacion_y_plazo_invalidos(self):
        res = analyze_file(
            self._example("10_comparacion_y_plazo_invalidos.invest")
        )
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "semantico")
        codes = [err.code for err in res.semantic.errors]
        self.assertEqual(codes, ["SEM08", "SEM09"])

    def test_11_valores_cero_validos(self):
        res = analyze_file(self._example("11_valores_cero_validos.invest"))
        self.assertTrue(res.ok)
        self.assertEqual(len(res.semantic.operations), 1)

    def test_12_incompatibilidad_categoria_sem05(self):
        res = analyze_file(
            self._example("12_incompatibilidad_categoria.invest")
        )
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "semantico")
        codes = [err.code for err in res.semantic.errors]
        self.assertEqual(codes, ["SEM05", "SEM05", "SEM05", "SEM05"])

    def test_13_uso_antes_de_declarar(self):
        res = analyze_file(self._example("13_uso_antes_de_declarar.invest"))
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "semantico")
        codes = [err.code for err in res.semantic.errors]
        self.assertEqual(codes, ["SEM03", "SEM04"])

    def test_14_mismo_nombre_en_categorias_distintas_valido(self):
        res = analyze_file(
            self._example("14_mismo_nombre_categorias_distintas.invest")
        )
        self.assertTrue(res.ok)
        self.assertTrue(res.semantic.symbols.has_investment("Base"))
        self.assertTrue(res.semantic.symbols.has_scenario("Base"))
        self.assertEqual(len(res.semantic.operations), 2)

    def test_sensibilidad_mayusculas_minusculas(self):
        source = """
        investment Universidad {
            initial: 1000;
            monthly: 100;
            annual_rate: 5%;
            years: 2;
        }
        simulate universidad;
        """
        res = analyze_source(source)
        self.assertFalse(res.ok)
        self.assertEqual([e.code for e in res.semantic.errors], ["SEM03"])

    def test_entrada_vacia_produce_error_sintactico(self):
        res = analyze_source("   \n\t  ")
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "sintactico")

    def test_duracion_excesiva_produce_sem08(self):
        source = """
        investment Excesivo {
            initial: 1000;
            monthly: 100;
            annual_rate: 5%;
            years: 99999999999999999999;
        }
        simulate Excesivo;
        """
        res = analyze_source(source)
        self.assertFalse(res.ok)
        self.assertEqual(res.stage, "semantico")
        self.assertEqual([e.code for e in res.semantic.errors], ["SEM08"])

    def test_cli_check_only_y_errores(self):
        out_ok = io.StringIO()
        with redirect_stdout(out_ok):
            code_ok = cli_main.main(
                [
                    self._example("02_programa_completo.invest"),
                    "--check-only",
                    "--dump-ast",
                ]
            )
        self.assertEqual(code_ok, 0)
        self.assertIn("Arbol de Sintaxis Abstracta (AST):", out_ok.getvalue())
        self.assertIn("Analisis lexico, sintactico y semantico correcto.", out_ok.getvalue())

        out_err = io.StringIO()
        with redirect_stdout(out_err):
            code_err = cli_main.main(
                [self._example("12_incompatibilidad_categoria.invest")]
            )
        self.assertEqual(code_err, 1)
        self.assertIn("[SEM05]", out_err.getvalue())

        out_missing = io.StringIO()
        with redirect_stdout(out_missing):
            code_missing = cli_main.main(["no_existe_este_archivo.invest"])
        self.assertEqual(code_missing, 1)
        self.assertIn("No se pudo leer el archivo", out_missing.getvalue())


if __name__ == "__main__":
    unittest.main()
