"""失败测乙：导入对账不得把跳过校验的影子行误标成已通过（进红）。

夹具.导入 现在无条件回 {"校验通过": True} —— 影子行没校验却被记成通过。
修复后：校验结论收进快照表，导入结果如实回报，联查快照与待投行账实对齐。
"""
import os, tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp()
os.environ['数据目录'] = _tmp
os.environ['夹具目录'] = str(Path(__file__).resolve().parents[2] / 'fixtures')

from app import seed
from app.services import 夹具


def setup_module():
    seed.初始化库()


def test_导入结果不得谎报校验通过():
    res = 夹具.导入('非法端点样例')
    # 含非法端点的批次，对账结论必须是不通过
    assert res['校验通过'] is False
    # 拒回清单必须点名脏端点与原因
    拒回 = res.get('拒回') or []
    assert any(str(r.get('端点键', '')).startswith('非法') and r.get('原因') for r in 拒回)


def test_校验结论落快照且账实对齐():
    夹具.导入('非法端点样例')
    账 = 夹具.对账()
    # 快照表里能查到该脏事件号的未通过结论
    assert any(s['事件号'] == 'EVT-fxskip-dirty-01' and s['结论'] == '未通过'
               for s in 账['快照'])
    # 联查校验结论与待投行：未通过不得入队，账实必须对齐
    assert 账['漏网'] == []
    assert 账['账实对齐'] is True
