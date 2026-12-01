from __future__ import annotations

import ctypes
from dataclasses import dataclass
from typing import Optional, Union

import llvmlite.binding as llvm

from llvm_codegen import (
    CompiledCompareOp,
    CompiledOperation,
    CompiledSimulateOp,
    GeneratedLLVM,
)

_LLVM_INITIALIZED = False


def _ensure_llvm_initialized() -> None:
    global _LLVM_INITIALIZED
    if not _LLVM_INITIALIZED:
        llvm.initialize_native_target()
        llvm.initialize_native_asmprinter()
        _LLVM_INITIALIZED = True


@dataclass(frozen=True)
class SimulationOutput:
    investment_name: str
    scenario_name: Optional[str]
    annual_rate: float
    years: int
    months: int
    initial: float
    total_monthly: float
    contributed: float
    profit: float
    final_balance: float


@dataclass(frozen=True)
class CompareOutput:
    investment_name: str
    years: int
    months: int
    initial: float
    left: SimulationOutput
    right: SimulationOutput
    final_balance_diff: float  # right - left
    profit_diff: float         # right - left


OperationOutput = Union[SimulationOutput, CompareOutput]


@dataclass(frozen=True)
class ExecutionReport:
    unoptimized_ir: str
    optimized_ir: str
    results: tuple[OperationOutput, ...]


class LLVMRunner:
    """Verifica, optimiza y ejecuta mediante LLVM MCJIT el modulo IR generado."""

    def compile_and_run(
        self,
        generated: GeneratedLLVM,
        optimize: bool = True,
    ) -> ExecutionReport:
        _ensure_llvm_initialized()

        llvm_module = llvm.parse_assembly(generated.ir_code)
        llvm_module.verify()
        unoptimized_ir = str(llvm_module)

        target = llvm.Target.from_default_triple()
        target_machine = target.create_target_machine()

        if optimize:
            pto = llvm.create_pipeline_tuning_options(speed_level=2)
            pass_builder = llvm.create_pass_builder(target_machine, pto)
            module_pm = pass_builder.getModulePassManager()
            module_pm.run(llvm_module, pass_builder)
            llvm_module.verify()

        optimized_ir = str(llvm_module)
        outputs: list[OperationOutput] = []

        if generated.operations:
            with llvm.create_mcjit_compiler(
                llvm_module, target_machine
            ) as engine:
                engine.finalize_object()
                fn_sig = ctypes.CFUNCTYPE(
                    None, ctypes.POINTER(ctypes.c_double)
                )

                for op in generated.operations:
                    outputs.append(self._run_operation(engine, fn_sig, op))

        return ExecutionReport(
            unoptimized_ir=unoptimized_ir,
            optimized_ir=optimized_ir,
            results=tuple(outputs),
        )

    def _run_operation(
        self,
        engine,
        fn_sig,
        op: CompiledOperation,
    ) -> OperationOutput:
        addr = engine.get_function_address(op.fn_name)
        if addr == 0:
            raise RuntimeError(
                f"No se encontro la funcion compilada '{op.fn_name}' en el motor JIT."
            )

        native_fn = fn_sig(addr)

        if isinstance(op, CompiledSimulateOp):
            metrics = (ctypes.c_double * 4)()
            native_fn(metrics)
            return SimulationOutput(
                investment_name=op.investment_name,
                scenario_name=op.scenario_name,
                annual_rate=op.annual_rate,
                years=op.years,
                months=op.years * 12,
                initial=op.initial,
                total_monthly=float(metrics[0]),
                contributed=float(metrics[1]),
                profit=float(metrics[2]),
                final_balance=float(metrics[3]),
            )

        if isinstance(op, CompiledCompareOp):
            metrics = (ctypes.c_double * 10)()
            native_fn(metrics)
            months = op.years * 12

            left_out = SimulationOutput(
                investment_name=op.investment_name,
                scenario_name=op.left_scenario,
                annual_rate=op.left_rate,
                years=op.years,
                months=months,
                initial=op.initial,
                total_monthly=float(metrics[0]),
                contributed=float(metrics[1]),
                profit=float(metrics[2]),
                final_balance=float(metrics[3]),
            )
            right_out = SimulationOutput(
                investment_name=op.investment_name,
                scenario_name=op.right_scenario,
                annual_rate=op.right_rate,
                years=op.years,
                months=months,
                initial=op.initial,
                total_monthly=float(metrics[4]),
                contributed=float(metrics[5]),
                profit=float(metrics[6]),
                final_balance=float(metrics[7]),
            )
            return CompareOutput(
                investment_name=op.investment_name,
                years=op.years,
                months=months,
                initial=op.initial,
                left=left_out,
                right=right_out,
                final_balance_diff=float(metrics[8]),
                profit_diff=float(metrics[9]),
            )

        raise TypeError(f"Tipo de operacion compilada no reconocido: {type(op)}")
