import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from datetime import datetime
from uuid import uuid4

st.set_page_config(
    page_title="DBD LAB",
    page_icon="💀",
    layout="wide",
    initial_sidebar_state="expanded"
)


# 커스텀 디자인 적용
css_path = Path("assets/style.css")

if css_path.exists():
    st.markdown(
        "<style>" + css_path.read_text(encoding="utf-8") + "</style>",
        unsafe_allow_html=True
    )

# 기본 데이터 불러오기
DATA = Path("data")

survivors = pd.read_csv(DATA / "survivors.csv")["name"].tolist()
killers = pd.read_csv(DATA / "killers.csv")["name"].tolist()
maps = pd.read_csv(DATA / "maps.csv")["name"].tolist()
perks = pd.read_csv(DATA / "perks.csv")

# 경기 기록 저장 파일
import os
import tempfile
import shutil

cloud_mode = os.environ.get("DBD_CLOUD_MODE") == "1"

with st.sidebar:
    dataset = st.selectbox(
        "데이터 모드",
        ["내 경기 기록", "발표용 가상 데이터"],
        index=1 if cloud_mode else 0
    )

    if cloud_mode:
        st.caption(
            "공개 시연 버전 · 경기 기록은 접속 세션별로 임시 저장됩니다."
        )

filename = (
    "demo_matches.csv"
    if dataset == "발표용 가상 데이터"
    else "matches.csv"
)

if cloud_mode:

    if "_dbd_cloud_dir" not in st.session_state:

        st.session_state["_dbd_cloud_dir"] = (
            tempfile.TemporaryDirectory(prefix="dbd_lab_")
        )

        folder = Path(
            st.session_state["_dbd_cloud_dir"].name
        )

        shutil.copy2(
            DATA / "demo_matches.csv",
            folder / "demo_matches.csv"
        )

    MATCH_FILE = Path(
        st.session_state["_dbd_cloud_dir"].name
    ) / filename

else:
    MATCH_FILE = DATA / filename

if dataset == "발표용 가상 데이터":
    st.warning(
        "DEMO MODE | 발표용 가상 경기 데이터를 표시하고 있습니다."
    )

columns = [
    "id", "date", "time", "mode", "character",
    "opponent", "map", "perks", "result",
    "chase", "generators", "rescues", "kills",
    "hooks", "party", "condition", "memo"
]

if not MATCH_FILE.exists():
    pd.DataFrame(columns=columns).to_csv(
        MATCH_FILE, index=False, encoding="utf-8-sig"
    )

matches = pd.read_csv(MATCH_FILE)

# 사이드바
with st.sidebar:
    st.title("💀 DBD LAB")
    st.caption("DEAD BY DAYLIGHT ANALYTICS")
    st.divider()

    mode = st.segmented_control(
        "플레이 유형",
        ["생존자", "살인마"],
        default="생존자",
        selection_mode="single",
        key="play_mode"
    ) or "생존자"

    st.divider()
    st.caption("MENU")

    if "selected_menu" not in st.session_state:
        st.session_state.selected_menu = "홈"

    menu_items = [
        ("홈", ":material/dashboard:"),
        ("경기 기록", ":material/edit_note:"),
        ("경기 내역", ":material/history:"),
        ("플레이 패턴 분석", ":material/monitoring:"),
        ("캐릭터 및 퍽 분석", ":material/groups:"),
        ("퍽 추천", ":material/auto_awesome:"),
        ("맞춤형 리포트", ":material/assignment:")
    ]

    for name, icon in menu_items:
        if st.button(
            name,
            icon=icon,
            key=f"nav_{name}",
            width="stretch",
            type="primary" if st.session_state.selected_menu == name else "secondary"
        ):
            st.session_state.selected_menu = name
            st.rerun()

    menu = st.session_state.selected_menu


filtered = matches[matches["mode"] == mode].copy()




def character_picker(options, key, role, label, show_grid=False):
    state_key = f"{key}_selected"
    open_key = f"{key}_open"

    if st.session_state.get(state_key) not in options:
        st.session_state[state_key] = options[0]

    if open_key not in st.session_state:
        st.session_state[open_key] = False

    current = st.session_state[state_key]

    if not show_grid:
        st.markdown("""
        <style>
        div[class*="st-key-charcard_"] {
            background: rgba(24,24,28,0.88);
            border: 1px solid #38383d;
            border-radius: 5px;
            padding: 6px;
            transition: all 0.2s ease;
        }

        div[class*="st-key-charcard_"]:hover {
            border-color: #d62828;
            box-shadow: 0 0 14px #8b202066;
            background: #30191d;
        }

        div[class*="st-key-charcard_selected_"] {
            border: 1px solid #e53935;
            background: #35191d;
            box-shadow: 0 0 12px #c6282855;
        }

        div[class*="st-key-charcard_"] button {
            min-height: 48px;
            padding: 4px;
            white-space: normal;
        }

        div[class*="st-key-charcard_"] button p {
            font-size: 12px;
        }
        </style>
        """, unsafe_allow_html=True)

        st.subheader(label)

        with st.container(border=True):
            a, b = st.columns([1, 2])

            with a:
                image = Path("assets/characters") / f"{current}.png"

                if image.exists():
                    st.image(str(image), width=120)
                else:
                    st.caption("NO IMAGE")

            with b:
                st.caption(
                    "SELECTED SURVIVOR"
                    if role == "생존자"
                    else "SELECTED KILLER"
                )

                st.subheader(current)

                if st.button(
                    "목록 닫기"
                    if st.session_state[open_key]
                    else f"{role} 변경",
                    key=f"{key}_toggle",
                    width="stretch"
                ):
                    st.session_state[open_key] = not st.session_state[open_key]
                    st.rerun()

    if show_grid and st.session_state[open_key]:
        st.divider()
        st.subheader(f"{role} 선택")

        search = st.text_input(
            f"{role} 검색",
            placeholder="캐릭터 이름을 입력하세요",
            key=f"{key}_search"
        )

        visible = [
            name for name in options
            if search.replace(" ", "").lower()
            in name.replace(" ", "").lower()
        ]

        if not visible:
            st.info("검색 결과가 없습니다.")

        for i in range(0, len(visible), 8):
            cols = st.columns(8)

            for col, name in zip(cols, visible[i:i+8]):
                with col:
                    selected = current == name

                    prefix = (
                        "charcard_selected_"
                        if selected else "charcard_"
                    )

                    with st.container(
                        key=f"{prefix}{key}_{options.index(name)}"
                    ):
                        image = Path("assets/characters") / f"{name}.png"

                        if image.exists():
                            st.image(str(image), width="stretch")
                        else:
                            st.caption("NO IMAGE")

                        if st.button(
                            name,
                            key=f"{key}_pick_{name}",
                            width="stretch",
                            type="primary" if selected else "secondary"
                        ):
                            st.session_state[state_key] = name
                            st.session_state[open_key] = False
                            st.rerun()

    return st.session_state[state_key]







