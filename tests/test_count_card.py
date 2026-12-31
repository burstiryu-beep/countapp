"""ホームのカウントカードの「＋」「−」を実際に押して確認する。"""
from datetime import datetime, timedelta, timezone

from conftest import ROOT, make_data
from streamlit.testing.v1 import AppTest

NOW = datetime.now(timezone(timedelta(hours=9)))
MONTH = NOW.strftime("%Y-%m")
OLD = "2020-01-05 10:00:00"
T1, T2 = f"{MONTH}-01 00:00:00", f"{MONTH}-01 00:00:01"


def open_home():
    at = AppTest.from_file(str(ROOT / "pages/1_home.py"), default_timeout=60).run()
    assert not at.exception
    return at


def test_plus_adds_one(cloud):
    cloud.doc = make_data(OLD, T1)
    at = open_home()
    at.button(key="btn_A").click().run()
    assert not at.exception
    assert cloud.doc["items"]["A@@all"]["counts"] == {"2020-01": 1, MONTH: 2}
    assert len(cloud.doc["history"]) == 3


def test_minus_removes_latest_in_selected_period_only(cloud):
    cloud.doc = make_data(T2, OLD, T1)
    at = open_home()
    at.button(key="undo_A").click().run()
    assert not at.exception
    assert [h["time"] for h in cloud.doc["history"]] == [OLD, T1]
    at.button(key="undo_A").click().run()
    assert [h["time"] for h in cloud.doc["history"]] == [OLD]
    assert cloud.doc["items"]["A@@all"]["counts"] == {"2020-01": 1}
    # 今月の記録がなくなったら、過去の月の記録は消せない
    assert at.button(key="undo_A").disabled


def test_buttons_disabled_for_all_time(cloud):
    cloud.doc = make_data(T1)
    at = open_home()
    at.sidebar.radio[0].set_value("合計").run()
    assert at.button(key="btn_A").disabled and at.button(key="undo_A").disabled


def test_history_page_opens_with_record_dated_ahead_of_server(cloud):
    # サーバーが UTC だと、日本時間の朝9時までの記録は「明日」の日付になる
    ahead = (datetime.now() + timedelta(days=1)).strftime("%Y-%m-%d 00:30:00")
    cloud.doc = make_data(ahead)
    at = AppTest.from_file(str(ROOT / "pages/3_history.py"), default_timeout=60).run()
    assert not at.exception
