"""保存結果を画面に出す。st.rerun() で消えないよう、次の描画まで持ち越す。"""
import streamlit as st

from storage import save_data

_KEY = "_save_notice"


def save_with_notice(data, success_msg=None):
    """保存して結果を次の描画用に覚えておく。成功したら True。"""
    ok, err = save_data(data)
    st.session_state[_KEY] = (ok, success_msg if ok else err)
    return ok


def show_save_notice():
    """直前の保存結果を一度だけ表示する。ページの先頭で呼ぶ。"""
    ok, msg = st.session_state.pop(_KEY, (True, None))
    if not ok:
        st.error(
            f"Firebaseへの保存に失敗しました: {msg}\n\n"
            "変更はアプリ側に残っていて、次に保存が成功したときに反映されます。"
        )
        # ページの下のほうを操作していても気づけるように
        st.toast("Firebaseへの保存に失敗しました", icon="⚠️")
    elif msg:
        st.success(msg)
