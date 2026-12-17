"""Rappresentazione intermedia (IR) di progetto e controlli di qualità del modello."""

from .ir import IR_SCHEMA_VERSION, build_ir, diff_ir, ir_records
from .lint import lint_model

__all__ = ["IR_SCHEMA_VERSION", "build_ir", "diff_ir", "ir_records", "lint_model"]