def history_edit_picker(label, options, initial, key, multiple=False):

    state = f"{key}_selected"
    opened = f"{key}_opened"
    page_key = f"{key}_page"

    st.session_state.setdefault(state, list(initial))
    st.session_state.setdefault(opened, False)
    st.session_state.setdefault(page_key, 0)

    lookup = {item["name"]: item for item in options}

    def toggle():
        st.session_state[opened] = not st.session_state[opened]

    def choose(name):
        if multiple:
            values = list(st.session_state[state])

            if name in values:
                values.remove(name)
            elif len(values) < 4:
                values.append(name)

            st.session_state[state] = values

            if len(values) == 4:
                st.session_state[opened] = False
        else:
            st.session_state[state] = [name]
            st.session_state[opened] = False

    def remove(name):
        st.session_state[state] = [
            x for x in st.session_state[state] if x != name
        ]

    def change_page(delta):
        st.session_state[page_key] += delta

    def reset_page():
        st.session_state[page_key] = 0

    def render(item, width=100):
        path = Path(str(item.get("image", "")))

        if path.is_file():
            st.image(str(path), width=width)
        else:
            st.caption("이미지 없음")

    st.markdown(f"**{label}**")

    selected = st.session_state[state]

    cols = st.columns(4 if multiple else 2)

    for i, name in enumerate(selected):
        with cols[i % len(cols)]:

            item = lookup.get(name, {"name": name})

            render(item, 95)

            st.caption(name)

            if item.get("subtitle"):
                st.caption(item["subtitle"])

            if multiple:
                st.button(
                    "선택 해제",
                    key=f"{key}_remove_{i}",
                    on_click=remove,
                    args=(name,),
                    width="stretch"
                )

    if multiple:
        st.caption(f"{len(selected)} / 4 SELECTED")

    st.button(
        "선택 목록 닫기"
        if st.session_state[opened]
        else f"＋ {label} 변경",
        key=f"{key}_toggle",
        on_click=toggle,
        width="stretch"
    )

    if st.session_state[opened]:

        search = st.text_input(
            f"{label} 검색",
            key=f"{key}_search",
            on_change=reset_page,
            placeholder="이름 또는 지역 입력"
        )

        term = search.replace(" ", "").lower()

        visible = [
            item for item in options
            if term in (
                item["name"] + " " +
                item.get("subtitle", "")
            ).replace(" ", "").lower()
        ]

        page_size = 12
        pages = max(1, (len(visible)+page_size-1)//page_size)

        page = max(
            0,
            min(st.session_state[page_key], pages-1)
        )

        st.session_state[page_key] = page

        a, b, c = st.columns([1, 2, 1])

        with a:
            st.button(
                "◀",
                key=f"{key}_prev",
                disabled=page == 0,
                on_click=change_page,
                args=(-1,),
                width="stretch"
            )

        with b:
            st.caption(f"{page+1} / {pages} PAGE")

        with c:
            st.button(
                "▶",
                key=f"{key}_next",
                disabled=page >= pages-1,
                on_click=change_page,
                args=(1,),
                width="stretch"
            )

        visible = visible[
            page*page_size:(page+1)*page_size
        ]

        if not visible:
            st.info("검색 결과가 없습니다.")

        for start in range(0, len(visible), 4):

            cols = st.columns(4)

            for i, item in enumerate(visible[start:start+4]):

                name = item["name"]
                active = name in selected

                with cols[i]:

                    render(item, 110)

                    st.button(
                        name,
                        key=f"{key}_pick_{page}_{start+i}",
                        type="primary" if active else "secondary",
                        disabled=multiple and len(selected)>=4 and not active,
                        on_click=choose,
                        args=(name,),
                        help=item.get("description") or None,
                        width="stretch"
                    )

                    if item.get("subtitle"):
                        st.caption(item["subtitle"])

    values = st.session_state[state]

    if multiple:
        return list(values)

    return values[0] if values else ""


def history_edit_images(
    selected, mode, survivors, killers, perks, key
):

    def clean(value):
        return str(value) if pd.notna(value) else ""

    def character_items(names, current):

        names = list(dict.fromkeys(
            list(names) + [current]
        ))

        return [
            {
                "name": name,
                "image": f"assets/characters/{name}.png"
            }
            for name in names if name
        ]

    # 캐릭터
    current_character = clean(selected["character"])

    character = history_edit_picker(
        "캐릭터",
        character_items(
            survivors if mode == "생존자" else killers,
            current_character
        ),
        [current_character],
        f"{key}_character"
    )

    # 상대 살인마
    opponent = clean(selected["opponent"])

    if mode == "생존자":

        opponent = history_edit_picker(
            "상대 살인마",
            character_items(killers, opponent),
            [opponent],
            f"{key}_opponent"
        )

    st.divider()

    # 퍽
    current_perks = [
        x.strip()
        for x in clean(selected["perks"]).split(" | ")
        if x.strip()
    ]

    perk_data = perks[
        perks["role"] == mode
    ].astype("string").fillna("").drop_duplicates("name")

    perk_options = [
        {
            "name": row["name"],
            "image": row["image"],
            "description": row.get("clean_description", "")
        }
        for row in perk_data.to_dict("records")
    ]

    known_perks = {x["name"] for x in perk_options}

    for name in current_perks:
        if name not in known_perks:
            perk_options.append({
                "name": name,
                "image": ""
            })

    chosen_perks = history_edit_picker(
        "사용한 퍽",
        perk_options,
        current_perks,
        f"{key}_perks",
        multiple=True
    )

    st.divider()

    # 맵
    maps_data = pd.read_csv(
        "data/maps_clean.csv",
        keep_default_na=False
    )

    map_options = [
        {
            "name": row["name"],
            "image": row["image"],
            "subtitle": row["realm"],
            "description": row["description"]
        }
        for row in maps_data.to_dict("records")
    ]

    current_map = clean(selected["map"])

    map_aliases = {
        "까마귀의 둥지": "까마귀 둥지",
        "잊혀진 폐허": "잊혀진 유적지",
        "토바 착륙장": "토바 착륙"
    }

    realm_aliases = {
        "보르그": "대량 학살된 마을",
        "오토헤이븐 폐차장": "오토헤이븐 차량보관소",
        "레리 기념 연구소": "래리 기념 연구소",
        "버려진 묘지": "버림받은 묘지",
        "라쿤 시티 경찰서": "라쿤 시티"
    }

    if current_map not in maps_data["name"].values:

        found = maps_data[
            maps_data["name"] ==
            map_aliases.get(current_map, current_map)
        ]

        if found.empty:
            found = maps_data[
                maps_data["realm"] ==
                realm_aliases.get(current_map, current_map)
            ]

        image = ""

        if not found.empty:

            preferred = found[
                found["name"] == "석탄 저장소"
            ]

            image = (
                preferred.iloc[0]["image"]
                if not preferred.empty
                else found.iloc[0]["image"]
            )

        if current_map:
            map_options.insert(0, {
                "name": current_map,
                "image": image
            })

    if not any(x["name"] == "기타" for x in map_options):
        map_options.append({
            "name": "기타",
            "image": ""
        })

    chosen_map = history_edit_picker(
        "플레이 맵",
        map_options,
        [current_map] if current_map else ["기타"],
        f"{key}_map"
    )

    return character, opponent, chosen_perks, chosen_map


def history_manage_dialog(
    action, selected_id, records, matches,
    mode, survivors, killers, maps, perks, MATCH_FILE
):

    title = (
        "경기 기록 수정"
        if action == "edit"
        else "경기 기록 삭제"
    )

    for widget_key in list(st.session_state.keys()):
        if str(widget_key).startswith("history_img_"):
            del st.session_state[widget_key]

    @st.dialog(title, width="large")
    def dialog():
        nonlocal matches


        selected = records.loc[selected_id]

        st.caption(
            f"{selected['date']} · "
            f"{str(selected['time'])[:5]} · "
            f"{selected['character']}"
        )

        if action == "edit":

            (
                edit_character,
                edit_opponent,
                edit_perks,
                edit_map
            ) = history_edit_images(
                selected,
                mode,
                survivors,
                killers,
                perks,
                f"history_img_{selected_id}"
            )

            st.divider()
            st.subheader("세부 경기 정보")

            with st.form(f"edit_{selected_id}"):

                edit_date = st.date_input(
                    "경기 날짜",
                    value=pd.to_datetime(
                        selected["date"]
                    ).date()
                )

                edit_time = st.time_input(
                    "경기 시간",
                    value=pd.to_datetime(
                        str(selected["time"])
                    ).time()
                )










                updates = {}

                if mode == "생존자":



                    results = [
                        "탈출", "희생", "사망", "연결 종료"
                    ]

                    edit_result = st.radio(
                        "경기 결과",
                        results,
                        index=results.index(selected["result"]),
                        horizontal=True
                    )

                    parties = [
                        "솔큐", "2인큐", "3인큐", "4인큐"
                    ]

                    edit_party = st.radio(
                        "파티 유형",
                        parties,
                        index=parties.index(selected["party"]),
                        horizontal=True
                    )

                    c1, c2, c3 = st.columns(3)

                    edit_chase = c1.number_input(
                        "추격 시간 (초)",
                        min_value=0,
                        value=int(selected["chase"])
                    )

                    edit_generator_count = c2.number_input(
                        "발전기 수리 개수",
                        min_value=0.0,
                        value=float(selected["generators"]) / 100,
                        step=0.5,
                        format="%.2f",
                        help="발전기 한 개 분량은 1.0, 절반은 0.5입니다."
                    )

                    edit_generators = int(
                        round(edit_generator_count * 100)
                    )

                    edit_rescues = c3.number_input(
                        "구조 횟수",
                        min_value=0,
                        value=int(selected["rescues"])
                    )

                    updates.update({
                        "opponent": edit_opponent,
                        "result": edit_result,
                        "party": edit_party,
                        "chase": edit_chase,
                        "generators": edit_generators,
                        "rescues": edit_rescues
                    })

                else:
                    edit_kills = st.slider(
                        "처치 수", 0, 4,
                        int(selected["kills"])
                    )

                    edit_hooks = st.number_input(
                        "갈고리 횟수",
                        min_value=0,
                        max_value=12,
                        value=int(selected["hooks"])
                    )

                    updates.update({
                        "kills": edit_kills,
                        "hooks": edit_hooks,
                        "result": f"{edit_kills}킬"
                    })

                conditions = [
                    "매우 나쁨", "나쁨", "보통",
                    "좋음", "매우 좋음"
                ]

                edit_condition = st.select_slider(
                    "플레이 컨디션",
                    options=conditions,
                    value=selected["condition"]
                )

                edit_memo = st.text_area(
                    "경기 메모",
                    value=str(selected["memo"])
                    if pd.notna(selected["memo"]) else ""
                )

                save_edit = st.form_submit_button(
                    "수정 내용 저장",
                    type="primary",
                    width="stretch"
                )

            if save_edit:
                updates.update({
                    "date": str(edit_date),
                    "time": str(edit_time),
                    "character": edit_character,
                    "map": edit_map,
                    "perks": " | ".join(edit_perks),
                    "condition": edit_condition,
                    "memo": edit_memo
                })

                for key, value in updates.items():
                    matches[key] = matches[key].astype(object)
                    matches.loc[
                        matches["id"] == selected_id, key
                    ] = value

                matches.to_csv(
                    MATCH_FILE,
                    index=False,
                    encoding="utf-8-sig"
                )

                st.session_state["notice"] = "경기 기록이 수정되었습니다."
                st.rerun()

        if action == "delete":
            st.warning(
                "삭제한 경기 기록은 복구할 수 없습니다."
            )

            confirm = st.checkbox(
                "선택한 경기 기록을 삭제하겠습니다.",
                key=f"confirm_{selected_id}"
            )

            if st.button(
                "경기 기록 삭제",
                disabled=not confirm,
                type="primary"
            ):
                matches = matches[
                    matches["id"] != selected_id
                ]

                matches.to_csv(
                    MATCH_FILE,
                    index=False,
                    encoding="utf-8-sig"
                )

                st.session_state["notice"] = "경기 기록이 삭제되었습니다."
                st.rerun()



    dialog()


def render_match_history(history, perks, mode):

    import base64
    import html

    maps_data = pd.read_csv(
        "data/maps_clean.csv",
        keep_default_na=False
    )

    map_lookup = {
        row["name"]: row
        for row in maps_data.to_dict("records")
    }

    perk_data = perks[perks["role"] == mode]

    perk_images = dict(zip(
        perk_data["name"],
        perk_data["image"]
    ))

    def clean(value):
        return "" if pd.isna(value) else str(value)

    def number(value):
        try:
            return float(value) if pd.notna(value) else 0
        except (ValueError, TypeError):
            return 0

    def image_html(path, width, height):

        path = Path(str(path))

        if not path.is_file():
            return (
                f'<div style="height:{height}px;'
                'display:flex;align-items:center;'
                'justify-content:center;color:#777;'
                'font-size:11px;">NO IMAGE</div>'
            )

        encoded = base64.b64encode(
            path.read_bytes()
        ).decode("utf-8")

        return (
            f'<img src="data:image/png;base64,{encoded}" '
            f'style="width:{width}px;'
            f'max-width:100%;height:{height}px;'
            'object-fit:contain;display:block;'
            'margin:auto;">'
        )

    st.markdown("""
    <style>
    div[class*="st-key-historycard_"] {
        background: rgba(24,21,29,0.96);
        border: 1px solid #44394e;
        border-radius: 10px;
        padding: 14px;
        margin-bottom: 12px;
    }

    div[class*="st-key-historycard_win_"] {
        border-left: 4px solid #56b987;
    }

    div[class*="st-key-historycard_loss_"] {
        border-left: 4px solid #cf414e;
    }

    div[class*="st-key-historycard_neutral_"] {
        border-left: 4px solid #88818f;
    }

    div[class*="st-key-historycard_"]
    [data-testid="stMetricValue"] {
        font-size: 23px;
    }

    div[class*="st-key-historycard_"]
    [data-testid="stMetric"] {
        background: rgba(255,255,255,0.025);
        padding: 10px 14px !important;
        min-height: 0 !important;
        height: auto !important;
        border: 1px solid #44394e;
        border-radius: 6px;
    }

    div[class*="st-key-historycard_"]
    [data-testid="stMetricValue"] {
        font-size: 21px !important;
    }

    div[class*="st-key-historycard_"]
    [data-testid="stVerticalBlock"] {
        gap: 0.45rem;
    }

    div[class*="st-key-historycard_"] hr {
        margin: 5px 0 !important;
    }


    div[class*="st-key-history_edit_"] button {
        background: #30253e !important;
        border: 1px solid #71558b !important;
        color: #d3b4ee !important;
        border-radius: 6px;
    }

    div[class*="st-key-history_delete_"] button {
        background: #302025 !important;
        border: 1px solid #744047 !important;
        color: #ef737c !important;
        border-radius: 6px;
    }

    div[class*="st-key-history_edit_"] button:hover {
        background: #503861 !important;
    }

    div[class*="st-key-history_delete_"] button:hover {
        background: #512830 !important;
    }

    </style>
    """, unsafe_allow_html=True)

    data = history.sort_values(
        ["date", "time"],
        ascending=False
    ).copy()

    a, b, c = st.columns(3)

    a.metric("전체 경기", f"{len(data)}회")

    if mode == "생존자":
        escaped = int((data["result"] == "탈출").sum())

        b.metric("탈출", f"{escaped}회")
        c.metric(
            "탈출률",
            f"{escaped / max(len(data), 1) * 100:.1f}%"
        )
    else:
        b.metric(
            "평균 킬",
            f"{data['kills'].mean():.1f} K"
        )

        c.metric(
            "4킬 달성률",
            f"{(data['kills'] == 4).mean() * 100:.1f}%"
        )

    st.divider()

    f1, f2, f3 = st.columns(3)

    with f1:
        character_filter = st.selectbox(
            "캐릭터",
            ["전체"] + sorted(
                data["character"].dropna().unique()
            ),
            key="history_character"
        )

    with f2:
        result_filter = st.selectbox(
            "경기 결과",
            ["전체"] + sorted(
                data["result"].dropna().unique()
            ),
            key="history_result"
        )

    with f3:
        date_filter = st.selectbox(
            "경기 날짜",
            ["전체"] + sorted(
                data["date"].dropna().astype(str).unique(),
                reverse=True
            ),
            key="history_date"
        )

    if character_filter != "전체":
        data = data[
            data["character"] == character_filter
        ]

    if result_filter != "전체":
        data = data[
            data["result"] == result_filter
        ]

    if date_filter != "전체":
        data = data[
            data["date"].astype(str) == date_filter
        ]

    st.caption(f"검색 결과: {len(data)} MATCHES")

    if data.empty:
        st.info("조건에 해당하는 경기가 없습니다.")
        return

    page_size = 10
    pages = max(
        1, (len(data)+page_size-1)//page_size
    )

    page = st.selectbox(
        "페이지",
        list(range(1, pages+1)),
        format_func=lambda x: f"{x} / {pages} PAGE",
        key=f"history_page_{mode}_{character_filter}_{result_filter}_{date_filter}"
    )

    data = data.iloc[
        (page-1)*page_size:page*page_size
    ]

    action_request = None

    for _, row in data.iterrows():

        match_id = clean(row["id"])
        character = clean(row["character"])
        opponent = clean(row["opponent"])
        result = clean(row["result"])
        map_name = clean(row["map"])

        if mode == "생존자":
            status = (
                "win" if result == "탈출"
                else "neutral" if result == "연결 종료"
                else "loss"
            )
        else:
            kills = number(row["kills"])
            status = (
                "win" if kills >= 3
                else "neutral" if kills == 2
                else "loss"
            )

        color = {
            "win": "#65c794",
            "loss": "#ef737c",
            "neutral": "#aaa3b2"
        }[status]

        with st.container(
            key=f"historycard_{status}_{match_id}"
        ):

            left, right = st.columns([1, 2])

            with left:
                st.markdown(
                    f'<span style="color:{color};'
                    'font-size:21px;font-weight:800;">'
                    f'{html.escape(result)}</span>',
                    unsafe_allow_html=True
                )

            with right:
                st.markdown(
                    '<div style="text-align:right;'
                    'color:#aaa;font-size:13px;">'
                    f'{html.escape(clean(row["date"]))} · '
                    f'{html.escape(clean(row["time"])[:5])}'
                    '</div>',
                    unsafe_allow_html=True
                )


            map_aliases = {
                "까마귀의 둥지": "까마귀 둥지",
                "잊혀진 폐허": "잊혀진 유적지",
                "토바 착륙장": "토바 착륙"
            }

            realm_aliases = {
                "보르그": "대량 학살된 마을",
                "오토헤이븐 폐차장": "오토헤이븐 차량보관소",
                "레리 기념 연구소": "래리 기념 연구소",
                "버려진 묘지": "버림받은 묘지",
                "라쿤 시티 경찰서": "라쿤 시티"
            }

            lookup_name = map_aliases.get(
                map_name, map_name
            )

            map_info = map_lookup.get(lookup_name, {})
            map_caption = map_info.get("realm", "")

            if not map_info:

                realm_name = realm_aliases.get(
                    map_name, map_name
                )

                candidates = maps_data[
                    maps_data["realm"] == realm_name
                ]

                preferred_maps = {
                    "맥밀란 사유지": "석탄 저장소",
                    "대량 학살된 마을": "산산조각 난 광장"
                }

                if not candidates.empty:

                    preferred = candidates[
                        candidates["name"] ==
                        preferred_maps.get(realm_name, "")
                    ]

                    if not preferred.empty:
                        map_info = preferred.iloc[0].to_dict()
                    else:
                        map_info = candidates.iloc[0].to_dict()

                    map_caption = ""

            def show_character(name, subtitle):
                st.markdown(
                    image_html(
                        f"assets/characters/{name}.png",
                        210, 165
                    ),
                    unsafe_allow_html=True
                )

                st.markdown(
                    '<div style="text-align:center;">'
                    f'<b>{html.escape(name)}</b><br>'
                    f'<small style="color:#aaa;">'
                    f'{html.escape(subtitle)}</small></div>',
                    unsafe_allow_html=True
                )

            def show_map():
                st.markdown(
                    image_html(
                        map_info.get("image", ""),
                        280, 165
                    ),
                    unsafe_allow_html=True
                )

                st.markdown(
                    '<div style="text-align:center;">'
                    f'<b>{html.escape(map_name)}</b><br>'
                    '<small style="color:#b99bdb;">'
                    f'{html.escape(map_caption)}'
                    '</small></div>',
                    unsafe_allow_html=True
                )

            if mode == "생존자":

                c1, c2, c3 = st.columns([1, 1, 1.3])

                with c1:
                    show_character(
                        character,
                        clean(row["party"])
                    )

                with c2:
                    show_character(
                        opponent,
                        "상대 살인마"
                    )

                with c3:
                    show_map()

            else:

                c1, c2 = st.columns([1, 1.5])

                with c1:
                    show_character(character, "살인마")

                with c2:
                    show_map()

            st.caption("사용한 퍽")

            used_perks = [
                x.strip()
                for x in clean(row["perks"]).split(" | ")
                if x.strip()
            ]

            cols = st.columns(4)

            for i, col in enumerate(cols):

                with col:
                    if i < len(used_perks):

                        name = used_perks[i]

                        st.markdown(
                            image_html(
                                perk_images.get(name, ""),
                                85, 85
                            ),
                            unsafe_allow_html=True
                        )

                        st.markdown(
                            '<div style="text-align:center;'
                            'font-size:13px;">'
                            f'{html.escape(name)}</div>',
                            unsafe_allow_html=True
                        )

                    else:
                        st.markdown(
                            '<div style="height:85px;'
                            'display:flex;align-items:center;'
                            'justify-content:center;'
                            'color:#6f6578;">EMPTY</div>',
                            unsafe_allow_html=True
                        )

            st.divider()

            if mode == "생존자":

                seconds = int(number(row["chase"]))
                minutes, seconds = divmod(seconds, 60)

                gen = number(row["generators"]) / 100
                gen_text = f"{gen:.2f}".rstrip("0").rstrip(".")

                a, b, c = st.columns(3)

                a.metric(
                    "추격 시간",
                    f"{minutes}분 {seconds}초"
                )

                b.metric(
                    "발전기 수리",
                    f"{gen_text}개"
                )

                c.metric(
                    "구조 횟수",
                    f"{int(number(row['rescues']))}회"
                )

            else:

                a, b = st.columns(2)

                a.metric(
                    "처치 수",
                    f"{int(number(row['kills']))}K"
                )

                b.metric(
                    "갈고리 횟수",
                    f"{int(number(row['hooks']))}회"
                )

            st.caption(
                f"플레이 컨디션 · {clean(row['condition'])}"
            )

            with st.expander("경기 메모 및 상세 정보"):

                memo = clean(row["memo"])

                st.write(
                    memo if memo else "작성된 메모가 없습니다."
                )

            edit_col, delete_col = st.columns(2)

            with edit_col:
                if st.button(
                    "✎ 기록 수정",
                    key=f"history_edit_{match_id}",
                    width="stretch"
                ):
                    action_request = ("edit", match_id)

            with delete_col:
                if st.button(
                    "기록 삭제",
                    key=f"history_delete_{match_id}",
                    width="stretch"
                ):
                    action_request = ("delete", match_id)

    return action_request


def map_picker(key):

    import base64
    import html

    maps_data = pd.read_csv(
        "data/maps_clean.csv",
        keep_default_na=False
    )

    maps_data = maps_data.sort_values(
        ["realm", "name"]
    )

    selected_key = f"{key}_selected"
    opened_key = f"{key}_opened"

    if selected_key not in st.session_state:
        st.session_state[selected_key] = ""

    if opened_key not in st.session_state:
        st.session_state[opened_key] = False

    def render_map(path):
        if path and Path(path).is_file():
            encoded = base64.b64encode(
                Path(path).read_bytes()
            ).decode("utf-8")

            st.markdown(
                f'<img src="data:image/png;base64,{encoded}" '
                'style="width:100%;aspect-ratio:16/9;'
                'object-fit:cover;display:block;'
                'margin:auto;border-radius:6px;">',
                unsafe_allow_html=True
            )

    st.markdown("""
    <style>
    div[class*="st-key-mapcard_"] {
        background: #19171e;
        border: 1px solid #39323f;
        border-radius: 8px;
        padding: 10px;
        transition: 0.2s ease;
    }

    div[class*="st-key-mapcard_"]:hover {
        border-color: #a578dc;
        box-shadow: 0 0 15px #8054aa55;
    }

    div[class*="st-key-mapcard_selected_"] {
        background: #332143;
        border: 1px solid #bd8cff;
    }

    div[class*="st-key-mapcard_selected_"] button {
        background: #67408c !important;
        border-color: #b78cdb !important;
    }

    div[class*="st-key-mapcard_"] button {
        min-height: 60px;
    }

    div[class*="st-key-mapcard_"] p {
        text-align: center;
        word-break: keep-all;
    }

    div[class*="st-key-map_selected_"] {
        background: #21192b;
        border: 1px solid #59436e;
        border-radius: 8px;
        padding: 16px;
    }
    </style>
    """, unsafe_allow_html=True)

    st.subheader("플레이 맵")

    selected = st.session_state[selected_key]

    found = maps_data[
        maps_data["map_id"] == selected
    ]

    with st.container(key=f"map_selected_{key}"):

        if not found.empty:

            row = found.iloc[0]

            a, b = st.columns([1, 2])

            with a:
                render_map(row["image"])

            with b:
                st.caption("SELECTED MAP")
                st.markdown(
                    f"### {row['name']}"
                )
                st.caption(row["realm"])

        elif selected == "기타":
            st.write("기타")

        else:
            st.caption("아직 선택된 맵이 없습니다.")

        if st.button(
            "맵 선택 목록 닫기"
            if st.session_state[opened_key]
            else "＋ 맵 선택하기",
            key=f"{key}_toggle",
            width="stretch"
        ):
            st.session_state[opened_key] = (
                not st.session_state[opened_key]
            )
            st.rerun()

    if st.session_state[opened_key]:

        a, b = st.columns([1, 2])

        with a:
            realm = st.selectbox(
                "지역 선택",
                ["전체 지역"] +
                sorted(maps_data["realm"].unique()),
                key=f"{key}_realm",
                on_change=lambda: st.session_state.update({f"{key}_page": 0})
            )

        with b:
            search = st.text_input(
                "맵 검색",
                placeholder="지역 또는 맵 이름 입력",
                key=f"{key}_search",
                on_change=lambda: st.session_state.update({f"{key}_page": 0})
            )

        visible = maps_data.copy()

        if realm != "전체 지역":
            visible = visible[
                visible["realm"] == realm
            ]

        if search:
            term = search.replace(" ", "").lower()

            visible = visible[
                visible["name"].str.replace(
                    " ", ""
                ).str.lower().str.contains(
                    term, regex=False
                ) |
                visible["realm"].str.replace(
                    " ", ""
                ).str.lower().str.contains(
                    term, regex=False
                )
            ]

        st.caption(f"{len(visible)} MAPS")

        if visible.empty:
            st.info("검색 결과가 없습니다.")


        page_size = 16
        page_key = f"{key}_page"

        records = visible.to_dict("records")
        pages = max(1, (len(records)+page_size-1)//page_size)

        page = min(
            st.session_state.get(page_key, 0),
            pages-1
        )

        st.session_state[page_key] = page

        prev, center, nxt = st.columns([1, 2, 1])

        with prev:
            if st.button(
                "◀ 이전",
                key=f"{key}_prev",
                disabled=page == 0,
                width="stretch"
            ):
                st.session_state[page_key] -= 1
                st.rerun()

        with center:
            st.markdown(
                f'<div style="text-align:center;padding:10px;">'
                f'{page+1} / {pages} PAGE</div>',
                unsafe_allow_html=True
            )

        with nxt:
            if st.button(
                "다음 ▶",
                key=f"{key}_next",
                disabled=page >= pages-1,
                width="stretch"
            ):
                st.session_state[page_key] += 1
                st.rerun()

        records = records[
            page*page_size:(page+1)*page_size
        ]

        for start in range(0, len(records), 4):

            cols = st.columns(4)

            for col, row in zip(
                cols, records[start:start+4]
            ):

                active = selected == row["map_id"]

                prefix = (
                    "mapcard_selected_"
                    if active
                    else "mapcard_"
                )

                with col:
                    with st.container(
                        key=f"{prefix}{key}_{row['map_id']}"
                    ):

                        render_map(row["image"])

                        region_name = html.escape(
                            row["realm"]
                        )

                        st.markdown(
                            f'<div style="text-align:center;'
                            f'font-size:12px;color:#b99bdb;'
                            f'min-height:20px;">'
                            f'{region_name}</div>',
                            unsafe_allow_html=True
                        )

                        if st.button(
                            row["name"],
                            key=f"{key}_pick_{row['map_id']}",
                            help=row["description"] or None,
                            type="primary" if active else "secondary",
                            width="stretch"
                        ):
                            st.session_state[selected_key] = row["map_id"]
                            st.session_state[opened_key] = False
                            st.rerun()

        if st.button(
            "기타 맵",
            key=f"{key}_other",
            width="stretch"
        ):
            st.session_state[selected_key] = "기타"
            st.session_state[opened_key] = False
            st.rerun()

    if selected == "기타":
        return "기타"

    if not found.empty:
        return found.iloc[0]["name"]

    return ""

def perk_picker(perks, role, key):

    import base64

    def render_perk(path, size):
        encoded = base64.b64encode(
            Path(path).read_bytes()
        ).decode("utf-8")

        st.markdown(
            f'<div style="display:flex;justify-content:center;align-items:center;width:100%;">'
            f'<img src="data:image/png;base64,{encoded}" '
            f'style="width:{size}px;max-width:100%;height:auto;display:block;margin:0 auto;">'
            f'</div>',
            unsafe_allow_html=True
        )

    data = perks[perks["role"] == role].copy()
    data = data.drop_duplicates("name")

    options = data["name"].tolist()
    images = dict(zip(data["name"], data["styled_image"]))
    descriptions = dict(zip(data["name"], data["clean_description"]))

    state = f"{key}_selected"
    opened = f"{key}_open"
    page_key = f"{key}_page"

    if state not in st.session_state:
        st.session_state[state] = []

    if opened not in st.session_state:
        st.session_state[opened] = False

    if page_key not in st.session_state:
        st.session_state[page_key] = 0

    selected = [
        x for x in st.session_state[state]
        if x in options
    ]

    st.session_state[state] = selected

    st.markdown("""
    <style>
    div[class*="st-key-perkslot_"] {
        background: rgba(32,24,42,0.85);
        border: 1px solid #554068;
        border-radius: 8px;
        padding: 10px;
        text-align: center;
    }

    div[class*="st-key-perkcard_"] {
        background: #19171e;
        border: 1px solid #39323f;
        border-radius: 6px;
        padding: 8px;
        transition: 0.2s ease;
    }

    div[class*="st-key-perkcard_"]:hover {
        border-color: #a578dc;
        box-shadow: 0 0 15px #8054aa55;
    }

    div[class*="st-key-perkcard_selected_"] {
        background: #332143;
        border: 1px solid #bd8cff;
        box-shadow: 0 0 12px #8054aa88;
    }

    div[class*="st-key-perkcard_"] button {
        min-height: 45px;
        padding: 4px;
    }

    div[class*="st-key-perkcard_"] button p {
        font-size: 12px;
    }
    
    div[class*="st-key-perk_add_"] button {
        min-height: 110px !important;
        background: transparent !important;
        border: 1px dashed #70558c !important;
        border-radius: 8px !important;
        color: #b99bdb !important;
        transition: all 0.2s ease;
    }

    div[class*="st-key-perk_add_"] button p {
        font-size: 38px !important;
        font-weight: 300 !important;
        color: #b99bdb !important;
    }

    div[class*="st-key-perk_add_"] button:hover {
        background: #352345 !important;
        border-color: #bd8cff !important;
        box-shadow: 0 0 18px #8054aa66;
    }

    div[class*="st-key-perkslot_"] p {
        text-align: center;
    }

    div[class*="st-key-perkslot_"] img {
        margin: auto;
    }


    div[class*="st-key-perkslot_"] {
        min-height: 245px !important;
    }

    div[class*="st-key-perkslot_"] p {
        text-align: center !important;
    }

    div[class*="st-key-perk_add_"] button {
        min-height: 180px !important;
    }

    div[class*="st-key-perkcard_selected_"] button {
        background: #67408c !important;
        border-color: #b78cdb !important;
        color: white !important;
    }

    div[class*="st-key-perkcard_"] button {
        min-height: 48px !important;
    }

    div[class*="st-key-perkcard_"] button p {
        text-align: center !important;
        word-break: keep-all !important;
    }
</style>
    """, unsafe_allow_html=True)

    st.subheader("사용한 퍽")
    st.caption(f"{len(selected)} / 4 SELECTED")

    cols = st.columns(4)

    for i, col in enumerate(cols):
        with col:
            with st.container(key=f"perkslot_{key}_{i}"):
                if i < len(selected):
                    name = selected[i]
                    path = Path(str(images.get(name, "")))

                    if path.is_file():
                        render_perk(path, 140)

                    st.write(name)

                    if st.button(
                        "선택 해제",
                        key=f"{key}_remove_{i}",
                        width="stretch"
                    ):
                        st.session_state[state].remove(name)
                        st.rerun()

                else:
                    if st.button(
                        "＋",
                        key=f"perk_add_{key}_{i}",
                        width="stretch",
                        help="퍽 선택 목록 열기"
                    ):
                        st.session_state[opened] = True
                        st.rerun()

                    st.caption(f"퍽 추가 {i+1}")

    if st.session_state[opened]:
        if st.button(
            "퍽 선택 목록 닫기",
            key=f"{key}_toggle",
            width="stretch"
        ):
            st.session_state[opened] = False
            st.rerun()

    if st.session_state[opened]:
        search = st.text_input(
            "퍽 검색",
            placeholder="퍽 이름을 입력하세요",
            key=f"{key}_search"
        )

        visible = [
            name for name in options
            if search.replace(" ", "").lower()
            in name.replace(" ", "").lower()
        ]

        page_size = 24
        pages = max(1, (len(visible)+page_size-1)//page_size)

        page = min(st.session_state[page_key], pages-1)
        st.session_state[page_key] = page

        a, b, c = st.columns([1, 2, 1])

        with a:
            if st.button(
                "이전",
                key=f"{key}_prev",
                disabled=page == 0,
                width="stretch"
            ):
                st.session_state[page_key] -= 1
                st.rerun()

        with b:
            st.markdown(
                f"<center>{page+1} / {pages} PAGE</center>",
                unsafe_allow_html=True
            )

        with c:
            if st.button(
                "다음",
                key=f"{key}_next",
                disabled=page >= pages-1,
                width="stretch"
            ):
                st.session_state[page_key] += 1
                st.rerun()

        visible = visible[
            page*page_size:(page+1)*page_size
        ]

        if not visible:
            st.info("검색 결과가 없습니다.")

        for start in range(0, len(visible), 8):
            cols = st.columns(8)

            for col, name in zip(cols, visible[start:start+8]):
                with col:
                    active = name in selected

                    prefix = (
                        "perkcard_selected_"
                        if active else "perkcard_"
                    )

                    with st.container(
                        key=f"{prefix}{key}_{options.index(name)}"
                    ):
                        path = Path(str(images.get(name, "")))

                        if path.is_file():
                            render_perk(path, 100)
                        else:
                            st.caption("NO IMAGE")

                        if st.button(
                            name, help=descriptions.get(name, ""),
                            key=f"{key}_pick_{name}",
                            type="primary" if active else "secondary",
                            disabled=len(selected)>=4 and not active,
                            width="stretch"
                        ):
                            if active:
                                st.session_state[state].remove(name)
                            else:
                                st.session_state[state].append(name)

                            if len(st.session_state[state]) == 4:
                                st.session_state[opened] = False

                            st.rerun()

    return st.session_state[state].copy()


# 홈 화면
if menu == "홈":
    st.markdown(
        """
        <div class="dbd-hero">
            <div class="dbd-hero-label">
                DEAD BY DAYLIGHT · PERSONAL ANALYTICS
            </div>
            <div class="dbd-hero-title">DBD LAB</div>
            <div class="dbd-hero-description">
                안개 속에서 살아남은 모든 순간을 기록하다.
            </div>
            <div class="dbd-hero-line"></div>
        </div>
        """,
        unsafe_allow_html=True
    )

    import plotly.express as px
    import html

    st.markdown("""
    <style>
    .dbd-dashboard-insight {
        background: rgba(38,29,48,0.94);
        border: 1px solid #654c80;
        border-left: 4px solid #b58cdb;
        border-radius: 8px;
        padding: 18px;
        line-height: 1.8;
        margin: 10px 0;
    }

    .dbd-recent-result {
        flex: 1;
        min-width: 42px;
        text-align: center;
        padding: 12px 4px;
        border-radius: 5px;
        font-weight: bold;
        font-size: 14px;
    }

    .dbd-recent-timeline {
        display: flex;
        flex-wrap: wrap;
        gap: 7px;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)

    history = filtered.copy()

    history["_when"] = pd.to_datetime(
        history["date"].astype(str) + " " +
        history["time"].astype(str),
        errors="coerce"
    )

    history = history.sort_values(
        "_when",
        kind="stable",
        na_position="first"
    ).reset_index(drop=True)

    total = len(history)

    st.divider()
    st.subheader(f"{mode} 플레이 대시보드")
    st.caption("PERSONAL PERFORMANCE OVERVIEW")

    def dashboard_mean(data, column):

        values = pd.to_numeric(
            data[column], errors="coerce"
        ).dropna()

        return float(values.mean()) if len(values) else None

    def dashboard_format(value, suffix="", decimals=1):

        if value is None or pd.isna(value):
            return "-"

        return f"{value:.{decimals}f}{suffix}"

    def dashboard_time(value):

        if value is None or pd.isna(value):
            return "-"

        minutes, seconds = divmod(
            int(round(value)), 60
        )

        return f"{minutes}분 {seconds}초"

    def dashboard_portrait(name):

        path = Path(
            f"assets/characters/{name}.png"
        )

        if path.is_file():
            st.image(str(path), width=180)
        else:
            st.caption("캐릭터 이미지 없음")

    if mode == "생존자":

        valid = history[
            history["result"].isin(
                ["탈출", "희생", "사망"]
            )
        ].copy()

        valid["_score"] = (
            valid["result"] == "탈출"
        ).astype(float) * 100

        metric_name = "탈출률"
        metric_unit = "%"

    else:

        history["kills"] = pd.to_numeric(
            history["kills"],
            errors="coerce"
        )

        valid = history[
            history["kills"].between(0, 4)
        ].copy()

        valid["_score"] = valid["kills"]

        metric_name = "경기당 평균 킬"
        metric_unit = " K"

    overall = (
        float(valid["_score"].mean())
        if len(valid) else None
    )

    recent = valid.tail(10)

    recent_score = (
        float(recent["_score"].mean())
        if len(recent) else None
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("전체 경기", f"{total}회")

    if mode == "생존자":

        chase = dashboard_mean(valid, "chase")
        gen = dashboard_mean(valid, "generators")

        c2.metric(
            "전체 탈출률",
            dashboard_format(overall, "%")
        )

        c3.metric(
            "평균 추격 시간",
            dashboard_time(chase)
        )

        c4.metric(
            "평균 발전기 수리",
            dashboard_format(
                gen / 100 if gen is not None else None,
                "개", 2
            )
        )

    else:

        hooks = dashboard_mean(valid, "hooks")

        four_k = (
            float((valid["kills"] == 4).mean() * 100)
            if len(valid) else None
        )

        c2.metric(
            "경기당 평균 킬",
            dashboard_format(overall, " K")
        )

        c3.metric(
            "4킬 달성률",
            dashboard_format(four_k, "%")
        )

        c4.metric(
            "평균 갈고리",
            dashboard_format(hooks, "회")
        )

    if mode == "생존자":
        st.caption(
            f"성과 분석 대상: {len(valid)}경기 · "
            "연결 종료 경기 제외"
        )
    else:
        st.caption(
            f"성과 분석 대상: {len(valid)}경기"
        )

    st.divider()

    if total == 0:

        st.info(
            "경기 기록을 추가하면 분석 결과가 표시됩니다."
        )

    else:

        # 01. 성과 추이

        st.subheader("01. 플레이 성과 추이")
        st.caption("PERFORMANCE TREND")

        a, b = st.columns(2)

        a.metric(
            f"최근 {len(recent)}경기 {metric_name}",
            dashboard_format(
                recent_score, metric_unit
            )
        )

        b.metric(
            f"전체 경기 {metric_name}",
            dashboard_format(
                overall, metric_unit
            )
        )

        if len(valid) >= 3:

            trend = valid.copy()

            trend["경기"] = range(
                1, len(trend)+1
            )

            trend["이동평균"] = (
                trend["_score"]
                .rolling(10, min_periods=3)
                .mean()
            )

            fig = px.line(
                trend,
                x="경기",
                y="이동평균",
                markers=True,
                hover_data=["date", "character"]
            )

            fig.update_traces(
                line=dict(
                    color="#bd95e8",
                    width=3
                ),
                marker=dict(size=5),
                fill="tozeroy",
                fillcolor="rgba(167,117,220,0.10)"
            )

            fig.add_hline(
                y=overall,
                line_dash="dash",
                line_color="#88818f",
                annotation_text="전체 평균"
            )

            fig.update_layout(
                height=330,
                margin=dict(l=10,r=20,t=35,b=10),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font_color="#d8d2df",
                showlegend=False,
                hovermode="x unified",
                xaxis_title="누적 경기 수",
                yaxis_title=metric_name
            )

            fig.update_xaxes(
                showgrid=False
            )

            fig.update_yaxes(
                range=[0,100] if mode == "생존자"
                else [0,4],
                ticksuffix=metric_unit,
                gridcolor="rgba(255,255,255,0.07)"
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key=f"home_trend_{mode}"
            )

            st.caption(
                "최근 최대 10경기의 이동평균입니다. "
                "3경기째부터 표시하며, "
                "점선은 전체 경기 평균입니다."
            )

        else:
            st.info(
                "유효한 경기 기록이 3개 이상 쌓이면 "
                "성과 추이 그래프가 표시됩니다."
            )

        st.divider()

        # 02. 최근 경기 타임라인

        st.subheader("02. 최근 경기 결과")
        st.caption("RECENT MATCH TIMELINE")

        timeline = []

        for _, row in history.tail(10).iterrows():

            result = str(row["result"])

            if mode == "생존자":

                if result == "탈출":
                    text = "W"
                    bg = "#244638"
                    color = "#8be0b1"

                elif result in ["희생", "사망"]:
                    text = "L"
                    bg = "#48272e"
                    color = "#ef8995"

                else:
                    text = "DC" if result == "연결 종료" else "-"
                    bg = "#323038"
                    color = "#b5aebb"

            else:

                kills = row["kills"]

                if pd.isna(kills) or not 0 <= kills <= 4:
                    text = "-"
                    bg = "#323038"
                    color = "#b5aebb"

                else:
                    kills = int(kills)
                    text = f"{kills}K"

                    if kills >= 3:
                        bg = "#244638"
                        color = "#8be0b1"

                    elif kills == 2:
                        bg = "#443b28"
                        color = "#e0c58a"

                    else:
                        bg = "#48272e"
                        color = "#ef8995"

            tooltip = html.escape(
                f"{row['date']} | "
                f"{row['character']} | {result}",
                quote=True
            )

            timeline.append(
                f'<div class="dbd-recent-result" '
                f'title="{tooltip}" '
                f'style="background:{bg};color:{color};">'
                f'{text}</div>'
            )

        st.markdown(
            '<div class="dbd-recent-timeline">' +
            "".join(timeline) + '</div>',
            unsafe_allow_html=True
        )

        if mode == "생존자":
            st.caption(
                "W 탈출 · L 희생/사망 · DC 연결 종료 "
                "| 오른쪽이 가장 최근 경기"
            )
        else:
            st.caption(
                "K = 처치한 생존자 수 "
                "| 오른쪽이 가장 최근 경기"
            )

        st.divider()

        # 03. 주력 캐릭터 및 취약 대상 분석

        st.subheader("03. 나의 플레이 프로필")
        st.caption("PLAYER PROFILE")

        left, right = st.columns(2)

        character_stats = (
            history["character"]
            .dropna()
            .value_counts()
        )

        with left:

            with st.container(
                key=f"dashboard_main_{mode}",
                border=True
            ):

                st.markdown("#### 나의 주력 캐릭터")

                if len(character_stats):

                    main = str(character_stats.index[0])
                    main_count = int(character_stats.iloc[0])

                    dashboard_portrait(main)

                    st.markdown(f"### {main}")

                    st.caption(
                        f"{main_count}경기 · "
                        f"전체 사용 비중 "
                        f"{main_count/total*100:.1f}%"
                    )

                    main_data = valid[
                        valid["character"] == main
                    ]

                    if len(main_data):

                        main_score = (
                            main_data["_score"].mean()
                        )

                        st.metric(
                            metric_name,
                            dashboard_format(
                                main_score, metric_unit
                            )
                        )

                        st.caption(
                            f"성과 분석 표본: {len(main_data)}경기"
                        )

                else:
                    st.info("캐릭터 기록이 없습니다.")

        weak = None

        with right:

            with st.container(
                key=f"dashboard_weak_{mode}",
                border=True
            ):

                if mode == "생존자":

                    st.markdown("#### 가장 까다로운 상대")

                    stats = valid[
                        valid["opponent"].notna() &
                        ~valid["opponent"].isin(
                            ["", "-", "기타"]
                        )
                    ].groupby("opponent").agg(
                        count=("_score", "size"),
                        score=("_score", "mean")
                    )

                else:

                    st.markdown("#### 평균 킬이 낮은 맵")

                    stats = valid[
                        valid["map"].notna() &
                        ~valid["map"].isin(
                            ["", "-", "기타"]
                        )
                    ].groupby("map").agg(
                        count=("_score", "size"),
                        score=("_score", "mean")
                    )

                eligible = stats[
                    stats["count"] >= 5
                ].sort_values(
                    ["score", "count"],
                    ascending=[True, False]
                )

                if not eligible.empty:

                    weak = str(eligible.index[0])
                    weak_count = int(
                        eligible.iloc[0]["count"]
                    )
                    weak_score = float(
                        eligible.iloc[0]["score"]
                    )

                    if mode == "생존자":

                        dashboard_portrait(weak)

                    else:

                        map_data = pd.read_csv(
                            "data/maps_clean.csv",
                            keep_default_na=False
                        )

                        found = map_data[
                            map_data["name"] == weak
                        ]

                        if not found.empty:

                            path = Path(
                                found.iloc[0]["image"]
                            )

                            if path.is_file():
                                st.image(str(path), width=180)

                    st.markdown(f"### {weak}")

                    st.caption(
                        f"분석 대상 {weak_count}경기"
                    )

                    st.metric(
                        metric_name,
                        dashboard_format(
                            weak_score, metric_unit
                        )
                    )

                else:

                    st.info(
                        "동일 대상의 유효한 경기 기록이 "
                        "5개 이상 쌓이면 분석합니다."
                    )

                st.caption(
                    "최소 5경기 기준의 탐색적 분석입니다."
                )

        st.divider()

        # 04. 자동 분석 인사이트

        st.subheader("04. DBD LAB INSIGHT")
        st.caption("DATA-DRIVEN PERSONAL INSIGHT")

        insights = []

        if len(valid) < 10:

            insights.append(
                f"현재 분석 가능한 경기 기록은 "
                f"{len(valid)}개입니다. "
                "10경기 이상 기록하면 최근 성과를 "
                "보다 안정적으로 비교할 수 있습니다."
            )

        elif len(valid) < 20:

            insights.append(
                "최근 경기 성과가 계산되었습니다. "
                "20경기 이상 쌓이면 최근 10경기와 "
                "이전 10경기를 비교합니다."
            )

        else:

            previous_score = float(
                valid.iloc[-20:-10]["_score"].mean()
            )

            diff = recent_score - previous_score

            unit = "%p" if mode == "생존자" else " K"
            threshold = 5 if mode == "생존자" else 0.3

            if diff >= threshold:

                insights.append(
                    f"최근 10경기의 {metric_name}이 "
                    f"직전 10경기보다 "
                    f"{diff:.1f}{unit} 상승했습니다."
                )

            elif diff <= -threshold:

                insights.append(
                    f"최근 10경기의 {metric_name}이 "
                    f"직전 10경기보다 "
                    f"{abs(diff):.1f}{unit} 하락했습니다. "
                    "경기 메모와 상대 및 맵을 "
                    "함께 비교해 보세요."
                )

            else:

                insights.append(
                    f"최근 10경기의 {metric_name}이 "
                    "직전 10경기와 비슷한 수준입니다."
                )

        if weak:

            if mode == "생존자":

                insights.append(
                    f"{weak} 상대 경기의 탈출률이 "
                    "분석 가능한 상대 중 가장 낮습니다. "
                    "해당 상대의 경기 기록을 비교해 보세요."
                )

            else:

                insights.append(
                    f"{weak} 기록의 평균 킬이 "
                    "분석 가능한 맵 중 가장 낮습니다. "
                    "맵별 성과 차이를 확인해 보세요."
                )

        insight_text = "<br><br>".join(
            html.escape(x) for x in insights
        )

        st.markdown(
            '<div class="dbd-dashboard-insight">' +
            insight_text + '</div>',
            unsafe_allow_html=True
        )

        st.caption(
            "저장된 경기 데이터를 기반으로 한 "
            "규칙 기반 분석이며, "
            "성과 변화의 원인을 확정하지 않습니다."
        )

        st.divider()

        # 05. 최근 경기 표

        st.subheader("05. 최근 경기 기록")

        recent_table = history.tail(5).iloc[::-1].copy()

        if mode == "살인마":
            recent_table["result"] = recent_table["result"].replace({
                "0킬": "0K",
                "1킬": "1K",
                "2킬": "2K",
                "3킬": "3K",
                "4킬": "4K"
            })

        st.dataframe(
            recent_table[
                ["date", "time", "character", "map", "result"]
            ].rename(columns={
                "date": "날짜",
                "time": "시간",
                "character": "캐릭터",
                "map": "맵",
                "result": "경기 결과"
            }),
            hide_index=True,
            width="stretch"
        )


# 경기 기록
elif menu == "경기 기록":
    st.title("경기 기록하기")
    st.caption("NEW MATCH RECORD")
    st.divider()

    if mode == "생존자":
        left, right = st.columns(2)

        with left:
            picked_survivor = character_picker(
                survivors,
                "record_survivor",
                "생존자",
                "플레이 생존자"
            )

        with right:
            picked_killer = character_picker(
                killers,
                f"record_{mode}",
                "살인마",
                "상대 살인마"
            )

        picked_survivor = character_picker(
            survivors,
            "record_survivor",
            "생존자",
            "플레이 생존자",
            show_grid=True
        )

    else:
        picked_killer = character_picker(
            killers,
            f"record_{mode}",
            "살인마",
            "플레이 살인마"
        )

    picked_killer = character_picker(
        killers,
        f"record_{mode}",
        "살인마",
        "살인마 선택",
        show_grid=True
    )

    st.divider()

    selected_perks = perk_picker(
        perks,
        mode,
        f"record_perks_{mode}"
    )

    st.divider()

    selected_map = map_picker(f"record_map_{mode}")

    with st.form(f"match_form_{mode}"):

        col1, col2 = st.columns(2)

        with col1:
            date = st.date_input("플레이 날짜")
        with col2:
            time = st.time_input("플레이 시간")

        col1, col2 = st.columns(2)

        opponent = ""
        chase = 0
        generators = 0
        rescues = 0
        kills = 0
        hooks = 0
        party = "-"

        if mode == "생존자":
            with col1:
                character = picked_survivor
                st.write("플레이 생존자:", character)
            with col2:
                opponent = picked_killer
                st.write("상대 살인마:", opponent)
        else:
            character = picked_killer
            st.write("플레이 살인마:", character)


        perk_options = perks[
            perks["role"] == mode
        ]["name"].tolist()

        st.caption("선택한 퍽: " + (" / ".join(selected_perks) or "없음"))

        st.divider()
        st.subheader("경기 결과")

        if mode == "생존자":

            result = st.radio(
                "경기 결과",
                ["탈출", "희생", "사망", "연결 종료"],
                horizontal=True
            )

            party = st.radio(
                "파티 유형",
                ["솔큐", "2인큐", "3인큐", "4인큐"],
                horizontal=True
            )

            col1, col2, col3 = st.columns(3)

            chase = col1.number_input(
                "총 추격 시간 (초)",
                min_value=0, step=10
            )

            generator_count = col2.number_input(
                "발전기 수리 개수",
                min_value=0.0,
                value=0.0,
                step=0.5,
                format="%.2f",
                help="발전기 한 개 분량은 1.0, 절반은 0.5입니다."
            )

            generators = int(round(generator_count * 100))

            rescues = col3.number_input(
                "구조 횟수",
                min_value=0, step=1
            )

        else:

            kills = st.slider(
                "처치한 생존자 수", 0, 4, 0
            )

            hooks = st.number_input(
                "갈고리 횟수",
                min_value=0, max_value=12, step=1
            )

            result = f"{kills}킬"

        condition = st.select_slider(
            "플레이 컨디션",
            options=[
                "매우 나쁨", "나쁨", "보통",
                "좋음", "매우 좋음"
            ],
            value="보통"
        )

        memo = st.text_area(
            "경기 메모",
            placeholder="아쉬웠던 점이나 잘했던 점을 기록하세요."
        )

        submitted = st.form_submit_button(
            "경기 기록 저장",
            width="stretch",
            type="primary"
        )

    if submitted:

        new_match = {
            "id": str(uuid4()),
            "date": str(date),
            "time": str(time),
            "mode": mode,
            "character": character,
            "opponent": opponent,
            "map": selected_map or "기타",
            "perks": " | ".join(selected_perks),
            "result": result,
            "chase": chase,
            "generators": generators,
            "rescues": rescues,
            "kills": kills,
            "hooks": hooks,
            "party": party,
            "condition": condition,
            "memo": memo
        }

        pd.DataFrame([new_match]).to_csv(
            MATCH_FILE,
            mode="a",
            header=False,
            index=False,
            encoding="utf-8"
        )

        st.success("경기 기록이 저장되었습니다!")

# 경기 내역
elif menu == "경기 내역":
    st.title("나의 경기 내역")
    st.caption("MATCH HISTORY")
    if "notice" in st.session_state:
        st.success(st.session_state.pop("notice"))
    st.divider()

    if filtered.empty:
        st.info("아직 저장된 경기 기록이 없습니다.")
    else:


        display = filtered.drop(columns=["id"]).copy()

        display["generators"] = (
            pd.to_numeric(
                display["generators"],
                errors="coerce"
            ).fillna(0) / 100
        ).round(2)

        display = display.rename(columns={
            "date": "날짜",
            "time": "시간",
            "mode": "플레이 유형",
            "character": "캐릭터",
            "opponent": "상대 살인마",
            "map": "맵",
            "perks": "사용 퍽",
            "result": "결과",
            "chase": "추격 시간",
            "generators": "발전기 수리 개수",
            "rescues": "구조 횟수",
            "kills": "처치 수",
            "hooks": "갈고리 횟수",
            "party": "파티 유형",
            "condition": "컨디션",
            "memo": "메모"
        })

        history_view = st.radio(
            "보기 방식",
            ["카드 보기", "표 보기"],
            horizontal=True,
            key="history_view"
        )

        if history_view == "카드 보기":
            history_action = render_match_history(
                filtered, perks, mode
            )

            if history_action:
                action, target_id = history_action

                history_records = (
                    filtered.set_index("id")
                )

                history_manage_dialog(
                    action,
                    target_id,
                    history_records,
                    matches,
                    mode,
                    survivors,
                    killers,
                    maps,
                    perks,
                    MATCH_FILE
                )

        else:
            st.dataframe(
                display.iloc[::-1],
                hide_index=True,
                width="stretch"
            )

        if history_view == "표 보기":
            st.divider()
            st.subheader("경기 기록 관리")

            records = filtered.iloc[::-1].set_index("id")

            selected_id = st.selectbox(
                "수정하거나 삭제할 경기 선택",
                records.index.tolist(),
                format_func=lambda x: (
                    f"{records.loc[x, 'date']} | "
                    f"{records.loc[x, 'time']} | "
                    f"{records.loc[x, 'character']} | "
                    f"{records.loc[x, 'result']}"
                )
            )

            selected = records.loc[selected_id]

            edit_tab, delete_tab = st.tabs(
                ["기록 수정", "기록 삭제"]
            )

            with edit_tab:
                with st.form(f"edit_{selected_id}"):

                    edit_date = st.date_input(
                        "경기 날짜",
                        value=pd.to_datetime(
                            selected["date"]
                        ).date()
                    )

                    edit_time = st.time_input(
                        "경기 시간",
                        value=pd.to_datetime(
                            str(selected["time"])
                        ).time()
                    )

                    character_options = (
                        survivors if mode == "생존자"
                        else killers
                    )

                    character_options = list(dict.fromkeys(
                        character_options + [selected["character"]]
                    ))

                    edit_character = st.selectbox(
                        "캐릭터",
                        character_options,
                        index=character_options.index(
                            selected["character"]
                        )
                    )

                    map_options = list(dict.fromkeys(
                        maps + [selected["map"]]
                    ))

                    edit_map = st.selectbox(
                        "맵",
                        map_options,
                        index=map_options.index(selected["map"])
                    )

                    perk_options = perks[
                        perks["role"] == mode
                    ]["name"].tolist()

                    current_perks = (
                        str(selected["perks"]).split(" | ")
                        if pd.notna(selected["perks"])
                        else []
                    )

                    perk_options = list(dict.fromkeys(
                        perk_options + current_perks
                    ))

                    edit_perks = st.multiselect(
                        "사용한 퍽",
                        perk_options,
                        default=current_perks,
                        max_selections=4
                    )

                    updates = {}

                    if mode == "생존자":

                        opponent_options = list(dict.fromkeys(
                            killers + [selected["opponent"]]
                        ))

                        edit_opponent = st.selectbox(
                            "상대 살인마",
                            opponent_options,
                            index=opponent_options.index(
                                selected["opponent"]
                            )
                        )

                        results = [
                            "탈출", "희생", "사망", "연결 종료"
                        ]

                        edit_result = st.radio(
                            "경기 결과",
                            results,
                            index=results.index(selected["result"]),
                            horizontal=True
                        )

                        parties = [
                            "솔큐", "2인큐", "3인큐", "4인큐"
                        ]

                        edit_party = st.radio(
                            "파티 유형",
                            parties,
                            index=parties.index(selected["party"]),
                            horizontal=True
                        )

                        c1, c2, c3 = st.columns(3)

                        edit_chase = c1.number_input(
                            "추격 시간 (초)",
                            min_value=0,
                            value=int(selected["chase"])
                        )

                        edit_generator_count = c2.number_input(
                            "발전기 수리 개수",
                            min_value=0.0,
                            value=float(selected["generators"]) / 100,
                            step=0.5,
                            format="%.2f",
                            help="발전기 한 개 분량은 1.0, 절반은 0.5입니다."
                        )

                        edit_generators = int(
                            round(edit_generator_count * 100)
                        )

                        edit_rescues = c3.number_input(
                            "구조 횟수",
                            min_value=0,
                            value=int(selected["rescues"])
                        )

                        updates.update({
                            "opponent": edit_opponent,
                            "result": edit_result,
                            "party": edit_party,
                            "chase": edit_chase,
                            "generators": edit_generators,
                            "rescues": edit_rescues
                        })

                    else:
                        edit_kills = st.slider(
                            "처치 수", 0, 4,
                            int(selected["kills"])
                        )

                        edit_hooks = st.number_input(
                            "갈고리 횟수",
                            min_value=0,
                            max_value=12,
                            value=int(selected["hooks"])
                        )

                        updates.update({
                            "kills": edit_kills,
                            "hooks": edit_hooks,
                            "result": f"{edit_kills}킬"
                        })

                    conditions = [
                        "매우 나쁨", "나쁨", "보통",
                        "좋음", "매우 좋음"
                    ]

                    edit_condition = st.select_slider(
                        "플레이 컨디션",
                        options=conditions,
                        value=selected["condition"]
                    )

                    edit_memo = st.text_area(
                        "경기 메모",
                        value=str(selected["memo"])
                        if pd.notna(selected["memo"]) else ""
                    )

                    save_edit = st.form_submit_button(
                        "수정 내용 저장",
                        type="primary",
                        width="stretch"
                    )

                if save_edit:
                    updates.update({
                        "date": str(edit_date),
                        "time": str(edit_time),
                        "character": edit_character,
                        "map": edit_map,
                        "perks": " | ".join(edit_perks),
                        "condition": edit_condition,
                        "memo": edit_memo
                    })

                    for key, value in updates.items():
                        matches[key] = matches[key].astype(object)
                        matches.loc[
                            matches["id"] == selected_id, key
                        ] = value

                    matches.to_csv(
                        MATCH_FILE,
                        index=False,
                        encoding="utf-8-sig"
                    )

                    st.session_state["notice"] = "경기 기록이 수정되었습니다."
                    st.rerun()

            with delete_tab:
                st.warning(
                    "삭제한 경기 기록은 복구할 수 없습니다."
                )

                confirm = st.checkbox(
                    "선택한 경기 기록을 삭제하겠습니다.",
                    key=f"confirm_{selected_id}"
                )

                if st.button(
                    "경기 기록 삭제",
                    disabled=not confirm,
                    type="primary"
                ):
                    matches = matches[
                        matches["id"] != selected_id
                    ]

                    matches.to_csv(
                        MATCH_FILE,
                        index=False,
                        encoding="utf-8-sig"
                    )

                    st.session_state["notice"] = "경기 기록이 삭제되었습니다."
                    st.rerun()

        st.divider()

        st.download_button(
            "경기 기록 CSV 다운로드",
            data=filtered.to_csv(
                index=False
            ).encode("utf-8-sig"),
            file_name="dbd_matches.csv",
            mime="text/csv"
        )


elif menu == "플레이 패턴 분석":

    import plotly.express as px
    import plotly.graph_objects as go
    import html

    st.title("플레이 패턴 분석")
    st.caption("PLAY PATTERN ANALYTICS")
    st.divider()

    df = filtered.copy()

    if mode == "생존자":

        df = df[
            df["result"].isin(["탈출", "희생", "사망"])
        ].copy()

        df["score"] = (
            df["result"] == "탈출"
        ).astype(float) * 100

        metric = "탈출률"
        unit = "%"
        upper = 100

    else:

        df["kills"] = pd.to_numeric(
            df["kills"], errors="coerce"
        )

        df = df[df["kills"].between(0, 4)].copy()

        df["score"] = df["kills"]
        metric = "경기당 평균 킬"
        unit = " K"
        upper = 4

    if df.empty:
        st.info("분석 가능한 경기 기록이 없습니다.")
        st.stop()

    df["datetime"] = pd.to_datetime(
        df["date"].astype(str) + " " +
        df["time"].astype(str),
        errors="coerce"
    )

    df = df.sort_values(
        "datetime", kind="stable"
    )

    time_order = [
        "새벽 (00~06시)",
        "오전 (06~12시)",
        "오후 (12~18시)",
        "저녁 (18~24시)"
    ]

    weekdays = [
        "월요일", "화요일", "수요일",
        "목요일", "금요일", "토요일", "일요일"
    ]

    conditions = [
        "매우 나쁨", "나쁨", "보통",
        "좋음", "매우 좋음"
    ]

    df["시간대"] = pd.cut(
        df["datetime"].dt.hour,
        bins=[0, 6, 12, 18, 24],
        labels=time_order,
        right=False
    )

    df["요일"] = df["datetime"].dt.day_of_week.map(
        dict(enumerate(weekdays))
    )

    overall = float(df["score"].mean())

    min_sample = 5

    def summarize(column):

        data = df[
            df[column].notna()
        ].copy()

        data = data[
            ~data[column].astype(str).isin(["", "-", "기타"])
        ]

        return data.groupby(
            column, observed=True
        ).agg(
            성과=("score", "mean"),
            경기수=("score", "size")
        ).reset_index()

    def best_group(column):

        summary = summarize(column)

        eligible = summary[
            summary["경기수"] >= min_sample
        ]

        if eligible.empty:
            return None

        return eligible.sort_values(
            ["성과", "경기수"],
            ascending=[False, False]
        ).iloc[0]

    best_time = best_group("시간대")
    best_day = best_group("요일")

    # 핵심 요약 지표

    a, b, c, d = st.columns(4)

    a.metric(
        "분석 대상 경기",
        f"{len(df)}회"
    )

    b.metric(
        metric,
        f"{overall:.1f}{unit}"
    )

    c.metric(
        "성과가 높은 시간대",
        str(best_time["시간대"]).split(" ")[0]
        if best_time is not None else "-"
    )

    d.metric(
        "성과가 높은 요일",
        str(best_day["요일"])
        if best_day is not None else "-"
    )

    st.caption(
        "성과 비교는 항목별 최소 5경기 기준입니다. "
        "생존자 연결 종료 경기는 분석에서 제외합니다."
    )

    missing_dates = int(df["datetime"].isna().sum())

    if missing_dates:
        st.caption(
            f"날짜 또는 시간 정보가 잘못된 {missing_dates}경기는 "
            "시간 관련 분석에서 제외합니다."
        )

    if len(df) < 10:
        st.warning(
            "현재 경기 기록이 적습니다. "
            "분석 결과는 참고용으로 확인해주세요."
        )

    # 공통 그래프 스타일

    def style_chart(fig, height=330):

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#ddd5e4",
            height=height,
            margin=dict(l=15, r=15, t=30, b=20)
        )

        return fig

    def draw_chart(
        column, title, order=None,
        key=None, horizontal=False
    ):

        st.markdown(f"#### {title}")

        summary = summarize(column)

        if summary.empty:
            st.info("분석할 데이터가 없습니다.")
            return

        summary[column] = summary[column].astype(str)

        summary["표본"] = summary["경기수"].apply(
            lambda n: "참고용" if n < min_sample else "비교 대상"
        )

        summary["표시"] = summary.apply(
            lambda row:
                f"{row['성과']:.1f}{unit} · "
                f"{row['경기수']}회",
            axis=1
        )

        colors = [
            "#665870" if n < min_sample else "#a77ad4"
            for n in summary["경기수"]
        ]

        custom = summary[
            ["경기수", "표본"]
        ].to_numpy()

        if horizontal:

            fig = go.Figure(
                go.Bar(
                    x=summary["성과"],
                    y=summary[column],
                    orientation="h",
                    marker_color=colors,
                    text=summary["표시"],
                    textposition="outside",
                    customdata=custom,
                    hovertemplate=(
                        "%{y}<br>"
                        + metric + ": %{x:.1f}" + unit
                        + "<br>경기 수: %{customdata[0]}회"
                        + "<br>%{customdata[1]}"
                        + "<extra></extra>"
                    )
                )
            )

            fig.update_xaxes(
                range=[0, upper * 1.28],
                title=metric,
                ticksuffix=unit
            )

            fig.update_yaxes(
                categoryorder="total ascending"
            )

            fig.add_vline(
                x=overall,
                line_dash="dash",
                line_color="#8c8596"
            )

            height = max(330, len(summary) * 32 + 70)

        else:

            fig = go.Figure(
                go.Bar(
                    x=summary[column],
                    y=summary["성과"],
                    marker_color=colors,
                    text=summary["표시"],
                    textposition="outside",
                    customdata=custom,
                    hovertemplate=(
                        "%{x}<br>"
                        + metric + ": %{y:.1f}" + unit
                        + "<br>경기 수: %{customdata[0]}회"
                        + "<br>%{customdata[1]}"
                        + "<extra></extra>"
                    )
                )
            )

            fig.update_yaxes(
                range=[0, upper * 1.25],
                title=metric,
                ticksuffix=unit,
                gridcolor="rgba(255,255,255,0.07)"
            )

            if order:
                fig.update_xaxes(
                    categoryorder="array",
                    categoryarray=order
                )

            fig.add_hline(
                y=overall,
                line_dash="dash",
                line_color="#8c8596"
            )

            height = 330

        style_chart(fig, height)

        fig.update_traces(
            cliponaxis=False,
            textfont_size=11
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key=f"pattern_{mode}_{key or column}"
        )

        st.caption(
            "보라색: 5경기 이상 · 회보라색: 참고용 "
            "· 점선: 전체 평균"
        )

    # 01. 시간 및 요일 분석

    st.divider()
    st.subheader("01. 플레이 시간 분석")
    st.caption("WHEN DO I PLAY BEST?")

    a, b = st.columns(2)

    with a:
        draw_chart(
            "시간대",
            "시간대별 성과",
            time_order
        )

    with b:
        draw_chart(
            "요일",
            "요일별 성과",
            weekdays
        )

    # 02. 요일 × 시간대 히트맵

    st.divider()
    st.subheader("02. 요일 · 시간대별 교차 분석")
    st.caption("WEEKLY PERFORMANCE HEATMAP")

    heat = df.groupby(
        ["요일", "시간대"],
        observed=True
    ).agg(
        성과=("score", "mean"),
        경기수=("score", "size")
    ).reset_index()

    lookup = {
        (row["요일"], str(row["시간대"])): row
        for row in heat.to_dict("records")
    }

    z = []
    counts = []

    short_times = [
        "00~06시", "06~12시",
        "12~18시", "18~24시"
    ]

    for day in weekdays:

        z_row = []
        count_row = []

        for period in time_order:

            item = lookup.get((day, period))

            if item is None:
                z_row.append(None)
                count_row.append(0)
            else:
                z_row.append(float(item["성과"]))
                count_row.append(int(item["경기수"]))

        z.append(z_row)
        counts.append(count_row)

    fig = go.Figure(
        go.Heatmap(
            x=short_times,
            y=weekdays,
            z=z,
            customdata=counts,
            zmin=0,
            zmax=upper,
            colorscale=[
                [0.0, "#30253f"],
                [0.5, "#68488b"],
                [1.0, "#b58bdf"]
            ],
            xgap=5,
            ygap=5,
            hoverongaps=False,
            colorbar=dict(
                title=metric,
                ticksuffix=unit
            ),
            hovertemplate=(
                "%{y} · %{x}<br>"
                + metric + ": %{z:.1f}" + unit
                + "<br>경기 수: %{customdata}회"
                + "<extra></extra>"
            )
        )
    )

    for r, day in enumerate(weekdays):

        for c, period in enumerate(short_times):

            value = z[r][c]
            count = counts[r][c]

            if value is None:
                text = "—<br>미기록"
                color = "#77717e"

            else:
                mark = "*" if count < min_sample else ""

                text = (
                    f"<b>{value:.1f}{unit}{mark}</b>"
                    f"<br>{count}경기"
                )

                color = (
                    "#21152e"
                    if value >= upper * 0.8
                    else "#ffffff"
                )

            fig.add_annotation(
                x=period,
                y=day,
                text=text,
                showarrow=False,
                font=dict(
                    size=12,
                    color=color
                )
            )

    fig.update_yaxes(
        autorange="reversed"
    )

    fig.update_xaxes(
        side="top"
    )

    style_chart(fig, 440)

    st.plotly_chart(
        fig,
        width="stretch",
        key=f"pattern_heatmap_{mode}"
    )

    st.caption(
        "* 5경기 미만의 참고용 데이터입니다. "
        "미기록은 경기 기록이 없는 구간이며 "
        "성과 0과 다릅니다."
    )

    # 03. 컨디션 및 파티 유형

    st.divider()
    st.subheader("03. 플레이 환경별 성과")
    st.caption("PLAYING CONDITIONS")

    a, b = st.columns(2)

    with a:
        draw_chart(
            "condition",
            "컨디션별 성과",
            conditions
        )

    with b:

        if mode == "생존자":
            draw_chart(
                "party",
                "솔큐 · 다인큐 성과 비교",
                ["솔큐", "2인큐", "3인큐", "4인큐"]
            )
        else:
            draw_chart(
                "character",
                "살인마별 경기당 평균 킬"
            )

    # 04. 최근 경기 성과

    st.divider()
    st.subheader("04. 최근 경기 성과 변화")
    st.caption("RECENT PERFORMANCE TREND")

    recent = df[
        df["datetime"].notna()
    ].copy()

    recent["경기"] = range(
        1, len(recent)+1
    )

    recent["이동평균"] = recent["score"].rolling(
        5, min_periods=1
    ).mean()

    recent = recent.tail(30)

    if not recent.empty:

        fig = go.Figure()

        for column, label, color in [
            ("score", "개별 경기", "#695e77"),
            ("이동평균", "5경기 이동평균", "#bc91e4")
        ]:

            fig.add_trace(
                go.Scatter(
                    x=recent["경기"],
                    y=recent[column],
                    name=label,
                    mode="lines+markers",
                    line=dict(color=color, width=2),
                    marker=dict(size=5),
                    customdata=recent[
                        ["date", "character"]
                    ].to_numpy(),
                    hovertemplate=(
                        label + ": %{y:.1f}" + unit
                        + "<br>경기 날짜: %{customdata[0]}"
                        + "<br>캐릭터: %{customdata[1]}"
                        + "<extra></extra>"
                    )
                )
            )

        style_chart(fig, 350)

        fig.update_layout(
            hovermode="x unified",
            legend=dict(
                orientation="h",
                y=1.13
            ),
            xaxis_title="누적 경기 수",
            yaxis_title=metric
        )

        fig.update_yaxes(
            range=[0, upper * 1.05],
            ticksuffix=unit
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key=f"pattern_recent_{mode}"
        )

        st.caption(
            "최근 30경기를 표시하며, 이동평균은 "
            "각 시점의 최근 최대 5경기 평균입니다."
        )

    else:
        st.info("유효한 날짜와 시간 정보가 없습니다.")

    # 05. 상대 살인마 분석

    if mode == "생존자":

        st.divider()
        st.subheader("05. 상대 살인마별 성과")
        st.caption("KILLER MATCHUP ANALYSIS")

        draw_chart(
            "opponent",
            "상대 살인마별 탈출률",
            horizontal=True
        )


    # 07. 연승 및 연패 분석

    st.divider()
    st.subheader("06. 연속 경기 성과 분석")
    st.caption("WIN & LOSING STREAK ANALYSIS")

    sequence = filtered.copy()

    sequence["_when"] = pd.to_datetime(
        sequence["date"].astype(str) + " " +
        sequence["time"].astype(str),
        errors="coerce"
    )

    invalid_times = int(sequence["_when"].isna().sum())

    sequence = sequence.dropna(
        subset=["_when"]
    ).sort_values("_when", kind="stable")

    win_streak = 0
    loss_streak = 0
    max_win = 0
    max_loss = 0

    loss_runs = []
    streak_rows = []
    last_time = None

    for _, row in sequence.iterrows():

        now = row["_when"]

        if last_time is not None:
            gap = (now - last_time).total_seconds() / 60

            if gap > 120:
                if loss_streak:
                    loss_runs.append(loss_streak)

                win_streak = 0
                loss_streak = 0

        last_time = now
        result = str(row["result"])
        outcome = None
        score = None

        if mode == "생존자":
            if result == "탈출":
                outcome, score = "win", 100
            elif result in ["희생", "사망"]:
                outcome, score = "loss", 0

        else:
            kills = pd.to_numeric(
                row["kills"], errors="coerce"
            )

            if (
                result != "연결 종료"
                and pd.notna(kills)
                and 0 <= kills <= 4
            ):
                score = float(kills)

                if kills >= 3:
                    outcome = "win"
                elif kills <= 1:
                    outcome = "loss"
                else:
                    outcome = "neutral"

        if outcome is None:
            if loss_streak:
                loss_runs.append(loss_streak)

            win_streak = 0
            loss_streak = 0
            continue

        group = (
            "4회 이상" if loss_streak >= 4
            else f"{loss_streak}회"
        )

        streak_rows.append({
            "직전 연패": group,
            "성과": score
        })

        if outcome == "win":
            if loss_streak:
                loss_runs.append(loss_streak)

            win_streak += 1
            loss_streak = 0

        elif outcome == "loss":
            loss_streak += 1
            win_streak = 0

        else:
            if loss_streak:
                loss_runs.append(loss_streak)

            win_streak = 0
            loss_streak = 0

        max_win = max(max_win, win_streak)
        max_loss = max(max_loss, loss_streak)

    if loss_streak:
        loss_runs.append(loss_streak)

    avg_loss = (
        sum(loss_runs) / len(loss_runs)
        if loss_runs else 0
    )

    if win_streak:
        current_streak = f"{win_streak}연승"
    elif loss_streak:
        current_streak = f"{loss_streak}연패"
    else:
        current_streak = "-"

    a, b, c, d = st.columns(4)

    a.metric("최장 연승", f"{max_win}회")
    b.metric("최장 연패", f"{max_loss}회")
    c.metric("평균 연패 길이", f"{avg_loss:.1f}회")
    d.metric("마지막 연속 기록", current_streak)

    st.caption(
        "경기 간격이 2시간을 초과하거나 연결 종료가 "
        "발생하면 연속 기록을 초기화합니다."
    )

    if invalid_times:
        st.caption(
            f"날짜 또는 시간이 잘못된 {invalid_times}경기 제외"
        )

    if mode == "살인마":
        st.caption(
            "프로젝트 기준: 3~4킬 승리, "
            "2킬 중립, 0~1킬 패배"
        )

    st.markdown("#### 직전 연패 횟수에 따른 다음 경기 성과")

    advanced_insights = []

    if streak_rows:

        streak_data = pd.DataFrame(streak_rows)

        stats = streak_data.groupby(
            "직전 연패"
        ).agg(
            평균성과=("성과", "mean"),
            경기수=("성과", "size")
        ).reindex([
            "0회", "1회", "2회", "3회", "4회 이상"
        ]).dropna().reset_index()

        fig = go.Figure(go.Bar(
            x=stats["직전 연패"],
            y=stats["평균성과"],
            marker_color=[
                "#a77ad4" if n >= 5 else "#665870"
                for n in stats["경기수"]
            ],
            text=[
                f"{v:.1f}{unit} · {int(n)}회"
                for v, n in zip(
                    stats["평균성과"],
                    stats["경기수"]
                )
            ],
            textposition="outside",
            customdata=stats["경기수"],
            hovertemplate=(
                "직전 연패: %{x}<br>"
                + metric + ": %{y:.1f}" + unit
                + "<br>경기 수: %{customdata:.0f}회"
                + "<extra></extra>"
            )
        ))

        fig.add_hline(
            y=overall,
            line_dash="dash",
            line_color="#88818f"
        )

        style_chart(fig, 350)

        fig.update_yaxes(
            range=[0, upper * 1.25],
            ticksuffix=unit,
            title=metric
        )

        fig.update_traces(cliponaxis=False)

        st.plotly_chart(
            fig,
            width="stretch",
            key=f"streak_impact_{mode}"
        )

        st.caption(
            "현재 경기 이전의 연패 길이를 기준으로 분석합니다. "
            "0회는 새 플레이 구간의 첫 경기 또는 "
            "직전 경기가 패배가 아닌 경우입니다. "
            "5경기 미만은 참고용입니다."
        )

        baseline = streak_data[
            streak_data["직전 연패"] == "0회"
        ]

        after_losses = streak_data[
            streak_data["직전 연패"].isin(
                ["2회", "3회", "4회 이상"]
            )
        ]

        if len(baseline) >= 5 and len(after_losses) >= 5:

            before = baseline["성과"].mean()
            after = after_losses["성과"].mean()
            difference = after - before

            diff_unit = "%p" if mode == "생존자" else " K"

            advanced_insights.append(
                f"직전 연패가 없었던 경기의 {metric}은 "
                f"{before:.1f}{unit} ({len(baseline)}경기), "
                f"2연패 이상 이후에는 {after:.1f}{unit} "
                f"({len(after_losses)}경기)입니다. "
                f"성과 차이: {difference:+.1f}{diff_unit}"
            )

            threshold = 10 if mode == "생존자" else 0.5

            if difference <= -threshold:
                advanced_insights.append(
                    "연패 이후 성과가 낮게 관측됩니다. "
                    "잠시 휴식하거나 플레이 전략을 변경해 보세요."
                )

    else:
        st.info("연속 경기 분석 데이터가 부족합니다.")

    # 08. 플레이 기여도 분석

    if mode == "생존자":

        st.divider()
        st.subheader("07. 플레이 기여도 분석")
        st.caption("GAMEPLAY CONTRIBUTION ANALYSIS")

        df["발전기 개수"] = pd.to_numeric(
            df["generators"], errors="coerce"
        ) / 100

        df["추격 시간"] = pd.to_numeric(
            df["chase"], errors="coerce"
        )

        df["구조 횟수"] = pd.to_numeric(
            df["rescues"], errors="coerce"
        )

        gen_labels = [
            "1개 미만", "1~2개 미만",
            "2~3개 미만", "3개 이상"
        ]

        rescue_labels = [
            "0회", "1회", "2회", "3회 이상"
        ]

        chase_labels = [
            "1분 미만", "1~2분", "2~3분",
            "3~5분", "5분 이상"
        ]

        df["발전기 구간"] = pd.cut(
            df["발전기 개수"],
            bins=[0, 1, 2, 3, float("inf")],
            labels=gen_labels,
            right=False
        )

        df["구조 구간"] = pd.cut(
            df["구조 횟수"],
            bins=[0, 1, 2, 3, float("inf")],
            labels=rescue_labels,
            right=False
        )

        df["추격 구간"] = pd.cut(
            df["추격 시간"],
            bins=[0, 60, 120, 180, 300, float("inf")],
            labels=chase_labels,
            right=False
        )

        a, b = st.columns(2)

        with a:
            draw_chart(
                "발전기 구간",
                "발전기 수리 개수별 탈출률",
                gen_labels
            )

        with b:
            draw_chart(
                "구조 구간",
                "구조 횟수별 탈출률",
                rescue_labels
            )

        draw_chart(
            "추격 구간",
            "추격 시간별 탈출률",
            chase_labels
        )

        st.markdown("#### 컨디션별 평균 추격 시간")

        cc = df.groupby("condition").agg(
            평균추격시간=("추격 시간", "mean"),
            경기수=("추격 시간", "count")
        ).reindex(conditions).dropna(
            subset=["평균추격시간"]
        ).reset_index()

        if not cc.empty:

            fig = go.Figure(go.Bar(
                x=cc["condition"],
                y=cc["평균추격시간"],
                marker_color=[
                    "#a77ad4" if n >= 5 else "#665870"
                    for n in cc["경기수"]
                ],
                text=[
                    f"{v:.0f}초 · {int(n)}회"
                    for v, n in zip(
                        cc["평균추격시간"],
                        cc["경기수"]
                    )
                ],
                textposition="outside",
                customdata=cc["경기수"],
                hovertemplate=(
                    "컨디션: %{x}<br>"
                    "평균 추격: %{y:.1f}초<br>"
                    "경기 수: %{customdata:.0f}회"
                    "<extra></extra>"
                )
            ))

            style_chart(fig, 330)

            fig.update_yaxes(
                title="평균 추격 시간",
                ticksuffix="초",
                rangemode="tozero"
            )

            fig.update_traces(cliponaxis=False)

            st.plotly_chart(
                fig,
                width="stretch",
                key="condition_chase_analysis"
            )

    # 09. 상관관계 분석

    st.divider()
    st.subheader("플레이 지표 간 상관관계")
    st.caption("CORRELATION MATRIX")

    condition_score = df["condition"].map({
        "매우 나쁨": 1,
        "나쁨": 2,
        "보통": 3,
        "좋음": 4,
        "매우 좋음": 5
    })

    if mode == "생존자":
        correlation_data = pd.DataFrame({
            "추격 시간": df["추격 시간"],
            "발전기 수리": df["발전기 개수"],
            "구조 횟수": df["구조 횟수"],
            "컨디션": condition_score,
            "탈출 여부": df["score"] / 100
        })

        target = "탈출 여부"

    else:
        correlation_data = pd.DataFrame({
            "처치 수": pd.to_numeric(
                df["kills"], errors="coerce"
            ),
            "갈고리 횟수": pd.to_numeric(
                df["hooks"], errors="coerce"
            ),
            "컨디션": condition_score
        })

        target = "처치 수"

    corr = correlation_data.corr(
        method="pearson",
        min_periods=5
    )

    available = correlation_data.notna().astype(int)
    pair_counts = available.T.dot(available)

    if len(correlation_data) >= 5:

        labels = corr.columns.tolist()

        values = [
            [
                None if pd.isna(corr.loc[a, b])
                else float(corr.loc[a, b])
                for b in labels
            ]
            for a in labels
        ]

        fig = go.Figure(go.Heatmap(
            x=labels,
            y=labels,
            z=values,
            customdata=pair_counts.to_numpy(),
            zmin=-1,
            zmax=1,
            colorscale=[
                [0.0, "#b94e64"],
                [0.25, "#713a4c"],
                [0.5, "#29262e"],
                [0.75, "#674987"],
                [1.0, "#ae83dd"]
            ],
            xgap=5,
            ygap=5,
            hoverongaps=False,
            colorbar=dict(title="상관계수"),
            hovertemplate=(
                "%{x} × %{y}<br>"
                "상관계수: %{z:.3f}<br>"
                "유효 표본: %{customdata}경기"
                "<extra></extra>"
            )
        ))

        for a in labels:
            for b in labels:

                value = corr.loc[a, b]

                fig.add_annotation(
                    x=b,
                    y=a,
                    text="-" if pd.isna(value) else f"{value:.2f}",
                    showarrow=False,
                    font=dict(size=14, color="#ffffff")
                )

        fig.update_yaxes(autorange="reversed")
        fig.update_xaxes(side="top")

        style_chart(fig, 430)

        st.plotly_chart(
            fig,
            width="stretch",
            key=f"correlation_matrix_{mode}"
        )

        st.caption(
            "피어슨 상관계수: -1 ~ +1. "
            "표본이 5경기 미만이거나 값의 변동이 없으면 "
            "'-'로 표시합니다."
        )

        st.caption(
            "컨디션은 1~5점으로 변환하며, "
            "생존자는 탈출 1, 실패 0으로 분석합니다."
        )

        relations = corr[target].drop(
            labels=[target],
            errors="ignore"
        ).dropna()

        relations = relations[
            pair_counts.loc[relations.index, target] >= 10
        ]

        if not relations.empty:

            strongest = relations.abs().idxmax()
            value = float(relations[strongest])

            if abs(value) >= 0.3:

                direction = "양의" if value > 0 else "음의"

                advanced_insights.append(
                    f"{strongest}와 {target} 사이에 "
                    f"{direction} 상관관계가 관측됩니다. "
                    f"상관계수 r = {value:.2f}입니다. "
                    "다른 경기 환경과 함께 해석해야 합니다."
                )

    else:
        st.info(
            "5경기 이상부터 상관관계 분석을 제공합니다."
        )

    if not advanced_insights:
        advanced_insights.append(
            "현재 기록에서는 충분한 표본을 가진 "
            "뚜렷한 연패 패턴 또는 상관관계를 "
            "확인하기 어렵습니다."
        )

    # 06. 자동 인사이트

    st.divider()
    st.subheader("DBD LAB INSIGHT")
    st.caption("PERSONAL PLAY PATTERN REPORT")

    insights = list(advanced_insights)

    for column, label in [
        ("시간대", "플레이 시간대"),
        ("요일", "요일"),
        ("condition", "컨디션")
    ]:

        best = best_group(column)

        if best is not None:

            insights.append(
                f"{label} 비교에서 "
                f"'{best[column]}'의 성과가 가장 높습니다. "
                f"총 {int(best['경기수'])}경기, "
                f"{metric} {best['성과']:.1f}{unit}입니다."
            )

    if mode == "생존자":

        party_stats = summarize("party")

        solo = party_stats[
            (party_stats["party"] == "솔큐") &
            (party_stats["경기수"] >= min_sample)
        ]

        team = df[
            df["party"].isin(["2인큐", "3인큐", "4인큐"])
        ]

        if not solo.empty and len(team) >= min_sample:

            solo_rate = float(solo.iloc[0]["성과"])
            team_rate = float(team["score"].mean())

            diff = team_rate - solo_rate

            insights.append(
                f"솔큐 탈출률은 {solo_rate:.1f}%, "
                f"다인큐 탈출률은 {team_rate:.1f}%입니다. "
                f"다인큐와 솔큐의 차이는 {diff:+.1f}%p입니다."
            )

    if not insights:
        insights.append(
            "항목별 경기 기록을 5개 이상 수집하면 "
            "구체적인 플레이 패턴을 비교할 수 있습니다."
        )

    text = "<br><br>".join(
        html.escape(item) for item in insights
    )

    st.markdown(
        '<div style="background:#261d30;'
        'border:1px solid #654c80;'
        'border-left:4px solid #b58cdb;'
        'border-radius:8px;padding:18px;'
        'line-height:1.8;">'
        + text + '</div>',
        unsafe_allow_html=True
    )

    st.caption(
        "실제 기록에 대한 탐색적 분석입니다. "
        "시간대, 파티 유형, 컨디션이 성과 변화의 "
        "직접적인 원인이라고 단정할 수 없습니다."
    )



elif menu == "캐릭터 및 퍽 분석":

    import plotly.graph_objects as go
    from itertools import combinations

    st.title("캐릭터 및 퍽 분석")
    st.caption("CHARACTER · PERK · MAP ANALYTICS")
    st.divider()

    df = filtered.copy()

    if mode == "생존자":

        df = df[
            df["result"].isin(["탈출", "희생", "사망"])
        ].copy()

        df["score"] = (
            df["result"] == "탈출"
        ).astype(float) * 100

        metric = "탈출률"
        unit = "%"
        diff_unit = "%p"
        upper = 100

    else:

        df["kills"] = pd.to_numeric(
            df["kills"], errors="coerce"
        )

        df = df[df["kills"].between(0, 4)].copy()

        df["score"] = df["kills"]
        metric = "경기당 평균 킬"
        unit = " K"
        diff_unit = " K"
        upper = 4

    if df.empty:
        st.info("분석할 경기 기록이 없습니다.")
        st.stop()

    df = df.reset_index(drop=True)

    total = len(df)
    overall = float(df["score"].mean())

    for column in [
        "chase", "generators", "rescues", "hooks", "kills"
    ]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    # 퍽 데이터 정리: 순서 및 중복 제거

    df["_perks"] = df["perks"].fillna("").apply(
        lambda x: tuple(sorted(set(
            name.strip()
            for name in str(x).split("|")
            if name.strip()
        )))
    )

    perk_lookup = perks[
        perks["role"] == mode
    ].astype("string").fillna("").drop_duplicates("name").set_index(
        "name"
    ).to_dict("index")

    maps_data = pd.read_csv(
        "data/maps_clean.csv",
        keep_default_na=False
    )

    map_lookup = maps_data.set_index(
        "name"
    ).to_dict("index")

    map_aliases = {
        "까마귀의 둥지": "까마귀 둥지",
        "잊혀진 폐허": "잊혀진 유적지",
        "토바 착륙장": "토바 착륙"
    }

    realm_aliases = {
        "보르그": "대량 학살된 마을",
        "오토헤이븐 폐차장": "오토헤이븐 차량보관소",
        "레리 기념 연구소": "래리 기념 연구소",
        "버려진 묘지": "버림받은 묘지",
        "라쿤 시티 경찰서": "라쿤 시티"
    }

    known_realms = set(maps_data["realm"])

    def resolve_map(name):

        if pd.isna(name):
            return "미확인", None

        name = str(name).strip()

        name = map_aliases.get(name, name)

        if name in map_lookup:
            return map_lookup[name]["realm"], name

        realm = realm_aliases.get(name, name)

        if realm in known_realms:
            return realm, None

        return "미확인", None

    resolved = [
        resolve_map(name) for name in df["map"]
    ]

    df["지역"] = [x[0] for x in resolved]
    df["세부 맵"] = [x[1] for x in resolved]

    # 공통 분석 함수

    a, b, c = st.columns(3)

    a.metric("분석 대상 경기", f"{total}회")
    b.metric(metric, f"{overall:.1f}{unit}")

    c.metric(
        "사용 캐릭터",
        f"{df['character'].nunique()}명"
    )

    min_games = st.slider(
        "분석에 필요한 최소 경기 수",
        min_value=1,
        max_value=max(2, total),
        value=min(5, total),
        key=f"advanced_min_games_{mode}",
        help=(
            "예를 들어 5회로 설정하면 5경기 이상 사용한 "
            "캐릭터, 퍽, 퍽 조합 및 맵만 분석에 포함됩니다. "
            "적은 경기 수로 인해 분석 결과가 왜곡되는 것을 "
            "줄이기 위한 필터이며, 기존 기록은 삭제되지 않습니다."
        )
    )

    st.caption(
        "설정한 최소 경기 수 이상의 항목만 비교합니다. "
        "표본이 적을수록 결과의 변동성이 커질 수 있습니다."
    )

    if total < 10:
        st.warning("현재 경기 기록이 적어 분석 결과는 참고용입니다.")

    def analyze(data, column):

        data = data[data[column].notna()].copy()

        data = data[
            ~data[column].astype(str).isin(
                ["", "-", "기타", "미확인"]
            )
        ]

        summary = data.groupby(column).agg(
            경기수=("score", "size"),
            성과=("score", "mean")
        ).reset_index()

        summary = summary[
            summary["경기수"] >= min_games
        ].copy()

        summary["평균 대비"] = (
            summary["성과"] - overall
        )

        return summary.sort_values(
            ["성과", "경기수"],
            ascending=[False, False]
        )

    def show_image(path, width=120):

        path = Path(str(path))

        if path.is_file():
            st.image(str(path), width=width)
        else:
            st.caption("이미지 없음")

    def chart(data, column, title, value, key):

        st.markdown(f"#### {title}")

        if data.empty:
            st.info("최소 경기 수 조건에 해당하는 데이터가 없습니다.")
            return

        display = data.nlargest(
            15, value
        ).sort_values(value)

        suffix = "회" if value == "경기수" else unit

        fig = go.Figure(go.Bar(
            x=display[value],
            y=display[column],
            orientation="h",
            marker_color="#a77ad4",
            text=[
                f"{v:.0f}{suffix}"
                if value == "경기수"
                else f"{v:.1f}{suffix}"
                for v in display[value]
            ],
            textposition="outside",
            customdata=display["경기수"],
            hovertemplate=(
                "%{y}<br>"
                + ("사용 횟수" if value == "경기수" else metric)
                + ": %{x:.1f}" + suffix
                + "<br>경기 수: %{customdata}회"
                + "<extra></extra>"
            )
        ))

        if value == "성과":

            fig.add_vline(
                x=overall,
                line_dash="dash",
                line_color="#88818f"
            )

            fig.update_xaxes(
                range=[0, upper * 1.25],
                ticksuffix=unit
            )

        else:

            fig.update_xaxes(
                range=[
                    0,
                    max(1, display[value].max() * 1.25)
                ]
            )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=max(300, len(display)*36+65),
            margin=dict(l=15,r=30,t=15,b=20),
            font_color="#ddd5e4"
        )

        fig.update_traces(cliponaxis=False)

        fig.update_yaxes(
            categoryorder="total ascending",
            automargin=True
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key=f"advanced_{mode}_{key}"
        )

    def show_table(data, names):

        st.dataframe(
            data.rename(columns=names).round(2),
            hide_index=True,
            width="stretch"
        )

    def performance_cards(data, column, image_func, key):

        if data.empty:
            st.info("조건에 해당하는 경기 기록이 없습니다.")
            return

        cols = st.columns(3)

        for i, (_, row) in enumerate(
            data.head(3).iterrows()
        ):

            name = str(row[column])

            with cols[i]:

                with st.container(
                    border=True,
                    key=f"advanced_card_{key}_{mode}_{i}"
                ):

                    st.caption(f"TOP {i+1:02d}")

                    show_image(
                        image_func(name), width=140
                    )

                    st.markdown(f"**{name}**")
                    st.caption(f"{int(row['경기수'])}경기")

                    st.metric(
                        metric,
                        f"{row['성과']:.1f}{unit}",
                        delta=(
                            f"{row['평균 대비']:+.1f}{diff_unit}"
                        )
                    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "캐릭터 분석",
        "퍽 분석",
        "퍽 조합 분석",
        "맵 분석"
    ])

    # 01. 캐릭터 분석

    with tab1:

        character_stats = analyze(df, "character")

        st.subheader("나의 주력 캐릭터 TOP 3")
        st.caption("사용 경기 수 기준")

        most_used = character_stats.sort_values(
            ["경기수", "성과"],
            ascending=[False, False]
        )

        performance_cards(
            most_used,
            "character",
            lambda name: f"assets/characters/{name}.png",
            "character"
        )

        st.divider()

        a, b = st.columns(2)

        with a:
            chart(
                character_stats, "character",
                "캐릭터별 사용 횟수",
                "경기수", "character_count"
            )

        with b:
            chart(
                character_stats, "character",
                "캐릭터별 플레이 성과",
                "성과", "character_score"
            )

        if mode == "생존자":

            extra = df.groupby("character").agg(
                평균추격시간=("chase", "mean"),
                평균발전기수리개수=(
                    "generators",
                    lambda x: x.mean()/100
                ),
                평균구조횟수=("rescues", "mean")
            ).reset_index()

        else:

            extra = df.groupby("character").agg(
                평균갈고리횟수=("hooks", "mean"),
                평균킬수=("kills", "mean")
            ).reset_index()

        result_table = character_stats.merge(
            extra, on="character"
        )

        st.subheader("캐릭터별 상세 통계")

        show_table(result_table, {
            "character": "캐릭터",
            "성과": metric,
            "평균 대비": f"전체 평균 대비 ({diff_unit})",
            "평균추격시간": "평균 추격 시간 (초)"
        })

    # 02. 개별 퍽 분석

    with tab2:

        # 퍽 정보가 기록된 경기만 비교
        known = df[
            df["_perks"].map(len) > 0
        ].copy()

        perk_df = known.explode("_perks").rename(
            columns={"_perks": "perk"}
        )

        perk_stats = analyze(perk_df, "perk")

        all_perks = perk_df["perk"].dropna().astype(str)
        all_perks = all_perks[
            ~all_perks.isin(["", "-", "기타", "미확인"])
        ]

        total_perks = all_perks.nunique()
        included_perks = len(perk_stats)
        excluded_perks = total_perks - included_perks

        p1, p2, p3 = st.columns(3)

        p1.metric("전체 사용 퍽", f"{total_perks}개")
        p2.metric("분석 대상 퍽", f"{included_perks}개")
        p3.metric("분석 제외 퍽", f"{excluded_perks}개")

        st.caption(
            f"{min_games}경기 이상 사용한 퍽만 분석에 "
            "포함됩니다. 그래프는 상위 15개를 표시합니다."
        )

        st.divider()

        st.subheader("가장 많이 사용하는 퍽 TOP 3")

        performance_cards(
            perk_stats.sort_values(
                "경기수", ascending=False
            ),
            "perk",
            lambda name: perk_lookup.get(
                name, {}
            ).get("image", ""),
            "perk"
        )

        st.divider()

        a, b = st.columns(2)

        with a:
            chart(
                perk_stats, "perk",
                "퍽별 사용 횟수",
                "경기수", "perk_count"
            )

        with b:
            chart(
                perk_stats, "perk",
                "퍽별 사용 성과",
                "성과", "perk_score"
            )

        st.divider()
        st.subheader("퍽 사용 · 미사용 성과 비교")

        comparisons = []

        for _, row in perk_stats.iterrows():

            name = row["perk"]

            used_mask = known["_perks"].map(
                lambda names: name in names
            )

            used = known[used_mask]

            # 미사용은 퍽 4개가 모두 기록된 경기만 인정
            unused = known[
                ~used_mask &
                (known["_perks"].map(len) == 4)
            ]

            if (
                len(used) < min_games or
                len(unused) < min_games
            ):
                continue

            used_score = used["score"].mean()
            unused_score = unused["score"].mean()

            comparisons.append({
                "퍽": name,
                "사용 경기": len(used),
                "미사용 경기": len(unused),
                "사용 성과": used_score,
                "미사용 성과": unused_score,
                "성과 차이": used_score-unused_score
            })

        comparison = pd.DataFrame(comparisons)

        if not comparison.empty:

            comparison = comparison.sort_values(
                "성과 차이", ascending=False
            )

            chosen = st.selectbox(
                "비교할 퍽 선택",
                comparison["퍽"].tolist(),
                key=f"perk_comparison_{mode}"
            )

            selected = comparison[
                comparison["퍽"] == chosen
            ].iloc[0]

            a, b, c = st.columns([1, 2, 2])

            with a:

                show_image(
                    perk_lookup.get(
                        chosen, {}
                    ).get("image", ""),
                    width=100
                )

                st.markdown(f"**{chosen}**")

            b.metric(
                f"사용 시 {metric}",
                f"{selected['사용 성과']:.1f}{unit}"
            )

            c.metric(
                f"미사용 시 {metric}",
                f"{selected['미사용 성과']:.1f}{unit}"
            )

            fig = go.Figure(go.Bar(
                x=["사용", "미사용"],
                y=[
                    selected["사용 성과"],
                    selected["미사용 성과"]
                ],
                marker_color=["#a77ad4", "#62566e"],
                text=[
                    f"{selected['사용 성과']:.1f}{unit}",
                    f"{selected['미사용 성과']:.1f}{unit}"
                ],
                textposition="outside"
            ))

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                height=280,
                margin=dict(l=15,r=15,t=20,b=15)
            )

            fig.update_yaxes(
                range=[0, upper*1.2],
                ticksuffix=unit
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key=f"perk_compare_chart_{mode}"
            )

            st.caption(
                f"사용 {int(selected['사용 경기'])}경기 · "
                f"미사용 {int(selected['미사용 경기'])}경기 · "
                f"성과 차이 "
                f"{selected['성과 차이']:+.1f}{diff_unit}"
            )

            show_table(comparison, {
                "사용 성과": f"사용 {metric}",
                "미사용 성과": f"미사용 {metric}",
                "성과 차이": f"성과 차이 ({diff_unit})"
            })

        else:
            st.info(
                "사용 및 미사용 경기 수가 모두 "
                "최소 기준을 충족해야 비교할 수 있습니다."
            )

        st.caption(
            "미사용 집단은 퍽 4개가 모두 기록된 경기만 포함합니다. "
            "관측된 성과 차이는 퍽 자체의 효과를 입증하지 않습니다."
        )

        st.subheader("퍽별 상세 통계")

        perk_stats["사용률 (%)"] = (
            perk_stats["경기수"] / max(len(known), 1) * 100
        )

        show_table(perk_stats, {
            "perk": "퍽 이름",
            "성과": metric,
            "평균 대비": f"전체 평균 대비 ({diff_unit})"
        })

        st.caption(
            "사용률은 퍽 정보가 기록된 경기 기준입니다. "
            "한 경기에서 여러 퍽을 사용하므로 "
            "사용률의 합계는 100%를 초과할 수 있습니다."
        )

    # 03. 퍽 조합 분석

    with tab3:

        st.subheader("나에게 잘 맞는 퍽 조합")

        combo_size = st.radio(
            "분석할 조합",
            [2, 4],
            format_func=lambda n: f"퍽 {n}개 조합",
            horizontal=True,
            key=f"combo_size_{mode}"
        )

        combo_rows = []

        for _, row in df.iterrows():

            names = row["_perks"]

            if combo_size == 4 and len(names) != 4:
                continue

            for combo in combinations(names, combo_size):

                combo_rows.append({
                    "build": " | ".join(combo),
                    "score": row["score"]
                })

        combo_data = pd.DataFrame(
            combo_rows,
            columns=["build", "score"]
        )

        if combo_data.empty:

            st.info("분석할 퍽 조합 기록이 없습니다.")

        else:

            build_stats = analyze(
                combo_data, "build"
            )

            if not build_stats.empty:

                best = build_stats.iloc[0]

                with st.container(border=True):

                    st.caption("BEST OBSERVED BUILD")

                    st.markdown(
                        "#### 기록상 성과가 가장 높은 조합"
                    )

                    names = best["build"].split(" | ")

                    cols = st.columns(len(names))

                    for col, name in zip(cols, names):

                        with col:

                            show_image(
                                perk_lookup.get(
                                    name, {}
                                ).get("image", ""),
                                width=100
                            )

                            st.markdown(f"**{name}**")

                    a, b, c = st.columns(3)

                    a.metric(
                        "사용 경기",
                        f"{int(best['경기수'])}회"
                    )

                    b.metric(
                        metric,
                        f"{best['성과']:.1f}{unit}"
                    )

                    c.metric(
                        "전체 평균 대비",
                        f"{best['평균 대비']:+.1f}{diff_unit}"
                    )

                st.divider()

                chart(
                    build_stats,
                    "build",
                    "퍽 조합별 플레이 성과",
                    "성과",
                    f"build_{combo_size}"
                )

                show_table(build_stats, {
                    "build": "퍽 조합",
                    "성과": metric,
                    "평균 대비": f"전체 평균 대비 ({diff_unit})"
                })

            else:

                st.info(
                    "최소 사용 경기 수 기준을 만족하는 "
                    "퍽 조합이 없습니다."
                )

        if combo_size == 2:

            st.caption(
                "퍽 2개 조합은 두 퍽을 함께 사용한 경기의 "
                "성과입니다. 다른 퍽의 영향도 포함됩니다."
            )

        else:

            st.caption(
                "퍽 4개 조합은 동일한 네 개의 퍽을 "
                "사용한 경기끼리 비교합니다."
            )


    # 04. 지역 및 맵 분석

    with tab4:

        st.subheader("지역 · 세부 맵별 성과")

        map_level = st.radio(
            "분석 범위",
            ["지역별 분석", "세부 맵별 분석"],
            horizontal=True,
            key=f"advanced_map_level_{mode}"
        )

        if map_level == "지역별 분석":

            column = "지역"

            def map_image(name):

                found = maps_data[
                    maps_data["realm"] == name
                ]

                if found.empty:
                    return ""

                return found.iloc[0]["image"]

            st.caption("지역별 분석에서는 대표 맵 이미지를 사용합니다.")

        else:

            column = "세부 맵"

            def map_image(name):

                return map_lookup.get(
                    name, {}
                ).get("image", "")

            st.caption(
                "지역 이름만 기록한 이전 경기는 "
                "세부 맵 분석에서 제외합니다."
            )

        map_stats = analyze(df, column)

        recorded = df[
            df[column].notna() &
            (df[column] != "미확인")
        ]

        a, b = st.columns(2)

        a.metric(
            "맵 분석 가능 경기",
            f"{len(recorded)}회"
        )

        b.metric(
            "분석 가능한 맵 종류",
            f"{recorded[column].nunique()}개"
        )

        if not map_stats.empty:

            st.markdown("#### 기록상 성과가 높은 맵 TOP 3")

            performance_cards(
                map_stats,
                column,
                map_image,
                "map"
            )

            st.divider()

            st.markdown("#### 기록상 성과가 낮은 맵 TOP 3")

            performance_cards(
                map_stats.sort_values("성과"),
                column,
                map_image,
                "weak_map"
            )

            st.divider()

            chart(
                map_stats,
                column,
                "맵별 플레이 성과",
                "성과", "map_score"
            )

            chart(
                map_stats,
                column,
                "맵별 플레이 횟수",
                "경기수", "map_count"
            )

            show_table(map_stats, {
                "성과": metric,
                "평균 대비": f"전체 평균 대비 ({diff_unit})"
            })

        else:

            st.info(
                "선택한 분석 범위에서 최소 경기 수 "
                "기준을 충족하는 맵이 없습니다."
            )

    st.divider()

    st.caption(
        "DBD LAB · 저장된 개인 경기 기록 기반 탐색적 분석. "
        "모든 성과는 표본 수와 경기 환경을 함께 고려해야 합니다."
    )




elif menu == "퍽 추천":

    from itertools import combinations

    st.title("개인 맞춤 퍽 추천")
    st.caption("PERSONAL PERK BUILD GENERATOR")
    st.divider()

    st.write(
        "원하는 플레이 목표에 맞춰 "
        "개인 경기 기록 기반 퍽 조합을 추천합니다."
    )

    df = filtered.copy()

    def parse_perks(value):

        if pd.isna(value):
            return tuple()

        return tuple(sorted(set(
            name.strip()
            for name in str(value).split("|")
            if name.strip()
        )))

    df["_perks"] = df["perks"].map(parse_perks)

    used_builds = {
        names for names in df["_perks"]
        if len(names) == 4
    }

    if mode == "생존자":

        df = df[
            df["result"].isin(["탈출", "희생", "사망"])
        ].copy()

        df["score"] = (
            df["result"] == "탈출"
        ).astype(float) * 100

        goals = {
            "탈출률 중심": ("score", "%", 1),
            "어그로 중심": ("chase", "초", 1),
            "발전기 수리 중심": ("generators", "개", 0.01),
            "팀원 구조 중심": ("rescues", "회", 1)
        }

    else:

        df["kills"] = pd.to_numeric(
            df["kills"], errors="coerce"
        )

        df = df[
            df["kills"].isin([0, 1, 2, 3, 4]) &
            (df["result"] != "연결 종료")
        ].copy()

        df["_four_k"] = (
            df["kills"] == 4
        ).astype(float) * 100

        goals = {
            "처치 수 중심": ("kills", " K", 1),
            "갈고리 중심": ("hooks", "회", 1),
            "4킬 달성 중심": ("_four_k", "%", 1)
        }

    lookup = perks[
        perks["role"] == mode
    ].astype("string").fillna("").drop_duplicates(
        "name"
    ).set_index("name").to_dict("index")

    recorded = df[
        df["_perks"].map(len) > 0
    ].copy()

    a, b, c = st.columns(3)

    a.metric("분석 대상 경기", f"{len(df)}회")
    b.metric("퍽 기록 경기", f"{len(recorded)}회")
    c.metric("기존 퍽 조합", f"{len(used_builds)}개")

    st.divider()
    st.subheader("01. 플레이 목표 설정")
    st.caption("SELECT YOUR PLAYSTYLE")

    goal = st.selectbox(
        "원하는 플레이 스타일",
        list(goals),
        key=f"independent_goal_{mode}"
    )

    new_only = st.checkbox(
        "사용해 보지 않은 조합만 추천",
        value=True,
        key=f"independent_new_{mode}"
    )

    goal_col, unit, multiplier = goals[goal]

    recorded["_goal"] = pd.to_numeric(
        recorded[goal_col],
        errors="coerce"
    ) * multiplier

    recorded = recorded[
        recorded["_goal"].notna() &
        (recorded["_goal"] >= 0) &
        (recorded["_goal"] < float("inf"))
    ].copy()

    st.caption(
        "추천 조건: 유효한 퍽 기록 최소 10경기, "
        "개별 퍽 사용 최소 5경기. 고정 퍽은 예외입니다."
    )

    if len(recorded) < 10:

        st.info(
            "개인 맞춤 추천을 위한 경기 기록이 "
            "아직 부족합니다."
        )

        st.progress(min(len(recorded) / 10, 1.0))
        st.caption(f"추천 가능 기록 확보량: {len(recorded)}/10경기")
        st.stop()

    baseline = recorded["_goal"].mean()

    expanded = recorded.explode("_perks").rename(
        columns={"_perks": "perk"}
    )

    expanded = expanded[
        expanded["perk"].isin(lookup.keys())
    ]


    from collections import Counter
    import hashlib
    import re

    all_names = sorted(lookup.keys())

    st.markdown("#### 퍽 구성 조건")

    a, b = st.columns(2)

    with a:

        fixed = st.multiselect(
            "고정할 퍽",
            all_names,
            max_selections=4,
            placeholder="반드시 포함할 퍽 선택",
            key=f"fixed_perks_{mode}",
            help="선택한 퍽은 모든 추천 빌드에 포함됩니다."
        )

    with b:

        excluded = st.multiselect(
            "제외할 퍽",
            all_names,
            placeholder="추천받고 싶지 않은 퍽 선택",
            key=f"excluded_perks_{mode}",
            help="선택한 퍽은 추천 빌드에 포함되지 않습니다."
        )

    fixed_set = set(fixed)
    excluded_set = set(excluded)

    if fixed_set & excluded_set:

        st.warning(
            "같은 퍽을 고정 및 제외 목록에 "
            "동시에 선택할 수 없습니다."
        )
        st.stop()

    # 탈진 유발 퍽 중복 방지

    avoid_exhaustion = False
    exhaustion = set()

    if mode == "생존자":

        avoid_exhaustion = st.checkbox(
            "탈진 퍽 중복 방지",
            value=True,
            key="avoid_exhaustion_perks",
            help=(
                "탈진을 유발하는 것으로 분류된 퍽을 "
                "한 조합에 최대 1개만 포함합니다."
            )
        )

        exhaustion_ids = [
            "sprintburst",
            "lithe",
            "balancedlanding",
            "deadhard",
            "headon",
            "overcome",
            "smashhit",
            "backgroundplayer",
            "dramaturgy"
        ]

        detected = []

        for name, info in lookup.items():

            identity = re.sub(
                r"[^a-z0-9]",
                "",
                (
                    str(info.get("perk_id", "")) +
                    str(info.get("image", "")) +
                    str(info.get("game_image", ""))
                ).lower()
            )

            description = (
                str(info.get("clean_description", "")) +
                " " +
                str(info.get("description", ""))
            ).lower()

            description = re.sub(
                r"<[^>]+>", "", description
            )

            id_match = any(
                perk_id in identity
                for perk_id in exhaustion_ids
            )

            text_match = re.search(
                r"탈진\s*(?:상태\s*(?:이상\s*)?)?"
                r"(?:에\s*걸(?:린다|립니다|리게)|"
                r"가\s*(?:된다|됩니다)|"
                r"을\s*(?:유발|부여))|"
                r"you become exhausted|"
                r"causes (?:the )?exhausted status effect|"
                r"causes exhaustion",
                description
            )

            if id_match or text_match:
                detected.append(name)

        with st.expander("탈진 퍽 분류 확인 및 수정"):

            exhaustion = set(st.multiselect(
                "탈진 유발 퍽 목록",
                all_names,
                default=sorted(set(detected)),
                key="exhaustion_perk_list",
                help=(
                    "저장된 퍽 ID와 설명을 기반으로 "
                    "자동 분류한 목록입니다. "
                    "누락되거나 잘못 분류된 퍽은 직접 수정할 수 있습니다."
                )
            ))

            st.caption(
                "자동 분류는 모든 퍽의 효과를 "
                "완벽하게 판별하지는 않습니다."
            )

    if (
        avoid_exhaustion and
        len(fixed_set & exhaustion) > 1
    ):

        st.warning(
            "고정한 퍽에 탈진 퍽이 2개 이상 있습니다. "
            "고정 목록을 수정하거나 중복 방지를 해제해주세요."
        )
        st.stop()

    # 퍽별 개인 경기 성과 계산

    all_stats = expanded.groupby("perk").agg(
        경기수=("_goal", "size"),
        평균성과=("_goal", "mean")
    ).reindex(all_names)

    all_stats.index.name = "perk"

    all_stats["경기수"] = (
        all_stats["경기수"].fillna(0).astype(int)
    )

    all_stats["추천점수"] = (
        all_stats["평균성과"].fillna(baseline) *
        all_stats["경기수"] +
        baseline * 5
    ) / (all_stats["경기수"] + 5)

    candidates = all_stats.reset_index()

    # 고정 퍽은 사용 기록이 없어도 포함 가능

    candidates = candidates[
        (
            (candidates["경기수"] >= 5) |
            candidates["perk"].isin(fixed_set)
        ) &
        ~candidates["perk"].isin(excluded_set)
    ].copy()

    candidates = candidates.sort_values(
        ["추천점수", "경기수", "perk"],
        ascending=[False, False, True]
    )

    candidate_lookup = candidates.set_index(
        "perk"
    ).to_dict("index")

    free_candidates = candidates[
        ~candidates["perk"].isin(fixed_set)
    ].head(20)["perk"].tolist()

    remaining_slots = 4 - len(fixed_set)

    if len(free_candidates) < remaining_slots:

        st.info(
            "현재 고정 및 제외 조건에서 "
            "추천 가능한 퍽이 부족합니다."
        )

        st.stop()

    # 정확한 조합 사용 이력 확인

    build_counts = Counter(
        names
        for names in filtered["perks"].map(parse_perks)
        if len(names) == 4
    )

    all_builds = []

    for combo in combinations(
        free_candidates, remaining_slots
    ):

        combo = tuple(sorted(
            fixed_set | set(combo)
        ))

        if len(combo) != 4:
            continue

        if new_only and build_counts[combo] > 0:
            continue

        if (
            avoid_exhaustion and
            len(set(combo) & exhaustion) > 1
        ):
            continue

        points = sum(
            candidate_lookup[name]["추천점수"]
            for name in combo
        ) / 4

        all_builds.append((combo, points))

    all_builds.sort(
        key=lambda x: (-x[1], x[0])
    )

    st.divider()
    st.subheader("02. 개인 맞춤 추천 빌드")
    st.caption("PERSONAL PERK BUILDS")

    if not all_builds:

        st.info(
            "현재 설정을 모두 충족하는 조합이 없습니다. "
            "고정 퍽, 제외 퍽 또는 새로운 조합 추천 "
            "조건을 변경해보세요."
        )

        st.stop()

    # 다양성을 고려해 추천 빌드를 여러 묶음으로 구성

    pages = []
    already_recommended = set()

    max_overlap = max(2, len(fixed_set))

    for _ in range(10):

        page = []

        for combo, points in all_builds:

            if combo in already_recommended:
                continue

            if all(
                len(set(combo) & set(previous[0]))
                <= max_overlap
                for previous in page
            ):

                page.append((combo, points))
                already_recommended.add(combo)

            if len(page) == 3:
                break

        if not page:
            break

        pages.append(page)

    signature = hashlib.sha256(
        repr((
            mode,
            goal,
            new_only,
            sorted(fixed_set),
            sorted(excluded_set),
            avoid_exhaustion,
            sorted(exhaustion),
            pages
        )).encode("utf-8")
    ).hexdigest()[:16]

    state_key = f"perk_page_state_{mode}"
    signature_key = f"perk_page_signature_{mode}"

    if st.session_state.get(signature_key) != signature:

        st.session_state[signature_key] = signature
        st.session_state[state_key] = 0

    page_index = st.session_state.get(state_key, 0)

    if page_index >= len(pages):
        page_index = 0

    a, b = st.columns([2, 1])

    with a:

        if st.button(
            "다른 조합 추천받기",
            icon=":material/refresh:",
            width="stretch",
            disabled=len(pages) <= 1,
            key=f"refresh_perk_builds_{mode}"
        ):

            page_index = (page_index + 1) % len(pages)

            st.session_state[state_key] = page_index

    with b:

        st.caption(
            f"추천 묶음 {page_index+1}/{len(pages)}"
        )

    builds = pages[page_index]

    # 선택된 추천 묶음 전체 조건 검증

    for combo, points in builds:

        assert fixed_set.issubset(set(combo))
        assert not (excluded_set & set(combo))

        if new_only:
            assert build_counts[combo] == 0

        if avoid_exhaustion:
            assert len(set(combo) & exhaustion) <= 1

    if new_only:

        st.caption(
            f"현재 추천 빌드 {len(builds)}개 모두 "
            "동일 조합 사용 이력 0회"
        )

    if len(builds) < 3:

        st.caption(
            "현재 설정과 다양성 조건을 충족하는 "
            f"이 묶음의 조합은 {len(builds)}개입니다."
        )

    selected = st.radio(
        "추천 빌드 선택",
        list(range(len(builds))),
        format_func=lambda i: (
            f"빌드 {i+1} · NEW"
            if build_counts[builds[i][0]] == 0
            else f"빌드 {i+1} · 기존 조합"
        ),
        horizontal=True,
        key=f"final_build_{signature}_{page_index}"
    )

    build = builds[selected][0]

    with st.container(border=True):

        st.caption("RECOMMENDED PERK BUILD")
        st.markdown(f"### {goal} 추천 조합")

        exact_count = build_counts[build]

        if exact_count == 0:
            st.success("NEW BUILD · 기존 기록에 없는 조합")
        else:
            st.caption(
                f"기존에 {exact_count}회 사용했던 조합"
            )

        st.caption(f"동일한 퍽 4개 조합의 사용 기록: {exact_count}회")

        cols = st.columns(4)

        for col, name in zip(cols, build):

            with col:

                info = lookup[name]

                path = Path(str(info.get("image", "")))

                if path.is_file():
                    st.image(str(path), width=130)

                st.markdown(f"**{name}**")

                if name in fixed_set:
                    st.caption("고정 퍽")

                if name in exhaustion:
                    st.caption("탈진 유발 퍽")

                stats = candidate_lookup[name]

                st.caption(
                    f"사용 {int(stats['경기수'])}경기"
                )

                st.metric(
                    "개별 사용 시 평균",
                    (
                        f"{stats['평균성과']:.1f}{unit}"
                        if pd.notna(stats["평균성과"])
                        else "기록 없음"
                    )
                )

                with st.expander("퍽 설명"):

                    st.write(
                        info.get("clean_description", "") or
                        "등록된 설명이 없습니다."
                    )

        st.divider()

        st.markdown("#### 추천 퍽 구성")

        st.code(
            " + ".join(build),
            language=None
        )

    st.divider()
    st.subheader("03. 추천 근거")
    st.caption("RECOMMENDATION ANALYSIS")

    st.write(
        "선택한 플레이 목표에 대해 개별 퍽의 "
        "평균 성과와 사용 경기 수를 분석했습니다. "
        "표본이 적은 퍽은 전체 평균을 활용하여 "
        "추천 점수를 보정합니다."
    )

    a, b = st.columns(2)

    a.metric(
        "비교 대상 전체 평균",
        f"{baseline:.1f}{unit}"
    )

    b.metric(
        "추천 후보 퍽",
        f"{len(candidates)}개"
    )

    with st.expander("퍽별 추천 점수 상세 보기"):

        st.dataframe(
            candidates.rename(columns={
                "perk": "퍽 이름"
            }).round(2),
            hide_index=True,
            width="stretch"
        )

    st.caption(
        "개별 퍽의 관측 성과를 기반으로 "
        "고정 퍽과 최대 20개의 일반 후보에서 조합을 생성합니다. "
        "개별 사용 성과는 추천 조합의 예상 성과가 아닙니다. "
        "탈진 중복 방지는 자동 분류 목록을 기준으로 적용하며, 그 외 퍽 간 시너지 및 실제 보유 여부는 별도로 확인해야 합니다."
    )


elif menu == "맞춤형 리포트":

    import plotly.graph_objects as go
    from itertools import combinations
    from pathlib import Path

    st.title("맞춤형 플레이 리포트")
    st.caption("PERSONAL PERFORMANCE REPORT")
    st.divider()

    df = filtered.copy()

    if mode == "생존자":

        df = df[
            df["result"].isin(["탈출", "희생", "사망"])
        ].copy()

        df["score"] = (
            df["result"] == "탈출"
        ).astype(float) * 100

        metric = "탈출률"
        unit = "%"
        diff_unit = "%p"

    else:

        df["kills"] = pd.to_numeric(
            df["kills"], errors="coerce"
        )

        df = df[
            df["kills"].isin([0, 1, 2, 3, 4]) &
            (df["result"] != "연결 종료")
        ].copy()

        df["score"] = df["kills"]

        metric = "경기당 평균 킬"
        unit = " K"
        diff_unit = " K"

    if df.empty:
        st.info("분석할 경기 기록을 먼저 추가해주세요.")
        st.stop()

    df = df.reset_index(drop=True)

    for column in [
        "chase", "generators", "rescues",
        "kills", "hooks"
    ]:
        df[column] = pd.to_numeric(
            df[column], errors="coerce"
        )

    total = len(df)
    avg = float(df["score"].mean())

    df["_when"] = pd.to_datetime(
        df["date"].astype(str) + " " +
        df["time"].astype(str),
        errors="coerce"
    )

    df["_perks"] = df["perks"].fillna("").apply(
        lambda x: tuple(sorted(set(
            name.strip()
            for name in str(x).split("|")
            if name.strip()
        )))
    )

    perk_lookup = perks[
        perks["role"] == mode
    ].astype("string").fillna("").drop_duplicates(
        "name"
    ).set_index("name").to_dict("index")

    source_file = Path(
        str(globals().get("MATCH_FILE", ""))
    ).name

    if source_file == "demo_matches.csv":
        source_label = "발표용 가상 데이터"
    elif source_file == "matches.csv":
        source_label = "내 경기 기록"
    else:
        source_label = "현재 선택 데이터"

    report = [
        "DBD LAB | PERSONAL PERFORMANCE REPORT",
        f"분석 모드: {mode}",
        f"데이터: {source_label}",
        f"분석 대상: {total}경기",
        f"{metric}: {avg:.1f}{unit}",
        ""
    ]

    actions = []

    def add_report(title, message):

        report.append(title)
        report.append(message)
        report.append("")

    def section(number, title, subtitle):

        st.divider()
        st.subheader(f"{number}. {title}")
        st.caption(subtitle)

    def show_image(path, width=130):

        path = Path(str(path))

        if path.is_file():
            st.image(str(path), width=width)

    def summarize(data, column, minimum=5):

        data = data[data[column].notna()].copy()

        data = data[
            ~data[column].astype(str).isin(
                ["", "-", "기타", "미확인", "미기록"]
            )
        ]

        stats = data.groupby(column).agg(
            경기수=("score", "size"),
            성과=("score", "mean")
        ).reset_index()

        stats = stats[
            stats["경기수"] >= minimum
        ].copy()

        stats["평균 대비"] = stats["성과"] - avg

        return stats.sort_values(
            ["성과", "경기수"],
            ascending=[False, False]
        )

    def show_stats(stats, column, label):

        st.dataframe(
            stats.rename(columns={
                column: label,
                "성과": metric,
                "평균 대비": f"평균 대비 ({diff_unit})"
            }).round(2),
            hide_index=True,
            width="stretch"
        )


    def download_report():

        text = chr(10).join(
            report + [
                "",
                "분석 기준 및 한계",
                "개인 기록 기반 규칙 분석입니다.",
                "공식 게임 평균이나 통계적 유의성을 의미하지 않습니다.",
                "성과 차이는 인과관계를 입증하지 않습니다."
            ]
        )

        left, right = st.columns(2)

        with left:

            st.download_button(
                "TXT 리포트 다운로드",
                data=text.encode("utf-8-sig"),
                file_name=f"DBD_LAB_{mode}_report.txt",
                mime="text/plain",
                width="stretch",
                key=f"personal_report_download_{mode}"
            )

        with right:

            try:

                from report_pdf import create_report_pdf

                pdf_data = create_report_pdf(report)

                st.download_button(
                    "PDF 리포트 다운로드",
                    data=pdf_data,
                    file_name=f"DBD_LAB_{mode}_report.pdf",
                    mime="application/pdf",
                    width="stretch",
                    type="primary",
                    key=f"pdf_report_download_{mode}"
                )

            except Exception as error:

                st.warning(
                    f"PDF 생성 오류: {error}"
                )


    # 데이터 확보 현황

    a, b, c = st.columns(3)

    a.metric("분석 대상 경기", f"{total}회")
    b.metric(metric, f"{avg:.1f}{unit}")

    if total >= 30:
        data_status = "권장량 충족"
    elif total >= 10:
        data_status = "기초 분석 가능"
    else:
        data_status = "기록 수집 중"

    c.metric("데이터 확보 상태", data_status)

    st.progress(min(total / 30, 1.0))

    st.caption(
        f"{source_label} · 권장 기록 확보량 "
        f"{min(total, 30)}/30경기"
    )

    st.caption(
        "10경기부터 개인 분석을 제공하며 "
        "30경기는 프로젝트의 권장 기록 수입니다."
    )

    # 01. 플레이 프로필

    section(
        "01",
        "나의 플레이 프로필",
        "PERSONAL PLAYSTYLE PROFILE"
    )

    if mode == "생존자":

        chase = df["chase"].mean()
        gen = df["generators"].mean() / 100
        rescue = df["rescues"].mean()

        a, b, c = st.columns(3)

        a.metric(
            "평균 추격 시간",
            f"{chase:.0f}초" if pd.notna(chase) else "-"
        )

        b.metric(
            "평균 발전기 수리",
            f"{gen:.2f}개" if pd.notna(gen) else "-"
        )

        c.metric(
            "평균 구조 횟수",
            f"{rescue:.1f}회" if pd.notna(rescue) else "-"
        )

        add_report(
            "기초 플레이 지표",
            f"평균 추격 {chase:.0f}초 / "
            f"발전기 {gen:.2f}개 / "
            f"구조 {rescue:.1f}회"
        )

        profile_values = [chase, gen, rescue]

        if (
            total >= 10 and
            all(pd.notna(v) for v in profile_values) and
            all(
                df[col].count() >= 10
                for col in ["chase", "generators", "rescues"]
            )
        ):

            scores = {
                "어그로 중심형": chase / 120,
                "발전기 중심형": gen / 1.5,
                "팀 지원형": rescue / 2
            }

            highest = max(scores.values())
            lowest = min(scores.values())

            if highest <= 0:
                style = "유형 판단 보류"
            elif lowest >= highest * 0.85:
                style = "균형형"
            else:
                style = max(scores, key=scores.get)

            descriptions = {
                "어그로 중심형":
                    "추격 시간 지표가 상대적으로 두드러지는 플레이 유형입니다.",
                "발전기 중심형":
                    "발전기 수리 지표가 상대적으로 두드러지는 유형입니다.",
                "팀 지원형":
                    "팀원 구조 지표가 상대적으로 두드러지는 유형입니다.",
                "균형형":
                    "세 가지 기여 지표가 비교적 고르게 나타나는 유형입니다.",
                "유형 판단 보류":
                    "현재 기여도 기록만으로 유형을 판단하기 어렵습니다."
            }

            with st.container(border=True):

                st.caption("YOUR PLAYSTYLE")
                st.markdown(f"## {style}")
                st.write(descriptions[style])

            labels = [
                "추격", "발전기", "팀 지원"
            ]

            values = list(scores.values())

            fig = go.Figure()

            fig.add_trace(go.Scatterpolar(
                r=[1, 1, 1, 1],
                theta=labels + [labels[0]],
                name="자체 기준",
                line=dict(
                    color="#77717f",
                    dash="dash"
                )
            ))

            fig.add_trace(go.Scatterpolar(
                r=values + [values[0]],
                theta=labels + [labels[0]],
                fill="toself",
                fillcolor="rgba(167,122,212,0.25)",
                line=dict(color="#a77ad4", width=3),
                name="나의 플레이",
                hovertemplate=(
                    "%{theta}: 기준 대비 %{r:.2f}배"
                    "<extra></extra>"
                )
            ))

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                height=380,
                margin=dict(l=45,r=45,t=30,b=30),
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(
                        visible=True,
                        range=[
                            0,
                            max(1.5, highest * 1.15)
                        ],
                        gridcolor="#49404f"
                    ),
                    angularaxis=dict(
                        gridcolor="#49404f"
                    )
                ),
                legend=dict(
                    orientation="h",
                    y=-0.1
                )
            )

            st.plotly_chart(
                fig,
                width="stretch",
                key="report_playstyle_radar"
            )

            st.caption(
                "자체 기준: 추격 120초, 발전기 1.5개, "
                "구조 2회. 기준값은 각각 1로 정규화합니다. "
                "공식 게임 평균은 아닙니다."
            )

            add_report(
                "플레이 유형",
                style + " / " + descriptions[style]
            )

    else:

        hooks = df["hooks"].mean()
        four_k = (df["kills"] == 4).mean() * 100

        a, b, c = st.columns(3)

        a.metric("경기당 평균 킬", f"{avg:.1f} K")

        b.metric(
            "평균 갈고리",
            f"{hooks:.1f}회" if pd.notna(hooks) else "-"
        )

        c.metric("4킬 달성률", f"{four_k:.1f}%")

        add_report(
            "살인마 플레이 지표",
            f"평균 킬 {avg:.1f} K / "
            f"갈고리 {hooks:.1f}회 / "
            f"4킬 달성률 {four_k:.1f}%"
        )

        kill_counts = df["kills"].value_counts().reindex(
            [0, 1, 2, 3, 4],
            fill_value=0
        )

        fig = go.Figure(go.Bar(
            x=["0킬", "1킬", "2킬", "3킬", "4킬"],
            y=kill_counts.values,
            marker_color=[
                "#69536e", "#80658e", "#9470b2",
                "#a77ad4", "#c1a0e6"
            ],
            text=kill_counts.values,
            textposition="outside"
        ))

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=300,
            title="처치 수 분포",
            margin=dict(l=20,r=20,t=45,b=20)
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key="report_kill_distribution"
        )

    if total < 10:

        message = (
            "아직 개인 맞춤 분석을 위한 기록이 부족합니다. "
            f"현재 {total}경기이며 10경기부터 "
            "강점, 개선 방향 및 퍽 추천을 제공합니다."
        )

        st.info(message)
        add_report("분석 안내", message)
        download_report()
        st.stop()

    # 02. 강점 및 개선 방향

    section(
        "02",
        "나의 강점 및 개선 방향",
        "STRENGTHS & IMPROVEMENTS"
    )

    strengths = []
    improvements = []

    if mode == "생존자":

        if pd.notna(chase):

            if chase >= 120:
                strengths.append(
                    f"평균 추격 {chase:.0f}초: "
                    "추격 시간 자체 기준을 충족합니다."
                )
            else:
                improvements.append(
                    "판자와 창틀 위치를 파악하고 "
                    "추격 동선을 복기해보세요."
                )

        if pd.notna(gen):

            if gen >= 1.5:
                strengths.append(
                    f"평균 발전기 {gen:.2f}개: "
                    "발전기 수리 기준을 충족합니다."
                )
            else:
                improvements.append(
                    "추격받지 않는 시간의 발전기 수리 "
                    "기회를 점검해보세요."
                )

        if pd.notna(rescue):

            if rescue >= 2:
                strengths.append(
                    f"평균 구조 {rescue:.1f}회: "
                    "팀원 구조 기준을 충족합니다."
                )
            else:
                improvements.append(
                    "팀원 위치와 살인마 동선을 확인하고 "
                    "안전한 구조 기회를 찾아보세요."
                )

        if avg >= 50:
            strengths.append(
                f"기록된 경기의 {avg:.1f}%에서 탈출했습니다."
            )
        else:
            improvements.append(
                "탈출하지 못한 경기의 맵, 상대 살인마, "
                "추격 동선을 함께 복기해보세요."
            )

    else:

        if avg >= 3:
            strengths.append(
                f"경기당 평균 {avg:.1f} K를 기록하고 있습니다."
            )
        else:
            improvements.append(
                "발전기 견제와 추격 대상 변경 시점을 "
                "경기 메모에 기록해보세요."
            )

        if pd.notna(hooks):

            if hooks >= 8:
                strengths.append(
                    f"평균 갈고리 {hooks:.1f}회로 "
                    "프로젝트 기준을 충족합니다."
                )
            else:
                improvements.append(
                    "추격이 길어지는 상황에서 "
                    "다른 생존자나 발전기 견제 기회를 "
                    "점검해보세요."
                )

    a, b = st.columns(2)

    with a:

        st.markdown("#### STRENGTH · 강점")

        if strengths:
            for message in strengths:
                st.success(message)
        else:
            st.info("아직 자체 강점 기준을 충족한 항목이 없습니다.")

    with b:

        st.markdown("#### IMPROVE · 개선 방향")

        if improvements:
            for message in improvements:
                st.info(message)
        else:
            st.success("현재 패턴을 유지하며 기록을 더 쌓아보세요.")

    add_report(
        "강점",
        chr(10).join(strengths) or "추가 기록 필요"
    )

    add_report(
        "개선 방향",
        chr(10).join(improvements) or "현재 패턴 유지"
    )

    actions.extend(improvements[:2])

    st.caption(
        "강점 및 개선 방향은 프로젝트 자체 기준이며, "
        "추격이나 구조 횟수만으로 실력을 단정하지 않습니다."
    )

    # 03. 추천 플레이 시간대

    section(
        "03",
        "나에게 잘 맞는 플레이 시간대",
        "BEST PLAY TIME"
    )

    df["시간대"] = pd.cut(
        df["_when"].dt.hour,
        bins=[0, 6, 12, 18, 24],
        labels=["새벽", "오전", "오후", "저녁"],
        right=False
    )

    time_stats = summarize(
        df, "시간대", 5
    )

    if not time_stats.empty:

        best = time_stats.iloc[0]

        with st.container(border=True):

            st.caption("BEST OBSERVED TIME")
            st.markdown(f"## {best['시간대']}")

            a, b, c = st.columns(3)

            a.metric(
                metric,
                f"{best['성과']:.1f}{unit}"
            )

            b.metric(
                "분석 경기",
                f"{int(best['경기수'])}회"
            )

            c.metric(
                "전체 평균 대비",
                f"{best['평균 대비']:+.1f}{diff_unit}"
            )

        show_stats(
            time_stats, "시간대", "시간대"
        )

        message = (
            f"{best['시간대']} 시간대의 {metric}은 "
            f"{best['성과']:.1f}{unit}, "
            f"전체 평균 대비 "
            f"{best['평균 대비']:+.1f}{diff_unit}입니다. "
            f"표본 {int(best['경기수'])}경기."
        )

        add_report("추천 플레이 시간대", message)

        if best["평균 대비"] > 0:

            actions.append(
                f"가능하다면 {best['시간대']} 시간대에 "
                "플레이하며 성과를 추가로 비교해보세요."
            )

    else:

        st.info("시간대별 최소 5경기 이상의 기록이 필요합니다.")
        add_report("시간대 분석", "표본 부족")

    st.caption(
        "새벽 00~06시 / 오전 06~12시 / "
        "오후 12~18시 / 저녁 18~24시"
    )

    # 04. 개인 기록 기반 퍽 추천

    section(
        "04",
        "개인 맞춤 추천 퍽 조합",
        "PERSONAL PERK RECOMMENDATION"
    )

    complete = df[
        df["_perks"].map(len) == 4
    ].copy()

    complete["build"] = complete["_perks"].map(
        lambda names: " | ".join(names)
    )

    build_stats = summarize(
        complete, "build", 3
    )

    if not build_stats.empty:

        best = build_stats.iloc[0]
        names = best["build"].split(" | ")

        with st.container(border=True):

            st.caption("BEST RECORDED BUILD")

            st.markdown(
                "#### 기존 사용 조합 중 성과 1위"
            )

            cols = st.columns(4)

            for col, name in zip(cols, names):

                with col:

                    show_image(
                        perk_lookup.get(
                            name, {}
                        ).get("image", ""),
                        110
                    )

                    st.markdown(f"**{name}**")

            a, b, c = st.columns(3)

            a.metric(
                "사용 경기",
                f"{int(best['경기수'])}회"
            )

            b.metric(
                metric,
                f"{best['성과']:.1f}{unit}"
            )

            c.metric(
                "전체 평균 대비",
                f"{best['평균 대비']:+.1f}{diff_unit}"
            )

            if best["경기수"] < 5:
                st.caption(
                    "표본이 5경기 미만인 탐색적 추천입니다."
                )

            if best["평균 대비"] <= 0:
                st.caption(
                    "비교 가능한 조합 중 1위이지만 "
                    "전체 평균을 넘지는 않았습니다."
                )

        add_report(
            "추천 퍽 4개 조합",
            " + ".join(names) +
            f" / {int(best['경기수'])}경기 / "
            f"{metric} {best['성과']:.1f}{unit}"
        )

        if best["평균 대비"] > 0:

            actions.append(
                "기록상 성과가 높았던 퍽 조합을 "
                "다시 사용해 추가 표본을 확보해보세요: "
                + " + ".join(names)
            )

        with st.expander("다른 퍽 조합 성과 확인"):

            show_stats(
                build_stats,
                "build",
                "퍽 조합"
            )

    else:

        st.info(
            "동일한 퍽 4개 조합으로 최소 3경기 이상 "
            "기록해야 완성된 조합을 추천할 수 있습니다."
        )

        add_report(
            "추천 퍽 4개 조합",
            "동일 조합의 반복 사용 기록 부족"
        )

    # 2개 조합 보조 추천

    pair_rows = []

    for _, row in df.iterrows():

        for pair in combinations(
            row["_perks"], 2
        ):

            pair_rows.append({
                "pair": " | ".join(pair),
                "score": row["score"]
            })

    pair_data = pd.DataFrame(
        pair_rows,
        columns=["pair", "score"]
    )

    pair_stats = summarize(
        pair_data, "pair", 5
    )

    if not pair_stats.empty:

        best_pair = pair_stats.iloc[0]

        st.markdown("#### 함께 사용했을 때 성과가 높은 퍽")

        a, b = st.columns(2)

        pair_names = best_pair["pair"].split(" | ")

        for col, name in zip(
            [a, b], pair_names
        ):

            with col:

                show_image(
                    perk_lookup.get(
                        name, {}
                    ).get("image", ""),
                    90
                )

                st.markdown(f"**{name}**")

        st.caption(
            f"{int(best_pair['경기수'])}경기 · "
            f"{metric} {best_pair['성과']:.1f}{unit} · "
            f"전체 평균 대비 "
            f"{best_pair['평균 대비']:+.1f}{diff_unit}"
        )

        add_report(
            "성과 상위 퍽 2개 조합",
            best_pair["pair"] +
            f" / {int(best_pair['경기수'])}경기 / "
            f"{metric} {best_pair['성과']:.1f}{unit}"
        )

    st.caption(
        "기존에 사용한 조합의 관측 성과를 바탕으로 "
        "추천합니다. 퍽 자체의 효과나 최적 조합을 "
        "보장하지 않습니다."
    )

    # 05. 상대 또는 주력 캐릭터 분석

    section(
        "05",
        "상대 및 캐릭터 전략",
        "CHARACTER MATCHUP ANALYSIS"
    )

    if mode == "생존자":

        opponent_stats = summarize(
            df, "opponent", 5
        )

        if not opponent_stats.empty:

            hardest = opponent_stats.sort_values(
                ["성과", "경기수"],
                ascending=[True, False]
            ).iloc[0]

            name = hardest["opponent"]

            a, b = st.columns([1, 3])

            with a:

                show_image(
                    f"assets/characters/{name}.png",
                    150
                )

            with b:

                st.caption("LOWEST OBSERVED PERFORMANCE")
                st.markdown(f"## {name}")

                st.metric(
                    "상대 시 탈출률",
                    f"{hardest['성과']:.1f}%",
                    delta=(
                        f"{hardest['평균 대비']:+.1f}%p"
                    )
                )

                st.caption(
                    f"분석 표본 {int(hardest['경기수'])}경기"
                )

            if hardest["평균 대비"] < 0:

                message = (
                    f"{name} 상대 경기의 추격 동선, "
                    "특수 능력 대응, 부상 및 "
                    "다운 상황을 경기 메모와 함께 "
                    "복기해보세요."
                )

                st.info(message)
                actions.append(message)

            else:

                st.caption(
                    "비교 대상 중 탈출률이 가장 낮지만 "
                    "전체 평균보다 낮지는 않습니다."
                )

            add_report(
                "상대 성과 분석",
                f"{name} / "
                f"{hardest['성과']:.1f}% / "
                f"{int(hardest['경기수'])}경기"
            )

            with st.expander("상대 살인마별 전체 비교"):

                show_stats(
                    opponent_stats,
                    "opponent",
                    "살인마"
                )

        else:

            st.info(
                "동일 살인마 상대 기록이 "
                "5경기 이상 필요합니다."
            )

            add_report("상대 살인마 분석", "표본 부족")

    else:

        killer_stats = summarize(
            df, "character", 5
        )

        if not killer_stats.empty:

            best = killer_stats.iloc[0]
            name = best["character"]

            a, b = st.columns([1, 3])

            with a:

                show_image(
                    f"assets/characters/{name}.png",
                    150
                )

            with b:

                st.caption("BEST OBSERVED KILLER")
                st.markdown(f"## {name}")

                st.metric(
                    metric,
                    f"{best['성과']:.1f} K",
                    delta=f"{best['평균 대비']:+.1f} K"
                )

                st.caption(
                    f"{int(best['경기수'])}경기 기준"
                )

            add_report(
                "추천 살인마",
                f"{name} / "
                f"평균 {best['성과']:.1f} K"
            )

            show_stats(
                killer_stats,
                "character",
                "살인마"
            )

        else:

            st.info("살인마별 최소 5경기 이상의 기록이 필요합니다.")

    # 06. 맵 전략

    section(
        "06",
        "맵별 취약점 분석",
        "MAP PERFORMANCE STRATEGY"
    )

    map_data = pd.read_csv(
        "data/maps_clean.csv",
        keep_default_na=False
    )

    map_lookup = map_data.drop_duplicates(
        "name"
    ).set_index("name").to_dict("index")

    map_aliases = {
        "까마귀의 둥지": "까마귀 둥지",
        "잊혀진 폐허": "잊혀진 유적지",
        "토바 착륙장": "토바 착륙"
    }

    realm_aliases = {
        "보르그": "대량 학살된 마을",
        "오토헤이븐 폐차장": "오토헤이븐 차량보관소",
        "레리 기념 연구소": "래리 기념 연구소",
        "버려진 묘지": "버림받은 묘지",
        "라쿤 시티 경찰서": "라쿤 시티"
    }

    known_realms = set(map_data["realm"])

    def resolve_realm(name):

        if pd.isna(name):
            return None

        name = str(name).strip()
        name = map_aliases.get(name, name)

        if name in map_lookup:
            return map_lookup[name]["realm"]

        name = realm_aliases.get(name, name)

        if name in known_realms:
            return name

        return None

    def resolve_detail(name):

        if pd.isna(name):
            return None

        name = str(name).strip()
        name = map_aliases.get(name, name)

        if name in map_lookup:
            return name

        return None

    df["지역"] = df["map"].map(resolve_realm)
    df["세부 맵"] = df["map"].map(resolve_detail)

    map_level = st.radio(
        "맵 분석 범위",
        ["지역", "세부 맵"],
        horizontal=True,
        key=f"report_map_level_{mode}"
    )

    map_stats = summarize(
        df, map_level, 5
    )

    if not map_stats.empty:

        worst = map_stats.sort_values(
            ["성과", "경기수"],
            ascending=[True, False]
        ).iloc[0]

        name = worst[map_level]

        if map_level == "지역":

            found = map_data[
                map_data["realm"] == name
            ]

            image = (
                found.iloc[0]["image"]
                if not found.empty else ""
            )

        else:

            image = map_lookup.get(
                name, {}
            ).get("image", "")

        a, b = st.columns([1, 2])

        with a:
            show_image(image, 230)

        with b:

            st.caption("LOWEST MAP PERFORMANCE")
            st.markdown(f"## {name}")

            st.metric(
                metric,
                f"{worst['성과']:.1f}{unit}",
                delta=(
                    f"{worst['평균 대비']:+.1f}{diff_unit}"
                )
            )

            st.caption(
                f"{int(worst['경기수'])}경기 기준"
            )

        if worst["평균 대비"] < 0:

            if mode == "생존자":

                message = (
                    f"{name}의 주요 건물, 창틀, 판자 및 "
                    "발전기 위치를 익혀보세요."
                )

            else:

                message = (
                    f"{name}의 발전기 배치와 "
                    "추격 시간이 길어지는 구역을 "
                    "복기해보세요."
                )

            st.info(message)
            actions.append(message)

        else:

            st.caption(
                "비교 대상 중 가장 낮은 성과이지만 "
                "전체 평균보다 낮지는 않습니다."
            )

        add_report(
            f"{map_level}별 성과 분석",
            f"{name} / {worst['성과']:.1f}{unit} / "
            f"{int(worst['경기수'])}경기"
        )

        with st.expander("맵별 전체 성과 확인"):

            show_stats(
                map_stats,
                map_level,
                map_level
            )

    else:

        st.info(
            "선택한 맵 분석 범위에서 "
            "최소 5경기 이상의 기록이 필요합니다."
        )

        add_report("맵 분석", "표본 부족")

    st.caption(
        "지역만 기록된 경기는 세부 맵 분석에서 제외합니다. "
        "지역 분석에서는 대표 맵 이미지를 표시합니다."
    )

    # 07. 연패 이후 성과 분석

    section(
        "07",
        "연패 및 휴식 전략",
        "LOSING STREAK MANAGEMENT"
    )

    sequence = filtered.copy()

    sequence["_when"] = pd.to_datetime(
        sequence["date"].astype(str) + " " +
        sequence["time"].astype(str),
        errors="coerce"
    )

    sequence = sequence.dropna(
        subset=["_when"]
    ).sort_values("_when", kind="stable")

    loss_streak = 0
    longest = 0
    last_time = None

    normal_scores = []
    after_loss_scores = []

    for _, row in sequence.iterrows():

        now = row["_when"]

        if last_time is not None:

            if (
                now - last_time
            ).total_seconds() > 7200:

                loss_streak = 0

        last_time = now
        result = str(row["result"])

        if mode == "생존자":

            if result == "탈출":
                score = 100
                lost = False

            elif result in ["희생", "사망"]:
                score = 0
                lost = True

            else:
                loss_streak = 0
                continue

        else:

            score = pd.to_numeric(
                row["kills"],
                errors="coerce"
            )

            if (
                result == "연결 종료" or
                pd.isna(score) or
                score not in [0, 1, 2, 3, 4]
            ):
                loss_streak = 0
                continue

            lost = score <= 1

        if loss_streak == 0:
            normal_scores.append(score)

        elif loss_streak >= 2:
            after_loss_scores.append(score)

        if lost:
            loss_streak += 1
        else:
            loss_streak = 0

        longest = max(longest, loss_streak)

    a, b = st.columns(2)

    a.metric("최장 연패", f"{longest}회")
    b.metric("마지막 기록 기준 연패", f"{loss_streak}회")

    add_report(
        "연패 기록",
        f"최장 연패 {longest}회 / "
        f"마지막 기록 기준 {loss_streak}회"
    )

    if (
        len(normal_scores) >= 5 and
        len(after_loss_scores) >= 5
    ):

        normal = sum(normal_scores)/len(normal_scores)

        after = (
            sum(after_loss_scores) /
            len(after_loss_scores)
        )

        diff = after - normal

        a, b, c = st.columns(3)

        a.metric(
            "직전 연패 없음",
            f"{normal:.1f}{unit}"
        )

        b.metric(
            "2연패 이상 이후",
            f"{after:.1f}{unit}"
        )

        c.metric(
            "성과 차이",
            f"{diff:+.1f}{diff_unit}"
        )

        st.caption(
            f"직전 연패 없음 {len(normal_scores)}경기 / "
            f"2연패 이상 이후 {len(after_loss_scores)}경기"
        )

        fig = go.Figure(go.Bar(
            x=["직전 연패 없음", "2연패 이상 이후"],
            y=[normal, after],
            marker_color=["#a77ad4", "#69536e"],
            text=[
                f"{normal:.1f}{unit}",
                f"{after:.1f}{unit}"
            ],
            textposition="outside"
        ))

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            height=280,
            margin=dict(l=15,r=15,t=20,b=20)
        )

        fig.update_yaxes(
            range=[
                0,
                120 if mode == "생존자" else 4.8
            ],
            ticksuffix=unit
        )

        st.plotly_chart(
            fig,
            width="stretch",
            key=f"report_streak_chart_{mode}"
        )

        threshold = (
            10 if mode == "생존자" else 0.5
        )

        if diff <= -threshold:

            message = (
                "연패 이후 성과가 낮아지는 경향이 "
                "관측되었습니다. 2연패 이상 이어질 때 "
                "잠시 쉬거나 경기 전략을 점검해보세요."
            )

            st.warning(message)
            actions.append(message)

        else:

            message = (
                "현재 기록에서는 연패 이후 뚜렷한 "
                "성과 하락 기준이 충족되지 않았습니다."
            )

            st.info(message)

        add_report(
            "연패 이후 성과",
            f"직전 연패 없음 {normal:.1f}{unit} / "
            f"2연패 이상 이후 {after:.1f}{unit} / "
            f"차이 {diff:+.1f}{diff_unit} / "
            + message
        )

    else:

        st.info(
            "연패 여부에 따른 성과를 비교하려면 "
            "각 집단에 최소 5경기 이상 필요합니다."
        )

        add_report(
            "연패 영향 분석",
            "비교 집단 표본 부족"
        )

    st.caption(
        "경기 간격이 2시간을 초과하거나 "
        "연결 종료가 발생하면 연패 기록을 초기화합니다. "
        "날짜 또는 시간이 유효하지 않은 기록은 제외합니다."
    )

    if mode == "살인마":

        st.caption(
            "살인마 연패 기준: 0~1킬. "
            "2킬 이상이면 연패가 종료됩니다."
        )

    # 08. 종합 행동 전략

    section(
        "08",
        "다음 경기를 위한 맞춤 전략",
        "YOUR NEXT GAME PLAN"
    )

    actions = list(dict.fromkeys(actions))

    if not actions:

        actions = [
            "현재 플레이 패턴을 유지하면서 "
            "경기 기록과 메모를 추가해보세요."
        ]

    with st.container(border=True):

        st.caption("DBD LAB PERSONAL INSIGHT")

        st.markdown("### 개인 데이터 기반 행동 계획")

        for i, message in enumerate(
            actions, start=1
        ):

            st.markdown(f"**STRATEGY {i:02d}**")
            st.write(message)

            if i < len(actions):
                st.divider()

    add_report(
        "종합 행동 전략",
        chr(10).join(
            f"{i}. {message}"
            for i, message in enumerate(
                actions, start=1
            )
        )
    )

    st.divider()

    st.subheader("종합 리포트 저장")

    st.caption(
        "현재 분석 결과를 TXT 또는 PDF 파일로 저장할 수 있습니다."
    )

    download_report()

    st.caption(
        "DBD LAB · 개인 경기 기록을 활용한 "
        "규칙 기반 맞춤형 플레이 분석 서비스. "
        "추천 결과는 탐색적 분석이며 "
        "경기 성과 향상을 보장하지 않습니다."
    )


else:
    st.title(menu)
    st.info("개발 예정인 기능입니다.")
