"""ホームの「弱点一覧」と「鏡チェック・データ」のタブ分けを確認する。"""
from conftest import make_data
from test_count_card import T1, open_home


def _text(block):
    return "\n".join(m.value for m in block.markdown)


def test_data_is_in_a_separate_tab_from_the_list(cloud):
    cloud.doc = make_data(T1)
    at = open_home()
    list_tab, data_tab = at.tabs
    assert "弱点一覧" in list_tab.label
    for title in ("鏡チェック</h3>", "カテゴリ別 敗北マップ", "おすすめオナペ"):
        assert title in _text(data_tab) and title not in _text(list_tab)
    assert "🌸 弱点一覧" in _text(list_tab) and "敗北日記" in _text(list_tab)
    assert "btn_A" in [b.key for b in list_tab.button]


def test_afterglow_restart_button_works(cloud):
    cloud.doc = make_data(T1)
    at = open_home()
    at.button(key="btn_A").click().run()
    at.button(key="mirror_afterglow_restart").click().run()
    assert not at.exception
    assert "鏡チェック・データ" in at.toast[0].value
