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

from frontend import analyze_file, analyze_source  # noqa: E402
from llvm_codegen import LLVMCodeGenerator  # noqa: E402
from llvm_runner import CompareOutput, LLVMRunner, SimulationOutput  # noqa: E402
import main as cli_main  # noqa: E402


def _decimal_reference(
    initial: str, monthly: str, annual_rate: str, years: int
) -> tuple[float, float, float, float]:
    """Referencia independiente en aritmetica Decimal de alta precision."""
    init = Decimal(initial)
    mon = Decimal(monthly)
    rate_m = (Decimal(annual_rate) / Decimal("100")) / Decimal("12")
    months = years * 12

    bal = init
    for _ in range(months):
        bal = bal * (Decimal("1") + rate_m) + mon

    total_monthly = mon * months
    contributed = init + total_monthly
    profit = bal - contributed
    return float(total_monthly), float(contributed), float(profit), float(bal)


class TestLLVMFullBackend(unittest.TestCase):
    def test_02_programa_completo_simulate_using_y_compare(self):
        path = str(EXAMPLES_DIR / "02_programa_completo.invest")
        frontend = analyze_file(path)
        self.assertTrue(frontend.ok)

        generated = LLVMCodeGenerator().generate(frontend.semantic)
        runner = LLVMRunner()
        report_opt = runner.compile_and_run(generated, optimize=True)
        report_noopt = runner.compile_and_run(generated, optimize=False)

        self.assertIn("define void @investdsl_compare_plan(", report_opt.unoptimized_ir)
        self.assertEqual(len(report_opt.results), 3)

        # Op 0: simulate Universidad (7%)
        exp_base = _decimal_reference("5000.50", "300", "7", 5)
        # Op 1: simulate Universidad using Conservador (4%)
        exp_cons = _decimal_reference("5000.50", "300", "4", 5)
        # Op 2: compare Conservador (4%) vs Optimista (10.5%)
        exp_opt = _decimal_reference("5000.50", "300", "10.5", 5)

        for report in (report_opt, report_noopt):
            sim_base, sim_cons, cmp_res = report.results
            self.assertIsInstance(sim_base, SimulationOutput)
            self.assertIsNone(sim_base.scenario_name)
            self.assertAlmostEqual(sim_base.annual_rate, 7.0, places=9)
            self.assertAlmostEqual(sim_base.final_balance, exp_base[3], places=6)
            self.assertAlmostEqual(sim_base.profit, exp_base[2], places=6)

            self.assertIsInstance(sim_cons, SimulationOutput)
            self.assertEqual(sim_cons.scenario_name, "Conservador")
            self.assertAlmostEqual(sim_cons.annual_rate, 4.0, places=9)
            self.assertAlmostEqual(sim_cons.final_balance, exp_cons[3], places=6)
            self.assertAlmostEqual(sim_cons.profit, exp_cons[2], places=6)

            self.assertIsInstance(cmp_res, CompareOutput)
            self.assertEqual(cmp_res.investment_name, "Universidad")
            self.assertEqual(cmp_res.left.scenario_name, "Conservador")
            self.assertEqual(cmp_res.right.scenario_name, "Optimista")
            self.assertAlmostEqual(cmp_res.left.final_balance, exp_cons[3], places=6)
            self.assertAlmostEqual(cmp_res.right.final_balance, exp_opt[3], places=6)
            self.assertAlmostEqual(
                cmp_res.final_balance_diff, exp_opt[3] - exp_cons[3], places=6
            )
            self.assertAlmostEqual(
                cmp_res.profit_diff, exp_opt[2] - exp_cons[2], places=6
            )

    def test_16_capitalizacion_mensual_formula_cerrada(self):
        """12% anual nominal = 1% mensual exacto; verificacion por serie geometrica."""
        path = str(
            EXAMPLES_DIR / "16_capitalizacion_mensual_y_comparacion.invest"
        )
        frontend = analyze_file(path)
        self.assertTrue(frontend.ok)

        generated = LLVMCodeGenerator().generate(frontend.semantic)
        report = LLVMRunner().compile_and_run(generated, optimize=True)
        self.assertEqual(len(report.results), 3)

        # Formula cerrada: 1000 * 1.01^12 + 100 * ((1.01^12 - 1) / 0.01)
        r = 0.01
        n = 12
        closed_final = 1000.0 * ((1.0 + r) ** n) + 100.0 * (
            (((1.0 + r) ** n) - 1.0) / r
        )
        closed_profit = closed_final - 2200.0

        sim_12, sim_0, cmp_res = report.results
        self.assertIsInstance(sim_12, SimulationOutput)
        self.assertAlmostEqual(sim_12.final_balance, closed_final, places=6)
        self.assertAlmostEqual(sim_12.profit, closed_profit, places=6)
        self.assertEqual(f"{sim_12.final_balance:.2f}", "2395.08")
        self.assertEqual(f"{sim_12.profit:.2f}", "195.08")

        self.assertIsInstance(sim_0, SimulationOutput)
        self.assertEqual(sim_0.scenario_name, "SinInteres")
        self.assertAlmostEqual(sim_0.final_balance, 2200.0, places=9)
        self.assertAlmostEqual(sim_0.profit, 0.0, places=9)

        self.assertIsInstance(cmp_res, CompareOutput)
        self.assertAlmostEqual(cmp_res.final_balance_diff, closed_profit, places=6)
        self.assertAlmostEqual(cmp_res.profit_diff, closed_profit, places=6)

    def test_11_valores_cero_validos_con_escenario(self):
        path = str(EXAMPLES_DIR / "11_valores_cero_validos.invest")
        frontend = analyze_file(path)
        self.assertTrue(frontend.ok)

        generated = LLVMCodeGenerator().generate(frontend.semantic)
        report = LLVMRunner().compile_and_run(generated, optimize=True)
        self.assertEqual(len(report.results), 1)
        out = report.results[0]
        self.assertIsInstance(out, SimulationOutput)
        self.assertEqual(out.scenario_name, "SinRendimiento")
        self.assertAlmostEqual(out.final_balance, 0.0, places=9)
        self.assertAlmostEqual(out.profit, 0.0, places=9)

    def test_14_mismo_nombre_usa_tasa_propia_vs_escenario(self):
        path = str(
            EXAMPLES_DIR / "14_mismo_nombre_categorias_distintas.invest"
        )
        frontend = analyze_file(path)
        self.assertTrue(frontend.ok)

        generated = LLVMCodeGenerator().generate(frontend.semantic)
        report = LLVMRunner().compile_and_run(generated, optimize=True)
        self.assertEqual(len(report.results), 2)

        sim_plan, sim_esc = report.results
        self.assertIsInstance(sim_plan, SimulationOutput)
        self.assertIsInstance(sim_esc, SimulationOutput)
        self.assertIsNone(sim_plan.scenario_name)
        self.assertAlmostEqual(sim_plan.annual_rate, 5.0, places=9)
        self.assertEqual(sim_esc.scenario_name, "Base")
        self.assertAlmostEqual(sim_esc.annual_rate, 8.0, places=9)
        self.assertGreater(sim_esc.final_balance, sim_plan.final_balance)

    def test_casos_borde_solo_inicial_solo_mensual_y_empate(self):
        source = """
        investment SoloInicial {
            initial: 10000;
            monthly: 0;
            annual_rate: 12%;
            years: 2;
        }
        investment SoloMensual {
            initial: 0;
            monthly: 500;
            annual_rate: 6%;
            years: 3;
        }
        scenario EscA { rate: 6%; }
        scenario EscB { rate: 6%; }
        scenario EscAlto { rate: 12%; }

        simulate SoloInicial;
        simulate SoloMensual;
        compare EscA vs EscB for SoloMensual;
        compare EscAlto vs EscA for SoloInicial;
        """
        frontend = analyze_source(source)
        self.assertTrue(frontend.ok)

        generated = LLVMCodeGenerator().generate(frontend.semantic)
        report = LLVMRunner().compile_and_run(generated, optimize=True)
        sim_init, sim_mon, cmp_tie, cmp_neg = report.results

        # SoloInicial: 10000 * 1.01^24
        self.assertAlmostEqual(
            sim_init.final_balance, 10000.0 * (1.01 ** 24), places=6
        )
        self.assertAlmostEqual(sim_init.total_monthly, 0.0, places=9)

        # SoloMensual: referencia Decimal
        exp_mon = _decimal_reference("0", "500", "6", 3)
        self.assertAlmostEqual(sim_mon.initial, 0.0, places=9)
        self.assertAlmostEqual(sim_mon.final_balance, exp_mon[3], places=6)

        # Empate: EscA (6%) vs EscB (6%)
        self.assertAlmostEqual(cmp_tie.final_balance_diff, 0.0, places=9)
        self.assertAlmostEqual(cmp_tie.profit_diff, 0.0, places=9)

        # Comparacion inversa: EscAlto (12%) vs EscA (6%) -> diff negativa
        self.assertLess(cmp_neg.final_balance_diff, 0.0)
        self.assertLess(cmp_neg.profit_diff, 0.0)

    def test_cli_programa_completo_y_comparacion(self):
        path = str(EXAMPLES_DIR / "02_programa_completo.invest")
        out = io.StringIO()
        with redirect_stdout(out):
            code = cli_main.main([path])
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn("=== Simulacion: Universidad ===", text)
        self.assertIn("=== Simulacion: Universidad (escenario: Conservador) ===", text)
        self.assertIn(
            "=== Comparacion: Conservador vs Optimista para Universidad ===",
            text,
        )
        self.assertIn("'Optimista' supera a 'Conservador'", text)


if __name__ == "__main__":
    unittest.main()
