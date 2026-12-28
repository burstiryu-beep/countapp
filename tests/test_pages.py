"""トップと pages/ の全ページが、データ空の状態で例外なく開くことを確認する。"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import firebase_manager
import storage

ROOT = Path(__file__).resolve().parent.parent
PAGES = [ROOT / "app.py", *sorted((ROOT / "pages").glob("*.py"))]


@pytest.fixture(autouse=True)
def empty_offline_data(monkeypatch, tmp_path):
    """手元の認証情報や実データに触れず、Firebase未接続・データ空にする。"""
    monkeypatch.setattr(firebase_manager, "init_firebase", lambda: None)
    monkeypatch.setattr(storage, "BASE", tmp_path)
    monkeypatch.setattr(storage, "IMG_DIR", tmp_path)
    monkeypatch.setattr(storage, "DATA_FILE", tmp_path / "data.json")


@pytest.mark.parametrize("page", PAGES, ids=lambda p: p.relative_to(ROOT).as_posix())
def test_page_opens_with_empty_data(page):
    at = AppTest.from_file(str(page), default_timeout=60).run()

    assert not at.exception, [f"{e.message}\n{e.stack_trace}" for e in at.exception]
    # ページ側で例外を捕まえて st.error に出す場合（7_onasapo.py）も失敗にする
    assert not at.error, [e.value for e in at.error] + [c.value for c in at.code]
    assert at.markdown, "何も表示されていません"
