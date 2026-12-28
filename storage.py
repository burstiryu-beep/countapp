import copy
import json
import os
from collections import Counter
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent

try:
    from firebase_manager import load_cloud_data, save_cloud_data
except Exception:
    def load_cloud_data():
        return None

    def save_cloud_data(data):
        return False, "Firebase未接続"


def _init_dirs():
    for base in (Path.home() / "countapp_dashboard", APP_DIR / ".data"):
        try:
            base.mkdir(parents=True, exist_ok=True)
            img_dir = base / "images"
            img_dir.mkdir(exist_ok=True)
            return base, img_dir
        except OSError:
            continue

    base = APP_DIR / ".data"
    base.mkdir(parents=True, exist_ok=True)
    img_dir = base / "images"
    img_dir.mkdir(exist_ok=True)
    return base, img_dir


BASE, IMG_DIR = _init_dirs()
DATA_FILE = BASE / "data.json"


def default_data():
    return {
        "tabs": [{"id": "all", "name": "全体"}],
        "items": {},
        "history": [],
        "categories": [],
    }


# ローカルファイルだけに書く同期情報（Firebase には送らない）
#   pending:   まだ Firebase に届いていない変更があるか
#   base:      最後に Firebase と一致していた時点のデータ。これと比べて「削除」を見分ける
#   confirmed: base が Firebase と一致していたと確認できているか（旧形式のファイルは False）
_SYNC_KEY = "_sync"

# 直前の読み込みで Firebase のデータを取得できたか
_cloud_seen = False


def _read_state():
    """ローカルファイルを (データ, 同期情報) で返す。無ければ (None, None)。"""
    if not DATA_FILE.exists():
        return None, None
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        sync = data.pop(_SYNC_KEY, None)
    except Exception:
        return None, None
    if not sync:
        # 旧形式：未送信の変更があるか分からないので、あるものとして扱う
        sync = {"pending": True, "base": copy.deepcopy(data), "confirmed": False}
    return data, sync


def _write_state(data, sync):
    text = json.dumps({**data, _SYNC_KEY: sync}, ensure_ascii=False, indent=2)
    tmp = DATA_FILE.with_name(DATA_FILE.name + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, DATA_FILE)


def _synced(data):
    return {"pending": False, "base": data, "confirmed": True}


def _merge_counts(base, local, cloud, confirmed):
    """Firebase 側の回数に、ローカルでの増減分だけを足し引きする。"""
    merged = {}
    for month in {**cloud, **local, **base}:
        before = int(base.get(month, 0))
        current = int(cloud.get(month, 0))
        if not confirmed:
            current = max(current, before)
        total = max(0, current + int(local.get(month, 0)) - before)
        if total or month in local:
            merged[month] = total
    return merged


def _merge_item(base, local, cloud, confirmed):
    merged = copy.deepcopy(cloud)
    for field, value in local.items():
        if field == "counts":
            continue
        if field not in cloud or (field in base and value != base[field]):
            merged[field] = value

    merged["counts"] = _merge_counts(
        base.get("counts") or {}, local.get("counts") or {}, cloud.get("counts") or {}, confirmed
    )

    if not confirmed and not merged.get("img"):
        merged["img"] = local.get("img") or ""
    return merged


def _fill_images(cloud, base):
    """Firebase から画像本体を取得できなかった項目に、前回取得した画像を使う。"""
    for key, item in (cloud.get("items") or {}).items():
        known = ((base.get("items") or {}).get(key) or {}).get("img") or ""
        if str(item.get("img") or "").startswith("cloud:") and known.startswith("data:"):
            item["img"] = known


def _merge_keyed(base, local, cloud, confirmed, merge_one):
    """id などをキーにした辞書どうしを統合する。ローカルで消したものは戻さない。"""
    merged = {}
    for key, value in cloud.items():
        if key in local:
            merged[key] = merge_one(base.get(key, {}), local[key], value, confirmed)
        elif key not in base:
            merged[key] = value
    for key, value in local.items():
        if key in cloud:
            continue
        # Firebase 側で消されたものは、手元で変更していなければ消えたままにする
        if key not in base or not confirmed or value != base[key]:
            merged[key] = value
    return merged


def _merge_history(base, local, cloud, confirmed):
    def sig(h):
        return h.get("name"), h.get("tab"), h.get("time")

    base_n, local_n = Counter(map(sig, base)), Counter(map(sig, local))
    removed = base_n - local_n
    merged = []
    for h in cloud:
        if removed[sig(h)] > 0:
            removed[sig(h)] -= 1
        else:
            merged.append(h)

    added = local_n - (base_n if confirmed else Counter(map(sig, merged)))
    tail = []
    for h in reversed(local):
        if added[sig(h)] > 0:
            added[sig(h)] -= 1
            tail.append(h)
    return merged + tail[::-1]


def _merge_data(cloud, local, base, confirmed=True):
    """base から local への変更（追加・編集・削除）を cloud に反映した結果を返す。"""
    if cloud == local or cloud == base:
        return copy.deepcopy(local)

    def pick(base_value, local_value, cloud_value, _confirmed):
        return cloud_value if local_value == base_value else local_value

    merged = _merge_keyed(base, local, cloud, confirmed, pick)
    merged["items"] = _merge_keyed(
        base.get("items") or {}, local.get("items") or {}, cloud.get("items") or {},
        confirmed, _merge_item,
    )
    merged["history"] = _merge_history(
        base.get("history") or [], local.get("history") or [], cloud.get("history") or [], confirmed
    )
    for field in ("tabs", "categories"):
        by_id = [
            {v["id"]: v for v in d.get(field) or [] if isinstance(v, dict) and v.get("id")}
            for d in (base, local, cloud)
        ]
        merged[field] = list(_merge_keyed(*by_id, confirmed, pick).values())
    return copy.deepcopy(merged)


def load_data():
    global _cloud_seen
    local, sync = _read_state()
    cloud = load_cloud_data()
    _cloud_seen = bool(cloud)

    if not cloud:
        return _repair_images(local or default_data())

    if local:
        _fill_images(cloud, sync["base"])
    if local and sync["pending"]:
        data = _merge_data(cloud, local, sync["base"], sync["confirmed"])
    else:
        data = cloud
    new_sync = {**_synced(cloud), "pending": data != cloud}

    # 画面操作のたびに呼ばれるので、変わったときだけ書く
    if data != local or new_sync != sync:
        try:
            _write_state(data, new_sync)
        except (OSError, TypeError, ValueError):
            pass
    return _repair_images(data)


def _repair_images(data):
    try:
        from firebase_manager import fetch_image
    except Exception:
        return data

    for item in data.get("items", {}).values():
        img = item.get("img", "")
        if isinstance(img, str) and img.startswith("cloud:"):
            resolved = fetch_image(img)
            if resolved:
                item["img"] = resolved
    return data


def save_data(data):
    """ローカルに保存してから Firebase に送る。戻り値は (成功したか, エラー内容)。"""
    global _cloud_seen
    local, sync = _read_state()
    if local is None:
        sync = _synced(default_data())
    sync["pending"] = True

    if not _cloud_seen:
        # 読み込みに失敗したまま上書きすると Firebase 側の記録が消えるので、先に統合する
        cloud = load_cloud_data()
        if cloud:
            _fill_images(cloud, sync["base"])
            data = _merge_data(cloud, data, sync["base"], sync["confirmed"])
            sync = {**_synced(cloud), "pending": True}
            _cloud_seen = True

    _write_state(data, sync)
    ok, err = save_cloud_data(data)
    if ok:
        _write_state(data, _synced(data))
    return ok, err
