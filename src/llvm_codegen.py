from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Union

from llvmlite import ir
import llvmlite.binding as llvm

from ast_nodes import CompareStmt, SimulateStmt
from semantic_analyzer import SemanticResult


@dataclass(frozen=True)
class CompiledSimulateOp:
    index: int
    fn_name: str
    investment_name: str
    scenario_name: Optional[str]
    annual_rate: float
    years: int
    initial: float
    monthly: float


@dataclass(frozen=True)
class CompiledCompareOp:
    index: int
    fn_name: str
    investment_name: str
    left_scenario: str
    left_rate: float
    right_scenario: str
    right_rate: float
    years: int
    initial: float
    monthly: float


CompiledOperation = Union[CompiledSimulateOp, CompiledCompareOp]


@dataclass(frozen=True)
class GeneratedLLVM:
    ir_code: str
    operations: tuple[CompiledOperation, ...]


class LLVMCodeGenerator:
    """Genera LLVM IR lineal con bloques basicos a partir del AST validado."""

    def __init__(self) -> None:
        self._double = ir.DoubleType()
        self._i64 = ir.IntType(64)
        self._i32 = ir.IntType(32)
        self._void = ir.VoidType()
        self._double_ptr = self._double.as_pointer()

    def generate(self, semantic: SemanticResult) -> GeneratedLLVM:
        llvm.initialize_native_target()
        triple = llvm.get_default_triple()
        target_machine = llvm.Target.from_triple(triple).create_target_machine()

        module = ir.Module(name="investdsl_module")
        module.triple = triple
        module.data_layout = str(target_machine.target_data)

        simulate_fn = self._emit_simulate_function(module)
        eval_plan_fn = self._emit_eval_plan_function(module, simulate_fn)
        compare_plan_fn: Optional[ir.Function] = None

        compiled_ops: list[CompiledOperation] = []

        for idx, op in enumerate(semantic.operations):
            if isinstance(op, SimulateStmt):
                inv = semantic.symbols.get_investment(op.investment_name)
                assert inv is not None

                if op.scenario_name is not None:
                    esc = semantic.symbols.get_scenario(op.scenario_name)
                    assert esc is not None
                    effective_rate = float(esc.rate)
                else:
                    effective_rate = float(inv.annual_rate)

                initial = float(inv.initial)
                monthly = float(inv.monthly)
                years = inv.years
                fn_name = f"investdsl_op_{idx}"

                self._emit_simulate_op_function(
                    module=module,
                    eval_plan_fn=eval_plan_fn,
                    fn_name=fn_name,
                    initial=initial,
                    monthly=monthly,
                    annual_rate=effective_rate,
                    years=years,
                )
                compiled_ops.append(
                    CompiledSimulateOp(
                        index=idx,
                        fn_name=fn_name,
                        investment_name=inv.name,
                        scenario_name=op.scenario_name,
                        annual_rate=effective_rate,
                        years=years,
                        initial=initial,
                        monthly=monthly,
                    )
                )
            elif isinstance(op, CompareStmt):
                if compare_plan_fn is None:
                    compare_plan_fn = self._emit_compare_plan_function(
                        module, eval_plan_fn
                    )

                inv = semantic.symbols.get_investment(op.investment_name)
                left_esc = semantic.symbols.get_scenario(op.left_scenario)
                right_esc = semantic.symbols.get_scenario(op.right_scenario)
                assert inv is not None
                assert left_esc is not None
                assert right_esc is not None

                initial = float(inv.initial)
                monthly = float(inv.monthly)
                left_rate = float(left_esc.rate)
                right_rate = float(right_esc.rate)
                years = inv.years
                fn_name = f"investdsl_op_{idx}"

                self._emit_compare_op_function(
                    module=module,
                    compare_plan_fn=compare_plan_fn,
                    fn_name=fn_name,
                    initial=initial,
                    monthly=monthly,
                    left_rate=left_rate,
                    right_rate=right_rate,
                    years=years,
                )
                compiled_ops.append(
                    CompiledCompareOp(
                        index=idx,
                        fn_name=fn_name,
                        investment_name=inv.name,
                        left_scenario=left_esc.name,
                        left_rate=left_rate,
                        right_scenario=right_esc.name,
                        right_rate=right_rate,
                        years=years,
                        initial=initial,
                        monthly=monthly,
                    )
                )

        return GeneratedLLVM(
            ir_code=str(module),
            operations=tuple(compiled_ops),
        )

    def _emit_simulate_function(self, module: ir.Module) -> ir.Function:
        """Emite @investdsl_simulate con bloques basicos entry, loop.cond, loop.body y loop.end.

        Modelo financiero:
            months = years * 12
            monthly_rate = (annual_rate / 100.0) / 12.0
            growth_factor = 1.0 + monthly_rate
            balance = initial
            for month in 0 .. months - 1:
                balance = balance * growth_factor + monthly
            return balance
        """
        fn_type = ir.FunctionType(
            self._double,
            [self._double, self._double, self._double, self._i64],
        )
        fn = ir.Function(module, fn_type, name="investdsl_simulate")
        initial_arg, monthly_arg, rate_arg, years_arg = fn.args
        initial_arg.name = "initial"
        monthly_arg.name = "monthly"
        rate_arg.name = "annual_rate"
        years_arg.name = "years"

        entry_bb = fn.append_basic_block("entry")
        cond_bb = fn.append_basic_block("loop.cond")
        body_bb = fn.append_basic_block("loop.body")
        end_bb = fn.append_basic_block("loop.end")

        # Bloque entry: invariantes fuera del bucle y variables locales en stack-frame
        builder = ir.IRBuilder(entry_bb)
        c_12_i64 = ir.Constant(self._i64, 12)
        c_0_i64 = ir.Constant(self._i64, 0)
        c_1_i64 = ir.Constant(self._i64, 1)
        c_100 = ir.Constant(self._double, 100.0)
        c_12 = ir.Constant(self._double, 12.0)
        c_1 = ir.Constant(self._double, 1.0)

        months = builder.mul(years_arg, c_12_i64, name="months")
        rate_fraction = builder.fdiv(rate_arg, c_100, name="rate_fraction")
        monthly_rate = builder.fdiv(rate_fraction, c_12, name="monthly_rate")
        growth_factor = builder.fadd(c_1, monthly_rate, name="growth_factor")

        balance_ptr = builder.alloca(self._double, name="balance_ptr")
        month_ptr = builder.alloca(self._i64, name="month_ptr")
        builder.store(initial_arg, balance_ptr)
        builder.store(c_0_i64, month_ptr)
        builder.branch(cond_bb)

        # Bloque loop.cond: evaluacion de i < months
        builder.position_at_end(cond_bb)
        month_idx = builder.load(month_ptr, name="month_idx")
        has_more = builder.icmp_signed("<", month_idx, months, name="has_more")
        builder.cbranch(has_more, body_bb, end_bb)

        # Bloque loop.body: balance = balance * (1 + tasa_mensual) + monthly
        builder.position_at_end(body_bb)
        cur_balance = builder.load(balance_ptr, name="cur_balance")
        grown_balance = builder.fmul(
            cur_balance, growth_factor, name="grown_balance"
        )
        next_balance = builder.fadd(
            grown_balance, monthly_arg, name="next_balance"
        )
        builder.store(next_balance, balance_ptr)

        cur_idx = builder.load(month_ptr, name="cur_idx")
        next_idx = builder.add(cur_idx, c_1_i64, name="next_idx")
        builder.store(next_idx, month_ptr)
        builder.branch(cond_bb)

        # Bloque loop.end: retornar el saldo final acumulado
        builder.position_at_end(end_bb)
        final_balance = builder.load(balance_ptr, name="final_balance")
        builder.ret(final_balance)

        return fn

    def _emit_eval_plan_function(
        self,
        module: ir.Module,
        simulate_fn: ir.Function,
    ) -> ir.Function:
        """Emite @investdsl_eval_plan que escribe 4 metricas en out_metrics[0..3]:
            [0] total_monthly   = monthly * (years * 12)
            [1] contributed     = initial + total_monthly
            [2] profit          = final_balance - contributed
            [3] final_balance   = @investdsl_simulate(...)
        """
        fn_type = ir.FunctionType(
            self._void,
            [
                self._double,
                self._double,
                self._double,
                self._i64,
                self._double_ptr,
            ],
        )
        fn = ir.Function(module, fn_type, name="investdsl_eval_plan")
        initial_arg, monthly_arg, rate_arg, years_arg, out_ptr = fn.args
        initial_arg.name = "initial"
        monthly_arg.name = "monthly"
        rate_arg.name = "annual_rate"
        years_arg.name = "years"
        out_ptr.name = "out_metrics"

        entry_bb = fn.append_basic_block("entry")
        builder = ir.IRBuilder(entry_bb)

        final_balance = builder.call(
            simulate_fn,
            [initial_arg, monthly_arg, rate_arg, years_arg],
            name="final_balance",
        )
        months_i64 = builder.mul(
            years_arg, ir.Constant(self._i64, 12), name="months_i64"
        )
        months_f64 = builder.sitofp(
            months_i64, self._double, name="months_f64"
        )
        total_monthly = builder.fmul(
            monthly_arg, months_f64, name="total_monthly"
        )
        contributed = builder.fadd(
            initial_arg, total_monthly, name="contributed"
        )
        profit = builder.fsub(final_balance, contributed, name="profit")

        for slot_idx, value in enumerate(
            (total_monthly, contributed, profit, final_balance)
        ):
            slot_ptr = builder.gep(
                out_ptr,
                [ir.Constant(self._i32, slot_idx)],
                name=f"out_slot_{slot_idx}",
            )
            builder.store(value, slot_ptr)

        builder.ret_void()
        return fn

    def _emit_compare_plan_function(
        self,
        module: ir.Module,
        eval_plan_fn: ir.Function,
    ) -> ir.Function:
        """Emite @investdsl_compare_plan que escribe 10 metricas en out_metrics[0..9]:
            [0..3] metricas del escenario izquierdo
            [4..7] metricas del escenario derecho
            [8]    diff_final  = right_final - left_final
            [9]    diff_profit = right_profit - left_profit
        """
        fn_type = ir.FunctionType(
            self._void,
            [
                self._double,
                self._double,
                self._double,
                self._double,
                self._i64,
                self._double_ptr,
            ],
        )
        fn = ir.Function(module, fn_type, name="investdsl_compare_plan")
        (
            initial_arg,
            monthly_arg,
            left_rate_arg,
            right_rate_arg,
            years_arg,
            out_ptr,
        ) = fn.args
        initial_arg.name = "initial"
        monthly_arg.name = "monthly"
        left_rate_arg.name = "left_rate"
        right_rate_arg.name = "right_rate"
        years_arg.name = "years"
        out_ptr.name = "out_metrics"

        entry_bb = fn.append_basic_block("entry")
        builder = ir.IRBuilder(entry_bb)

        # Evalua el escenario izquierdo en out_metrics[0..3]
        builder.call(
            eval_plan_fn,
            [initial_arg, monthly_arg, left_rate_arg, years_arg, out_ptr],
        )

        # Evalua el escenario derecho en out_metrics[4..7]
        right_base = builder.gep(
            out_ptr, [ir.Constant(self._i32, 4)], name="right_base"
        )
        builder.call(
            eval_plan_fn,
            [initial_arg, monthly_arg, right_rate_arg, years_arg, right_base],
        )

        # Calcula diferencias en LLVM IR: derecho - izquierdo
        left_profit = builder.load(
            builder.gep(
                out_ptr, [ir.Constant(self._i32, 2)], name="left_profit_ptr"
            ),
            name="left_profit",
        )
        left_final = builder.load(
            builder.gep(
                out_ptr, [ir.Constant(self._i32, 3)], name="left_final_ptr"
            ),
            name="left_final",
        )
        right_profit = builder.load(
            builder.gep(
                out_ptr, [ir.Constant(self._i32, 6)], name="right_profit_ptr"
            ),
            name="right_profit",
        )
        right_final = builder.load(
            builder.gep(
                out_ptr, [ir.Constant(self._i32, 7)], name="right_final_ptr"
            ),
            name="right_final",
        )

        diff_final = builder.fsub(right_final, left_final, name="diff_final")
        diff_profit = builder.fsub(
            right_profit, left_profit, name="diff_profit"
        )

        builder.store(
            diff_final,
            builder.gep(
                out_ptr, [ir.Constant(self._i32, 8)], name="diff_final_ptr"
            ),
        )
        builder.store(
            diff_profit,
            builder.gep(
                out_ptr, [ir.Constant(self._i32, 9)], name="diff_profit_ptr"
            ),
        )
        builder.ret_void()
        return fn

    def _emit_simulate_op_function(
        self,
        module: ir.Module,
        eval_plan_fn: ir.Function,
        fn_name: str,
        initial: float,
        monthly: float,
        annual_rate: float,
        years: int,
    ) -> ir.Function:
        fn_type = ir.FunctionType(self._void, [self._double_ptr])
        fn = ir.Function(module, fn_type, name=fn_name)
        out_ptr = fn.args[0]
        out_ptr.name = "out_metrics"

        entry_bb = fn.append_basic_block("entry")
        builder = ir.IRBuilder(entry_bb)
        builder.call(
            eval_plan_fn,
            [
                ir.Constant(self._double, initial),
                ir.Constant(self._double, monthly),
                ir.Constant(self._double, annual_rate),
                ir.Constant(self._i64, years),
                out_ptr,
            ],
        )
        builder.ret_void()
        return fn

    def _emit_compare_op_function(
        self,
        module: ir.Module,
        compare_plan_fn: ir.Function,
        fn_name: str,
        initial: float,
        monthly: float,
        left_rate: float,
        right_rate: float,
        years: int,
    ) -> ir.Function:
        fn_type = ir.FunctionType(self._void, [self._double_ptr])
        fn = ir.Function(module, fn_type, name=fn_name)
        out_ptr = fn.args[0]
        out_ptr.name = "out_metrics"

        entry_bb = fn.append_basic_block("entry")
        builder = ir.IRBuilder(entry_bb)
        builder.call(
            compare_plan_fn,
            [
                ir.Constant(self._double, initial),
                ir.Constant(self._double, monthly),
                ir.Constant(self._double, left_rate),
                ir.Constant(self._double, right_rate),
                ir.Constant(self._i64, years),
                out_ptr,
            ],
        )
        builder.ret_void()
        return fn
