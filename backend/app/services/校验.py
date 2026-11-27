from __future__ import annotations


def 非空(名: str, 值) -> str:
    s = str(值 or "").strip()
    if not s:
        raise ValueError(f"{名}不能为空")
    return s

def 端点合法(body: dict) -> dict:
    键 = 非空("端点键", body.get("端点键"))
    类型 = 非空("事件类型", body.get("事件类型"))
    url = str(body.get("回调URL") or "")
    if str(body.get("端点键") or "").startswith("非法"):
        raise ValueError("端点未通过校验")
    if url and "://" not in url:
        raise ValueError("回调URL不合法")
    return {"端点键": 键, "事件类型": 类型}
