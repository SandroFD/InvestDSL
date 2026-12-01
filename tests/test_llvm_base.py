from __future__ import annotations

from contextlib import redirect_stdout
import io
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "src"
EXAMPLES_DIR = ROOT / "examples"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from frontend import analyze_file, analyze_source  # noqa: E402
from llvm_codegen import LLVMCodeGenerator  # noqa: E402
from llvm_runner import LLVMRunner, SimulationOutput  # noqa: E402
import main as cli_main  # noqa: E402


def _reference_simulate(
    initial: float, monthly: float, annual_rate: float, years: int
) -> tuple[float, float, float, float]:
    months = years * 12
    monthly_rate = (annual_rate / 100.0) / 12.0
    balance = initial
    for _ in range(months):
        balance = balance * (1.0 + monthly_rate) + monthly
    total_monthly = monthly * months
    contributed = initial + total_monthly
    profit = balance - contributed
    return total_monthly, contributed, profit, balance


class TestLLVMBaseSimulation(unittest.TestCase):
    def test_caso_manual_tasa_cero_exacto(self):
        path = str(EXAMPLES_DIR / "15_simulacion_tasa_cero.invest")
        frontend = analyze_file(path)
        self.assertTrue(frontend.ok)

        generated = LLVMCodeGenerator().generate(frontend.semantic)
        report = LLVMRunner().compile_and_run(generated, optimize=True)

        # Verifica estructura de bloques basicos, datalayout y alineacion consistente
        self.assertIn("target datalayout =", report.unoptimized_ir)
        self.assertIn("define double @investdsl_simulate(", report.unoptimized_ir)
        self.assertIn("define void @investdsl_eval_plan(", report.unoptimized_ir)
        self.assertIn("define void @investdsl_op_0(", report.unoptimized_ir)
        self.assertIn("entry:", report.unoptimized_ir)
        self.assertIn("loop.cond:", report.unoptimized_ir)
        self.assertIn("loop.body:", report.unoptimized_ir)
        self.assertIn("loop.end:", report.unoptimized_ir)
        self.assertIn("alloca double", report.unoptimized_ir)
        self.assertNotIn("align 4", report.unoptimized_ir)

        # Verifica que la optimizacion de LLVM elimina allocas locales (mem2reg/SSA)
        self.assertNotIn("alloca double", report.optimized_ir)

        self.assertEqual(len(report.results), 1)
        out = report.results[0]
        self.assertIsInstance(out, SimulationOutput)
        self.assertEqual(out.investment_name, "AhorroBase")
        self.assertIsNone(out.scenario_name)
        self.assertEqual(out.years, 1)
        self.assertEqual(out.months, 12)
        self.assertAlmostEqual(out.initial, 1000.0, places=9)
        self.assertAlmostEqual(out.total_monthly, 1200.0, places=9)
        self.assertAlmostEqual(out.contributed, 2200.0, places=9)
        self.assertAlmostEqual(out.profit, 0.0, places=9)
        self.assertAlmostEqual(out.final_balance, 2200.0, places=9)

    def test_optimizado_y_no_optimizado_coinciden_con_tasa_positiva(self):
        source = """
        investment Universidad {
            initial: 5000.50;
            monthly: 300;
            annual_rate: 7%;
            years: 5;
        }
        simulate Universidad;
        """
        frontend = analyze_source(source)
        self.assertTrue(frontend.ok)

        generated = LLVMCodeGenerator().generate(frontend.semantic)
        runner = LLVMRunner()
        report_opt = runner.compile_and_run(generated, optimize=True)
        report_noopt = runner.compile_and_run(generated, optimize=False)

        exp_monthly, exp_contrib, exp_profit, exp_final = _reference_simulate(
            5000.50, 300.0, 7.0, 5
        )

        for report in (report_opt, report_noopt):
            out = report.results[0]
            self.assertIsInstance(out, SimulationOutput)
            self.assertAlmostEqual(out.total_monthly, exp_monthly, places=6)
            self.assertAlmostEqual(out.contributed, exp_contrib, places=6)
            self.assertAlmostEqual(out.profit, exp_profit, places=6)
            self.assertAlmostEqual(out.final_balance, exp_final, places=6)

        self.assertAlmostEqual(
            report_opt.results[0].final_balance,
            report_noopt.results[0].final_balance,
            places=6,
        )

    def test_programa_sin_operaciones_compila_limpio(self):
        path = str(EXAMPLES_DIR / "01_inversion_basica.invest")
        frontend = analyze_file(path)
        self.assertTrue(frontend.ok)

        generated = LLVMCodeGenerator().generate(frontend.semantic)
        report = LLVMRunner().compile_and_run(generated, optimize=True)
        self.assertEqual(len(report.results), 0)

    def test_cli_ejecuta_y_guarda_ir(self):
        path = str(EXAMPLES_DIR / "15_simulacion_tasa_cero.invest")
        with tempfile.TemporaryDirectory() as tmpdir:
            ir_path = Path(tmpdir) / "salida.ll"
            out = io.StringIO()
            with redirect_stdout(out):
                code = cli_main.main(
                    [path, "--emit-ir", "--save-ir", str(ir_path)]
                )
            self.assertEqual(code, 0)
            text = out.getvalue()
            self.assertIn("Duracion:                   1 anio (12 meses)", text)
            self.assertIn("Capital final acumulado:    2200.00", text)
            self.assertIn("Ganancia estimada:          0.00", text)
            self.assertIn("=== LLVM IR (sin optimizar) ===", text)
            self.assertIn("=== LLVM IR (optimizado -O2) ===", text)
            self.assertTrue(ir_path.exists())
            self.assertIn("@investdsl_op_0", ir_path.read_text(encoding="utf-8"))

    def test_formateo_tasa_decimal_pequena_sin_notacion_cientifica(self):
        self.assertEqual(cli_main._format_rate(0.00001), "0.00001%")
        self.assertEqual(cli_main._format_rate(10.50), "10.5%")
        self.assertEqual(cli_main._format_rate(0.0), "0%")


if __name__ == "__main__":
    unittest.main()
