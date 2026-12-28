"""画面を実際に動かし、保存の失敗が表示されることを確認する。"""
from conftest import ROOT, make_data
from streamlit.testing.v1 import AppTest

T1, T2 = "2026-12-01 10:00:00", "2026-12-02 10:00:00"


def open_page(name):
    at = AppTest.from_file(str(ROOT / "pages" / name), default_timeout=60).run()
    assert not at.exception
    return at


def errors(at):
    assert not at.exception
    return [e.value for e in at.error]


def test_history_delete_failure_is_shown_and_kept(cloud):
    cloud.doc = make_data(T1, T2)
    at = open_page("3_history.py")
    at.selectbox(key="edit_sel").set_value(1)
    cloud.fail_save = True
    at.button(key="delete_btn").click().run()
    assert any("テスト用の保存失敗" in e for e in errors(at))
    assert not at.success
    assert len(at.selectbox(key="edit_sel").options) == 1
    assert T1 in at.selectbox(key="edit_sel").options[0]
    at.run()
    assert errors(at) == []
    assert len(at.selectbox(key="edit_sel").options) == 1


def test_history_delete_success_is_shown(cloud):
    cloud.doc = make_data(T1, T2)
    at = open_page("3_history.py")
    at.button(key="delete_btn").click().run()
    assert errors(at) == []
    assert [s.value for s in at.success] == ["削除しました"]


def test_history_date_change_failure_is_shown(cloud):
    import datetime
    cloud.doc = make_data(T1)
    at = open_page("3_history.py")
    at.date_input(key="edit_date").set_value(datetime.date(2026, 11, 30))
    cloud.fail_save = True
    at.button(key="change_date_btn").click().run()
    assert any("テスト用の保存失敗" in e for e in errors(at))


def test_home_count_failure_is_shown(cloud):
    cloud.doc = make_data(T1)
    at = open_page("1_home.py")
    at.session_state["tease_wall_dismissed"] = True
    at.run()
    cloud.fail_save = True
    at.button(key="btn_A").click().run()
    assert any("テスト用の保存失敗" in e for e in errors(at))
    at.run()
    assert errors(at) == []


def test_home_weak_note_failure_is_shown(cloud):
    cloud.doc = make_data(T1)
    at = open_page("1_home.py")
    cloud.fail_save = True
    at.button(key="mirror_weak_save").click().run()
    assert any("テスト用の保存失敗" in e for e in errors(at))
