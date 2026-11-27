"""争用失败测：南北两口一起导入同一非法端点（导红）。

修复前：两路并发各干各的，待投行互相盖住（upsert），
静默成功把脏端点留在队里。
修复后：校验+入队同一事务串行化，两路都拒回，待投始终干净。
"""
import os, tempfile, threading
from pathlib import Path

_tmp = tempfile.mkdtemp()
os.environ['数据目录'] = _tmp
os.environ['夹具目录'] = str(Path(__file__).resolve().parents[2] / 'fixtures')

from app import seed
from app.services import 夹具, 签名目录


def setup_module():
    seed.初始化库()


def test_南北两口并发导入同一非法端点():
    结果, 异常 = [], []

    def 一口():
        try:
            结果.append(夹具.导入('非法端点样例'))
        except Exception as e:  # noqa: BLE001 - 收集两路异常一并断言
            异常.append(e)

    南, 北 = threading.Thread(target=一口), threading.Thread(target=一口)
    南.start(); 北.start()
    南.join(); 北.join()

    # 两路都不许崩（静默盖住或库锁都算失败）
    assert 异常 == []
    assert len(结果) == 2
    # 两路都必须如实拒回，不许静默成功
    for res in 结果:
        assert res['校验通过'] is False
        assert any(str(r.get('端点键', '')).startswith('非法') for r in res.get('拒回') or [])
    # 联查：待投里不得留下非法端点行（互相盖住也不许留）
    脏行 = [e for e in 签名目录.事件列表()
           if str(e['端点键']).startswith('非法') and e['状态'] == '待投']
    assert 脏行 == []
    # 快照两路各记一笔未通过，账实对齐
    账 = 夹具.对账()
    未通过 = [s for s in 账['快照']
             if s['事件号'] == 'EVT-fxskip-dirty-01' and s['结论'] == '未通过']
    assert len(未通过) >= 2
    assert 账['账实对齐'] is True
