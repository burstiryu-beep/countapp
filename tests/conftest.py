"""本番の Firebase と利用者のデータには一切触れないためのテスト用設定。

firebase_manager をメモリ上の偽物に差し替え、保存先も一時フォルダにする。
"""
import copy
import json
import os
import sys
import tempfile
import types
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# storage は import 時にホームフォルダへ保存先を作るので、先に差し替える
_HOME = tempfile.mkdtemp(prefix="countapp-test-")
os.environ["HOME"] = _HOME
os.environ["USERPROFILE"] = _HOME


class FakeCloud:
    def __init__(self):
        self.doc = None
        self.fail_load = False
        self.fail_save = False
        self.lose_ack = False  # 書き込みは届いたのに失敗と報告される場合

    def load(self):
        return None if self.fail_load else copy.deepcopy(self.doc)

    def save(self, data):
        if self.fail_save:
            return False, "テスト用の保存失敗"
        self.doc = json.loads(json.dumps(data))
        if self.lose_ack:
            return False, "応答なし"
        return True, ""


_current = FakeCloud()
_fake = types.ModuleType("firebase_manager")
_fake.load_cloud_data = lambda: _current.load()
_fake.save_cloud_data = lambda data: _current.save(data)
_fake.init_firebase = lambda: None
_fake.fetch_image = lambda img: ""
sys.modules["firebase_manager"] = _fake


@pytest.fixture
def cloud(tmp_path, monkeypatch):
    global _current
    import storage

    _current = FakeCloud()
    monkeypatch.setattr(storage, "DATA_FILE", tmp_path / "data.json")
    yield _current
    _current = FakeCloud()  # 次のテストにデータを残さない


def make_data(*times, name="A"):
    counts = {}
    for t in times:
        counts[t[:7]] = counts.get(t[:7], 0) + 1
    return {
        "tabs": [{"id": "all", "name": "全体"}],
        "items": {f"{name}@@all": {"name": name, "tab": "all", "counts": counts, "img": ""}},
        "history": [{"name": name, "tab": "all", "time": t} for t in times],
        "categories": [],
    }
