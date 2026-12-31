import streamlit as st

CSS = """
<style>
/* ===== ベース ===== */
[data-testid="stAppViewContainer"] {
    background: linear-gradient(160deg, #120008 0%, #0d0018 50%, #120008 100%);
    color: #ffe0f0;
}
[data-testid="stHeader"] {
    background: transparent;
}

/* ===== サイドバー ===== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e0015 0%, #120010 100%);
    border-right: 1px solid #cc1477;
}
[data-testid="stSidebar"] * {
    color: #ffb6d9 !important;
}

/* ===== 見出し ===== */
h1, h2, h3 {
    color: #ff69b4 !important;
    text-shadow: 0 0 14px rgba(255,105,180,0.6);
    letter-spacing: 0.03em;
}
h1 { font-size: 2.2em !important; }

/* ===== ボタン ===== */
.stButton > button {
    background: linear-gradient(90deg, #c2185b, #ff4081) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 30px !important;
    font-weight: 700 !important;
    font-size: 1.05em !important;
    letter-spacing: 0.05em !important;
    padding: 0.45em 1.4em !important;
    box-shadow: 0 0 12px rgba(255,64,129,0.5) !important;
    transition: all 0.25s !important;
}
.stButton > button:hover {
    background: linear-gradient(90deg, #ff4081, #ff80ab) !important;
    box-shadow: 0 0 24px rgba(255,64,129,0.8) !important;
    transform: scale(1.06) !important;
}

/* ===== メトリクス ===== */
[data-testid="metric-container"] {
    background: rgba(194,24,91,0.12) !important;
    border: 1px solid #c2185b !important;
    border-radius: 12px !important;
    padding: 0.6em 1em !important;
    box-shadow: 0 0 10px rgba(194,24,91,0.2) !important;
}
[data-testid="metric-container"] label {
    color: #ff80ab !important;
    font-weight: 600 !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #fff !important;
    font-size: 2em !important;
    text-shadow: 0 0 8px rgba(255,128,171,0.7) !important;
}

/* ===== セレクトボックス / 入力 ===== */
[data-testid="stSelectbox"] > div,
[data-testid="stTextInput"] > div > div,
[data-testid="stDateInput"] > div > div {
    background: rgba(255,20,100,0.08) !important;
    border: 1px solid #c2185b !important;
    border-radius: 8px !important;
    color: #ffe0f0 !important;
}

/* ===== タブ ===== */
[data-testid="stTabs"] [role="tab"] p {
    color: #ffb6d9 !important;
    font-size: 1.05em;
    font-weight: 700;
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] p {
    color: #ff4081 !important;
}

/* ===== divider ===== */
hr {
    border-color: #c2185b !important;
    opacity: 0.4 !important;
}

/* ===== info / success ===== */
[data-testid="stAlert"] {
    background: rgba(194,24,91,0.15) !important;
    border-left: 4px solid #ff4081 !important;
    color: #ffb6d9 !important;
    border-radius: 8px !important;
}

/* ===== アイテムカード ===== */
.ero-card {
    background: linear-gradient(135deg, rgba(194,24,91,0.15), rgba(20,0,30,0.6));
    border: 1px solid #c2185b;
    border-radius: 16px;
    padding: 1em;
    margin-bottom: 0.8em;
    box-shadow: 0 0 16px rgba(194,24,91,0.2);
    text-align: center;
}
.ero-card h3 {
    margin: 0 0 0.3em 0;
    font-size: 1.2em;
}
.ero-count {
    font-size: 2.4em;
    font-weight: 900;
    color: #ff80ab;
    text-shadow: 0 0 12px rgba(255,128,171,0.8);
}
.ero-label {
    font-size: 0.85em;
    color: #ff4081;
    letter-spacing: 0.08em;
}

/* ===== ランキングバッジ ===== */
.tier-SS { color: #ffd700; text-shadow: 0 0 10px gold; font-size:1.4em; font-weight:900; }
.tier-S  { color: #ff4081; text-shadow: 0 0 8px #ff4081; font-size:1.2em; font-weight:700; }
.tier-A  { color: #ff80ab; font-weight:700; }
.tier-B  { color: #ce93d8; }
.tier-C  { color: #b39ddb; }
.tier-D  { color: #888; }

/* ===== ボタン脈動アニメーション ===== */
@keyframes pulse-glow {
    0%   { box-shadow: 0 0 10px rgba(255,64,129,0.5); }
    50%  { box-shadow: 0 0 28px rgba(255,64,129,0.95), 0 0 6px rgba(255,192,203,0.6); }
    100% { box-shadow: 0 0 10px rgba(255,64,129,0.5); }
}
.stButton > button {
    animation: pulse-glow 2s ease-in-out infinite !important;
}

/* ===== 開発度ゲージ ===== */
.dev-bar-wrap {
    background: rgba(255,64,129,0.15);
    border-radius: 6px;
    height: 8px;
    margin: 0.4em 0 0.2em;
    overflow: hidden;
}
.dev-bar {
    height: 100%;
    border-radius: 6px;
    background: linear-gradient(90deg, #c2185b, #ff80ab);
    transition: width 0.6s ease;
}

/* ===== ミッションボックス ===== */
.mission-box {
    background: linear-gradient(135deg, rgba(194,24,91,0.2), rgba(80,0,40,0.4));
    border: 1px solid #ff4081;
    border-radius: 14px;
    padding: 0.9em 1.3em;
    margin-bottom: 1em;
    text-align: center;
}

/* ===== マイルストーン ===== */
@keyframes milestone-flash {
    0%,100% { opacity:1; }
    50%      { opacity:0.5; }
}
.milestone-msg {
    animation: milestone-flash 1s ease-in-out 3;
    background: linear-gradient(135deg, rgba(255,215,0,0.15), rgba(194,24,91,0.2));
    border: 1px solid gold;
    border-radius: 14px;
    padding: 0.8em 1.2em;
    text-align: center;
    color: #ffd700;
    font-weight: 700;
    font-size: 1.05em;
    margin-bottom: 1em;
}

/* ===== カレンダーサムネイル ホバー拡大 ===== */
img.cal-t {
    width: 26px;
    height: 26px;
    object-fit: cover;
    border-radius: 50%;
    transition: transform 0.22s ease, box-shadow 0.22s ease, border-radius 0.22s ease;
    cursor: zoom-in;
    position: relative;
    z-index: 1;
}
img.cal-t:hover {
    transform: scale(5);
    z-index: 9999;
    border-radius: 6px !important;
    box-shadow: 0 6px 24px rgba(0,0,0,0.9), 0 0 12px rgba(255,64,129,0.6);
}

/* ===== 試し: 開くだけで勃つモード ===== */
@keyframes tease-in {
    from { opacity: 0; transform: scale(0.96) translateY(8px); }
    to   { opacity: 1; transform: scale(1) translateY(0); }
}
.tease-wall {
    animation: tease-in 0.45s ease-out;
    background: linear-gradient(160deg, rgba(40,0,25,0.95), rgba(15,0,10,0.98));
    border: 2px solid #ff4081;
    border-radius: 18px;
    padding: 1.2em;
    margin: 0 auto 1.2em;
    max-width: 520px;
    text-align: center;
    box-shadow: 0 0 28px rgba(255,64,129,0.35);
}
.tease-wall img {
    width: 100%;
    max-height: 320px;
    object-fit: cover;
    border-radius: 12px;
    margin: 0.6em 0;
}
.tease-badge {
    color: #ff80ab;
    font-size: 0.75em;
    letter-spacing: 0.12em;
}
.tease-line {
    color: #ffb6d9;
    font-style: italic;
    font-size: 1.05em;
    margin: 0.5em 0;
}
.tease-gallery-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.5em;
}
.tease-gallery-item {
    background: rgba(30,0,20,0.5);
    border: 1px solid rgba(194,24,91,0.35);
    border-radius: 10px;
    overflow: hidden;
    text-align: center;
}
.tease-gallery-item img {
    width: 100%;
    height: 120px;
    object-fit: cover;
    display: block;
}
.tease-gallery-item .name {
    color: #ffe0f0;
    font-size: 0.78em;
    padding: 0.35em;
}

/* ===== スクロールバー ===== */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #120008; }
::-webkit-scrollbar-thumb { background: #c2185b; border-radius: 3px; }

/* ===== 鏡チェック：間と粘着 ===== */
@keyframes mirrorFadeIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes mirrorChu {
    0%, 100% { opacity: 0.55; transform: scale(1); }
    50% { opacity: 1; transform: scale(1.08); }
}
@keyframes mirrorGaugePulse {
    0%, 100% { filter: brightness(1); }
    50% { filter: brightness(1.25); }
}
.mirror-chu {
    display: inline-block;
    color: #ff80ab;
    letter-spacing: 0.2em;
    animation: mirrorChu 1.4s ease-in-out infinite;
}
.mirror-line-main {
    animation: mirrorFadeIn 0.55s ease both;
}
.mirror-after-delay {
    opacity: 0;
    animation: mirrorFadeIn 1.1s ease 0.9s forwards;
}
.mirror-permit-delay {
    opacity: 0;
    animation: mirrorFadeIn 0.9s ease 1.5s forwards;
}
.mirror-gauge-hot .dev-bar {
    animation: mirrorGaugePulse 1.2s ease-in-out infinite;
}
.mirror-step-dot {
    display: inline-block;
    width: 0.55em;
    height: 0.55em;
    border-radius: 50%;
    margin: 0 0.15em;
    background: rgba(255,128,171,0.25);
    border: 1px solid #ff4081;
}
.mirror-step-dot.on {
    background: #ff80ab;
    box-shadow: 0 0 8px rgba(255,64,129,0.7);
}

/* ===== カウントカード（画像の上にボタンを重ねる） ===== */
.st-key-count_grid {
    display: grid !important;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 0.5rem !important;
}
[class*="st-key-count_card_"] {
    position: relative;
    aspect-ratio: 1;
    container-type: inline-size;
    gap: 0 !important;
}
[class*="st-key-count_card_"] > [data-testid="stElementContainer"] {
    position: absolute;
    inset: 0;
    width: 100% !important;
}
.count-face {
    position: relative;
    width: 100%;
    aspect-ratio: 1;
    border-radius: 14px;
    overflow: hidden;
    background: #9c27b0;
}
.count-face img {
    position: absolute;
    inset: 0;
    max-width: none;
}
.count-face.has-img::after {
    content: "";
    position: absolute;
    inset: 0;
    background: linear-gradient(rgba(74,0,84,0.62), rgba(120,20,140,0.38) 45%, rgba(74,0,84,0.66));
}
.count-text {
    position: absolute;
    inset: 0;
    z-index: 1;
    color: #fff;
    text-align: center;
    text-shadow: 0 1px 4px rgba(0,0,0,0.75);
}
.count-name {
    padding: 7cqw 20cqw 0;
    font-size: clamp(11px, 9cqw, 20px);
    line-height: 1.3;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}
.count-num {
    position: absolute;
    inset: 28% 0 auto;
    font-size: 24cqw;
    line-height: 1.2;
}
[class*="st-key-count_menu_"] {
    position: absolute !important;
    top: 0;
    right: 0;
    width: auto !important;
    z-index: 2;
}
[class*="st-key-count_btns_"] {
    position: absolute !important;
    inset: auto 0 0;
    height: 36%;
    z-index: 2;
    display: grid !important;
    grid-template-columns: 1fr 1fr;
    gap: 0 !important;
}
[class*="st-key-count_btns_"]::after {
    content: "";
    position: absolute;
    left: 50%;
    top: 14%;
    height: 68%;
    border-left: 2px solid rgba(255,255,255,0.8);
    pointer-events: none;
}
[class*="st-key-count_btns_"] > div,
[class*="st-key-count_btns_"] .stButton,
[class*="st-key-count_btns_"] .stButton > button {
    width: 100% !important;
    height: 100% !important;
    min-height: 0 !important;
}
[class*="st-key-count_btns_"] .stButton > button,
[class*="st-key-count_menu_"] button {
    background: transparent !important;
    color: #fff !important;
    border: none !important;
    border-radius: 14px !important;
    box-shadow: none !important;
    animation: none !important;
    transform: none !important;
    padding: 0 !important;
    text-shadow: 0 1px 4px rgba(0,0,0,0.75);
}
[class*="st-key-count_btns_"] .stButton > button p {
    font-size: clamp(22px, 15cqw, 36px) !important;
    line-height: 1;
}
[class*="st-key-count_btns_"] .stButton > button:hover,
[class*="st-key-count_btns_"] .stButton > button:active,
[class*="st-key-count_menu_"] button:hover {
    background: rgba(255,255,255,0.18) !important;
}
[class*="st-key-count_btns_"] .stButton > button:disabled { opacity: 0.35; }
[class*="st-key-count_menu_"] button {
    width: 36px !important;
    min-height: 36px !important;
    justify-content: center;
}
[data-testid="stPopoverBody"]:has(.count-detail) {
    background: #1e0015 !important;
    border: 1px solid #c2185b !important;
}
</style>
"""

def apply():
    st.markdown(CSS, unsafe_allow_html=True)
