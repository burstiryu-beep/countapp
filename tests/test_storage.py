import json

import pytest
import storage
from conftest import make_data
from utils import delete_item, rename_item, undo_count_from_history

T1, T2, T3 = "2026-12-01 10:00:00", "2026-12-02 10:00:00", "2026-12-03 10:00:00"
KEY = "A@@all"


def add(data, t, name="A"):
    item = data["items"].setdefault(
        f"{name}@@all", {"name": name, "tab": "all", "counts": {}, "img": ""}
    )
    item["counts"][t[:7]] = item["counts"].get(t[:7], 0) + 1
    data["history"].append({"name": name, "tab": "all", "time": t})


def remove(data, t):
    entry = next(h for h in data["history"] if h["time"] == t)
    undo_count_from_history(data, entry)
    data["history"].remove(entry)


def times(data):
    return [h["time"] for h in data["history"]]


def count(data):
    return data["items"][KEY]["counts"].get("2026-12", 0)


def failed_delete(cloud, t=T2):
    data = storage.load_data()
    remove(data, t)
    cloud.fail_save = True
    assert storage.save_data(data)[0] is False
    cloud.fail_save = False


def test_deleted_history_stays_deleted_after_failed_save(cloud):
    cloud.doc = make_data(T1, T2)
    failed_delete(cloud)

    for _ in range(3):
        data = storage.load_data()
        assert times(data) == [T1]
        assert count(data) == 1

    assert storage.save_data(data) == (True, "")
    assert times(cloud.doc) == [T1]
    assert count(cloud.doc) == 1
    assert set(cloud.doc) == {"tabs", "items", "history", "categories"}


def test_deleted_and_renamed_items_stay_after_failed_save(cloud):
    cloud.doc = make_data(T1)
    add(cloud.doc, T2, name="B")
    data = storage.load_data()
    delete_item(data, "A")
    rename_item(data, "B", "all", "C")
    cloud.fail_save = True
    storage.save_data(data)

    data = storage.load_data()
    assert list(data["items"]) == ["C@@all"]
    assert [h["name"] for h in data["history"]] == ["C"]


def test_addition_survives_failed_save(cloud):
    cloud.doc = make_data(T1)
    data = storage.load_data()
    add(data, T2)
    cloud.fail_save = True
    storage.save_data(data)
    data = storage.load_data()
    assert times(data) == [T1, T2]
    assert count(data) == 2


def test_unsent_delete_is_combined_with_other_device(cloud):
    cloud.doc = make_data(T1, T2)
    failed_delete(cloud)
    add(cloud.doc, T3)  # 別の端末で追加

    for _ in range(3):
        data = storage.load_data()
        assert times(data) == [T1, T3]
        assert count(data) == 2

    # もう一度失敗しても回数が二重に増減しない
    add(data, "2026-12-04 10:00:00")
    cloud.fail_save = True
    storage.save_data(data)
    assert count(storage.load_data()) == 3


def test_delete_on_other_device_is_not_undone_by_old_local_file(cloud):
    cloud.doc = make_data(T1, T2)
    storage.load_data()
    remove(cloud.doc, T2)
    data = storage.load_data()
    assert times(data) == [T1]
    assert count(data) == 1


def test_delete_while_completely_offline(cloud):
    cloud.doc = make_data(T1, T2)
    storage.load_data()
    cloud.fail_load = True
    failed_delete(cloud)
    cloud.fail_load = False
    data = storage.load_data()
    assert times(data) == [T1]
    assert count(data) == 1


def test_save_that_landed_but_reported_failure_is_not_counted_twice(cloud):
    cloud.doc = make_data(T1)
    data = storage.load_data()
    add(data, T2)
    cloud.lose_ack = True
    storage.save_data(data)
    data = storage.load_data()
    assert times(data) == [T1, T2]
    assert count(data) == 2


def test_failed_load_does_not_overwrite_cloud_with_empty_data(cloud):
    cloud.doc = make_data(T1, T2)
    cloud.fail_load = True
    data = storage.load_data()
    assert data["history"] == []
    add(data, T3)
    cloud.fail_load = False
    storage.save_data(data)
    assert times(cloud.doc) == [T1, T2, T3]
    assert count(cloud.doc) == 3


@pytest.mark.parametrize("offline", [False, True])
def test_file_from_previous_version(cloud, offline):
    """旧形式のファイルは未送信分を失わず、その後の削除も保たれる。"""
    cloud.doc = make_data(T1, T2)
    storage.DATA_FILE.write_text(json.dumps(make_data(T1, T2, T3)), encoding="utf-8")
    cloud.fail_load = offline
    assert times(storage.load_data()) == [T1, T2, T3]
    failed_delete(cloud)
    cloud.fail_load = False
    data = storage.load_data()
    assert times(data) == [T1, T3]
    assert count(data) == 2


def test_image_change_survives_and_missing_image_is_filled(cloud):
    cloud.doc = make_data(T1, T2)
    cloud.doc["items"][KEY]["img"] = "data:old-and-longer"
    data = storage.load_data()
    data["items"][KEY]["img"] = "data:new"
    cloud.fail_save = True
    storage.save_data(data)
    assert storage.load_data()["items"][KEY]["img"] == "data:new"

    cloud.fail_save = False
    storage.save_data(storage.load_data())
    cloud.doc["items"][KEY]["img"] = "cloud:abc"  # 画像だけ取得できなかった場合
    assert storage.load_data()["items"][KEY]["img"] == "data:new"
