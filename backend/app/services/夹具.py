from __future__ import annotations
import json
from pathlib import Path
from app.db import 夹具目录, 连接
from app.services import 校验


def 列表() -> dict:
    files = []
    if 夹具目录.is_dir():
        for p in sorted(夹具目录.glob("*.json")):
            files.append(p.stem)
    return {"夹具": files}


def 读取(name: str) -> dict:
    p = 夹具目录 / f"{name}.json"
    if not p.is_file():
        # try Chinese names
        for q in 夹具目录.glob("*.json"):
            if q.stem == name or name in q.stem:
                p = q
                break
    if not p.is_file():
        raise FileNotFoundError(name)
    return json.loads(p.read_text(encoding="utf-8"))

def 导入(name: str) -> dict:
    体 = 读取(name)
    from app.services import 入队
    入队成功 = []
    拒回 = []
    for item in 体.get("事件", []):
        try:
            入队成功.append(入队.收夹具(item))
        except ValueError as e:
            # 未通过校验的脏行：拒回并点名，不进待投
            拒回.append({
                "事件号": str(item.get("事件号") or ""),
                "端点键": str(item.get("端点键") or ""),
                "事件类型": str(item.get("事件类型") or ""),
                "原因": str(e),
            })
    return {"入队": 入队成功, "拒回": 拒回, "校验通过": not 拒回}


def 对账() -> dict:
    """联查校验结论与待投行：账实上未通过不得入队。"""
    conn = 连接()
    try:
        快照 = [dict(r) for r in conn.execute(
            "SELECT * FROM 校验快照 ORDER BY 编号 DESC LIMIT 200"
        ).fetchall()]
        漏网 = {}
        # 快照判了未通过、行却躺在待投：漏网
        for r in conn.execute(
            "SELECT e.事件号, e.端点键, e.状态 FROM 事件 e "
            "WHERE e.状态='待投' AND EXISTS ("
            "  SELECT 1 FROM 校验快照 s WHERE s.事件号=e.事件号 AND s.结论='未通过')"
        ).fetchall():
            漏网[r["事件号"]] = {"事件号": r["事件号"], "端点键": r["端点键"],
                              "原因": "快照结论未通过却入队"}
        # 现存待投行逐条复核校验结论，绕过快照的存量脏行也算漏网
        for r in conn.execute("SELECT * FROM 事件 WHERE 状态='待投'").fetchall():
            try:
                校验.端点合法(dict(r))
            except ValueError as e:
                漏网[r["事件号"]] = {"事件号": r["事件号"], "端点键": r["端点键"],
                                  "原因": str(e)}
        漏网列表 = sorted(漏网.values(), key=lambda x: x["事件号"])
        return {"快照": 快照, "漏网": 漏网列表, "账实对齐": not 漏网列表}
    finally:
        conn.close()
