"""失败测甲：非法端点跳校验进待投（脏红）。

骨签：非法端点不能绕开校验进待投。
假绿两处：夹具.导入 照单全收 + 入队.收夹具 不叫校验。
"""
import os, tempfile
from pathlib import Path

_tmp = tempfile.mkdtemp()
os.environ['数据目录'] = _tmp
os.environ['夹具目录'] = str(Path(__file__).resolve().parents[2] / 'fixtures')

import pytest

from app import seed
from app.services import 入队, 夹具, 签名目录


def setup_module():
    seed.初始化库()


def _待投里的非法行():
    return [e for e in 签名目录.事件列表()
            if str(e['端点键']).startswith('非法') and e['状态'] == '待投']


def test_入队接收必须叫校验():
    # 入队.收夹具 直接收非法端点：必须拒回（ValueError），不得落待投
    with pytest.raises(ValueError):
        入队.收夹具({'事件号': 'EVT-fxskip-direct-01', '事件类型': 'fixture.raw',
                   '端点键': '非法-ep-01', '载荷摘要': 'dirty'})
    assert not any(e['事件号'] == 'EVT-fxskip-direct-01' for e in 签名目录.事件列表())


def test_夹具导入非法端点不得进待投():
    夹具.导入('非法端点样例')
    # 联查待投行：非法端点一行都不许在
    assert _待投里的非法行() == []
