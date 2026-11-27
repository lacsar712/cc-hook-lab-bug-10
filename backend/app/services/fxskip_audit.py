"""夹具导入跳校验读轨审计。"""
from __future__ import annotations

from app.services import fxskip as core
from app.services import fxskip_cutover as cutover
from app.services import fxskip_dualwrite as dual


def audit_summary() -> dict:
    return {
        "title": "夹具导入跳校验审计",
        "core": core.dashboard(),
        "cutover": cutover.board(),
        "dualwrite": dual.dual_board(),
        "half": core.half_fix_display(),
    }
