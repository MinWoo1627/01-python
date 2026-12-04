"""
My To-Do — Streamlit + JSON 파일 입출력으로 만든 투두 리스트

실행:  streamlit run my_todo_list.py
데이터: 이 파일과 같은 폴더의 todos.json 에 저장됩니다.
"""

import json
import uuid
from datetime import date, datetime
from pathlib import Path

import streamlit as st

# ─────────────────────────────────────────────
# 상수
# ─────────────────────────────────────────────
# __file__ 기준으로 경로를 잡아서, 어느 폴더에서 실행해도 같은 파일을 쓰게 합니다.
TODO_FILE = Path(__file__).parent / "todos.json"

CATEGORIES = ["업무", "공부", "개인", "기타"]
PRIORITIES = ["높음", "보통", "낮음"]
PRIORITY_ORDER = {"높음": 0, "보통": 1, "낮음": 2}
CATEGORY_ICONS = {"업무": "💼", "공부": "📚", "개인": "🏠", "기타": "📌"}
WEEKDAYS = ["월", "화", "수", "목", "금", "토", "일"]


# ═════════════════════════════════════════════
# 1. 파일 입출력 (Model) — UI와 완전히 분리
# ═════════════════════════════════════════════
def normalize_todo(raw: dict) -> dict | None:
    """파일에서 읽은 항목 하나를 앱이 쓰는 형태로 정리합니다.
    필드가 빠져 있거나 값이 이상하면 기본값으로 채우고, 제목이 없으면 버립니다."""
    if not isinstance(raw, dict):
        return None
    title = str(raw.get("title", "")).strip()
    if not title:
        return None

    due = raw.get("due")
    try:
        due = date.fromisoformat(due).isoformat() if due else None
    except (TypeError, ValueError):
        due = None

    return {
        "id": str(raw.get("id") or uuid.uuid4().hex),
        "title": title,
        "category": raw.get("category") if raw.get("category") in CATEGORIES else "기타",
        "priority": raw.get("priority") if raw.get("priority") in PRIORITIES else "보통",
        "due": due,  # "YYYY-MM-DD" 문자열 또는 None
        "done": bool(raw.get("done", False)),
        "created_at": str(raw.get("created_at") or datetime.now().isoformat(timespec="seconds")),
    }


def parse_todos(text: str) -> list[dict]:
    """JSON 문자열 → 할 일 리스트. 형식이 틀리면 ValueError를 냅니다."""
    data = json.loads(text)  # 깨진 JSON이면 json.JSONDecodeError(ValueError의 하위 클래스)
    if not isinstance(data, list):
        raise ValueError("JSON 최상위가 리스트가 아닙니다.")
    todos = [t for t in (normalize_todo(item) for item in data) if t]

    # id가 겹치면 새로 발급 (위젯 key 충돌 방지)
    seen = set()
    for t in todos:
        if t["id"] in seen:
            t["id"] = uuid.uuid4().hex
        seen.add(t["id"])
    return todos


def load_todos(path: Path = TODO_FILE) -> list[dict]:
    """[불러오기] todos.json을 읽어 리스트로 돌려줍니다.
    파일이 없음 / 비어 있음 / 깨짐 → 에러 없이 빈 리스트로 시작합니다."""
    try:
        text = path.read_text(encoding="utf-8")  # 한글 깨짐 방지: utf-8
    except FileNotFoundError:
        return []  # 처음 실행: 파일이 아직 없음
    except OSError:
        return []  # 권한 문제 등 읽기 실패

    if not text.strip():
        return []  # 빈 파일

    try:
        return parse_todos(text)
    except ValueError:
        return []  # 깨진 JSON 또는 잘못된 구조


def save_todos(todos: list[dict], path: Path = TODO_FILE) -> None:
    """[저장하기] 리스트를 todos.json에 씁니다.
    임시 파일에 먼저 쓴 뒤 교체해서, 저장 도중 꺼져도 기존 파일이 깨지지 않게 합니다."""
    tmp_path = path.with_suffix(".json.tmp")
    tmp_path.write_text(
        json.dumps(todos, ensure_ascii=False, indent=2),  # ensure_ascii=False: 한글을 그대로 저장
        encoding="utf-8",
    )
    tmp_path.replace(path)


def todos_to_json(todos: list[dict]) -> str:
    """백업 다운로드용 JSON 문자열."""
    return json.dumps(todos, ensure_ascii=False, indent=2)


# ═════════════════════════════════════════════
# 2. 상태 관리 (session_state) + 콜백
# ═════════════════════════════════════════════
# Streamlit은 위젯을 건드릴 때마다 스크립트 전체를 위에서부터 다시 실행합니다(rerun).
# - 파일은 앱을 처음 열 때 한 번만 읽고, 이후에는 st.session_state["todos"]를 씁니다.
# - 체크박스/삭제 버튼은 on_change/on_click "콜백"으로 처리합니다.
#   콜백은 rerun "전에" 실행되므로, 화면이 그려질 때 이미 데이터가 바뀌어 있습니다.
#   → "두 번 눌러야 반영되는" 버그가 생기지 않습니다.
def init_state() -> None:
    if "todos" not in st.session_state:
        st.session_state.todos = load_todos()  # 서버를 켜면 파일에서 다시 읽어옴
    st.session_state.setdefault("flash", None)
    st.session_state.setdefault("uploader_key", 0)


def persist() -> None:
    """현재 상태를 파일에 저장. 데이터를 바꾼 직후 항상 호출합니다."""
    save_todos(st.session_state.todos)


def find_todo(todo_id: str) -> dict | None:
    return next((t for t in st.session_state.todos if t["id"] == todo_id), None)


def flash(kind: str, message: str) -> None:
    """다음 화면에 한 번 보여줄 알림 메시지."""
    st.session_state.flash = (kind, message)


def clear_widget_state() -> None:
    """복원 등으로 목록이 통째로 바뀌었을 때, 예전 체크박스 상태가 남지 않게 지웁니다."""
    for key in list(st.session_state.keys()):
        if isinstance(key, str) and key.startswith("done_"):
            del st.session_state[key]


def on_add() -> None:
    title = st.session_state.new_title.strip()
    if not title:
        flash("warning", "할 일 제목을 입력해 주세요.")
        return
    due = st.session_state.new_due
    st.session_state.todos.append({
        "id": uuid.uuid4().hex,
        "title": title,
        "category": st.session_state.new_category,
        "priority": st.session_state.new_priority,
        "due": due.isoformat() if due else None,
        "done": False,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    })
    persist()
    # 입력칸 비우기 (콜백 안에서는 위젯 값을 직접 바꿀 수 있음)
    st.session_state.new_title = ""
    st.session_state.new_due = None
    flash("success", f"'{title}' 추가했어요.")


def on_toggle(todo_id: str) -> None:
    todo = find_todo(todo_id)
    if todo:
        todo["done"] = st.session_state[f"done_{todo_id}"]
        persist()


def on_delete(todo_id: str) -> None:
    st.session_state.todos = [t for t in st.session_state.todos if t["id"] != todo_id]
    st.session_state.pop(f"done_{todo_id}", None)
    persist()
    flash("info", "삭제했어요.")


def on_clear_done() -> None:
    before = len(st.session_state.todos)
    for t in st.session_state.todos:
        if t["done"]:
            st.session_state.pop(f"done_{t['id']}", None)
    st.session_state.todos = [t for t in st.session_state.todos if not t["done"]]
    persist()
    flash("info", f"완료된 항목 {before - len(st.session_state.todos)}개를 정리했어요.")


# ═════════════════════════════════════════════
# 3. 화면 (View)
# ═════════════════════════════════════════════
CSS = """
<style>
/* 전체 여백 & 폰트 */
.block-container { padding-top: 2.5rem; padding-bottom: 4rem; max-width: 760px; }
html, body, [class*="css"] { font-family: "Pretendard", -apple-system, "Segoe UI", sans-serif; }
#MainMenu, footer { visibility: hidden; }

/* 제목 영역 */
.app-title { font-size: 2.1rem; font-weight: 700; letter-spacing: -0.02em; margin: 0; }
.app-sub { opacity: .55; margin: .2rem 0 1.6rem; font-size: .95rem; }

/* 요약 metric 카드 */
[data-testid="stMetric"] {
  background: rgba(127,127,127,.05);
  border: 1px solid rgba(127,127,127,.16);
  border-radius: 14px; padding: 14px 18px;
}
[data-testid="stMetricLabel"] { opacity: .65; }

/* 할 일 카드: st.container(key="card_...")에 붙는 클래스로 스타일링 */
div[class*="st-key-card_"] {
  border: 1px solid rgba(127,127,127,.18);
  border-radius: 14px;
  padding: 12px 14px 10px;
  background: rgba(127,127,127,.03);
  box-shadow: 0 1px 2px rgba(0,0,0,.04), 0 4px 14px rgba(0,0,0,.04);
  transition: box-shadow .15s ease, transform .15s ease;
}
div[class*="st-key-card_"]:hover {
  box-shadow: 0 2px 4px rgba(0,0,0,.06), 0 8px 22px rgba(0,0,0,.07);
  transform: translateY(-1px);
}
/* 마감 지난 미완료 항목: 왼쪽 빨간 띠 + 연한 붉은 배경 */
div[class*="st-key-card_overdue_"] {
  border-left: 4px solid #e5484d;
  background: rgba(229,72,77,.06);
}
/* 완료 항목: 전체를 연하게 */
div[class*="st-key-card_done_"] { opacity: .6; }

/* 카드 안 텍스트 */
.todo-title { font-size: 1.02rem; font-weight: 600; line-height: 1.45; margin: 0 0 6px; word-break: break-word; }
.todo-title.done { text-decoration: line-through; opacity: .55; font-weight: 500; }
.todo-meta { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; font-size: .78rem; }

/* 배지 */
.badge { display: inline-block; padding: 2px 9px; border-radius: 999px; font-weight: 600; font-size: .74rem; line-height: 1.6; }
.p-high { background: rgba(229,72,77,.14);  color: #e5484d; }
.p-mid  { background: rgba(245,158,11,.16); color: #d97706; }
.p-low  { background: rgba(16,185,129,.15); color: #059669; }
.cat    { background: rgba(127,127,127,.12); }
.due    { background: rgba(59,130,246,.12); color: #3b82f6; }
.due-today   { background: rgba(245,158,11,.16); color: #d97706; }
.due-overdue { background: #e5484d; color: #fff; }

/* 버튼 & 입력창 정렬 */
.stButton > button, [data-testid="stPopover"] button {
  border-radius: 10px; padding: .25rem .6rem; min-height: 2.2rem;
}
[data-testid="stForm"] { border-radius: 14px; border: 1px solid rgba(127,127,127,.18); }
div[data-testid="stCheckbox"] { padding-top: .35rem; }
.stProgress > div > div { border-radius: 999px; }
.empty { text-align: center; opacity: .5; padding: 2.5rem 0; }
</style>
"""

PRIORITY_CLASS = {"높음": "p-high", "보통": "p-mid", "낮음": "p-low"}


def esc(text: str) -> str:
    """사용자가 입력한 글자를 HTML로 안전하게 표시 (태그가 실행되지 않게)."""
    return (text.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace('"', "&quot;"))


def due_info(todo: dict) -> tuple[str, str] | None:
    """마감일 배지의 (CSS 클래스, 문구)."""
    if not todo["due"]:
        return None
    d = date.fromisoformat(todo["due"])
    label = f"{d.month}/{d.day} ({WEEKDAYS[d.weekday()]})"
    if todo["done"]:
        return "due", f"📅 {label}"
    diff = (d - date.today()).days
    if diff < 0:
        return "due-overdue", f"⚠ {label} · {-diff}일 지남"
    if diff == 0:
        return "due-today", f"⏰ 오늘 마감"
    return "due", f"📅 {label} · D-{diff}"


def is_overdue(todo: dict) -> bool:
    return (not todo["done"]) and bool(todo["due"]) and date.fromisoformat(todo["due"]) < date.today()


def render_sidebar() -> dict:
    """사이드바: 필터·검색 + 백업/복원. 선택된 필터 값을 돌려줍니다."""
    with st.sidebar:
        st.markdown("### 🔎 필터 & 검색")
        keyword = st.text_input("키워드 검색", placeholder="제목으로 검색", key="f_keyword")
        status = st.radio("상태", ["전체", "진행중", "완료"], horizontal=True, key="f_status")
        categories = st.multiselect("카테고리", CATEGORIES, default=CATEGORIES, key="f_category")
        priorities = st.multiselect("우선순위", PRIORITIES, default=PRIORITIES, key="f_priority")

        st.divider()
        st.markdown("### 💾 백업 & 복원")

        # [백업] 현재 목록을 JSON 파일로 다운로드
        st.download_button(
            "⬇️ todos.json 다운로드",
            data=todos_to_json(st.session_state.todos).encode("utf-8"),
            file_name=f"todos_backup_{date.today():%Y%m%d}.json",
            mime="application/json",
            use_container_width=True,
        )

        # [복원] 업로드한 JSON으로 목록을 교체
        # 업로더는 rerun해도 파일을 계속 들고 있으므로, 버튼을 눌렀을 때만 복원하고
        # 복원 후에는 key를 바꿔 업로더를 비웁니다.
        uploaded = st.file_uploader(
            "JSON 파일로 복원", type=["json"],
            key=f"uploader_{st.session_state.uploader_key}",
        )
        if uploaded is not None:
            st.caption("⚠️ 복원하면 현재 목록이 업로드한 내용으로 바뀝니다.")
            if st.button("📂 이 파일로 복원", use_container_width=True, type="primary"):
                try:
                    restored = parse_todos(uploaded.getvalue().decode("utf-8"))
                except (UnicodeDecodeError, ValueError) as e:
                    flash("error", f"복원 실패: 올바른 todos JSON 파일이 아니에요. ({e})")
                else:
                    clear_widget_state()
                    st.session_state.todos = restored
                    persist()
                    flash("success", f"{len(restored)}개 항목을 복원했어요.")
                st.session_state.uploader_key += 1
                st.rerun()  # 업로더를 비우고 새 목록으로 화면을 다시 그림

        st.caption(f"저장 위치: `{TODO_FILE.name}`")

    return {"keyword": keyword.strip().lower(), "status": status,
            "categories": categories, "priorities": priorities}


def render_header() -> None:
    today = date.today()
    st.markdown('<p class="app-title">✅ My To-Do</p>', unsafe_allow_html=True)
    st.markdown(
        f'<p class="app-sub">{today.year}년 {today.month}월 {today.day}일 '
        f'{WEEKDAYS[today.weekday()]}요일 · 오늘도 하나씩 끝내봐요</p>',
        unsafe_allow_html=True,
    )


def render_dashboard() -> None:
    todos = st.session_state.todos
    total = len(todos)
    done = sum(t["done"] for t in todos)
    overdue = sum(is_overdue(t) for t in todos)

    c1, c2, c3 = st.columns(3)
    c1.metric("전체", f"{total}개")
    c2.metric("완료", f"{done}개")
    c3.metric("남은 할 일", f"{total - done}개",
              delta=f"마감 지남 {overdue}개" if overdue else None, delta_color="inverse")

    rate = done / total if total else 0.0
    st.progress(rate, text=f"달성률 {rate:.0%}")


def render_add_form() -> None:
    # 값 처리와 입력칸 비우기는 on_click 콜백(on_add)에서 합니다.
    with st.form("add_form", border=True):
        st.text_input("할 일", placeholder="무엇을 해야 하나요?", key="new_title",
                      label_visibility="collapsed")
        c1, c2, c3 = st.columns(3)
        c1.selectbox("카테고리", CATEGORIES, key="new_category")
        c2.selectbox("우선순위", PRIORITIES, index=1, key="new_priority")
        c3.date_input("마감일 (선택)", value=None, key="new_due", format="YYYY-MM-DD")
        st.form_submit_button("＋ 추가하기", on_click=on_add, type="primary", use_container_width=True)


def apply_filters(todos: list[dict], f: dict) -> list[dict]:
    result = []
    for t in todos:
        if f["status"] == "진행중" and t["done"]:
            continue
        if f["status"] == "완료" and not t["done"]:
            continue
        if t["category"] not in f["categories"] or t["priority"] not in f["priorities"]:
            continue
        if f["keyword"] and f["keyword"] not in t["title"].lower():
            continue
        result.append(t)
    # 정렬: 미완료 먼저 → 우선순위 높은 순 → 마감일 빠른 순(없으면 뒤로)
    return sorted(result, key=lambda t: (t["done"], PRIORITY_ORDER[t["priority"]],
                                         t["due"] or "9999-12-31", t["created_at"]))


def render_edit_popover(todo: dict) -> None:
    """✏️ 버튼을 누르면 뜨는 수정 폼. 저장하면 파일에 쓰고 st.rerun()으로 화면 갱신."""
    tid = todo["id"]
    with st.popover("✏️", help="수정", use_container_width=True):
        with st.form(f"edit_form_{tid}", border=False):
            title = st.text_input("제목", value=todo["title"])
            category = st.selectbox("카테고리", CATEGORIES, index=CATEGORIES.index(todo["category"]))
            priority = st.selectbox("우선순위", PRIORITIES, index=PRIORITIES.index(todo["priority"]))
            due = st.date_input("마감일", value=date.fromisoformat(todo["due"]) if todo["due"] else None,
                                format="YYYY-MM-DD")
            if st.form_submit_button("저장", type="primary", use_container_width=True):
                if not title.strip():
                    st.warning("제목은 비울 수 없어요.")
                else:
                    todo.update(title=title.strip(), category=category, priority=priority,
                                due=due.isoformat() if due else None)
                    persist()
                    flash("success", "수정했어요.")
                    st.rerun()  # 폼은 콜백 대신 여기서 처리하므로, 바뀐 내용으로 다시 그림


def render_todo_card(todo: dict) -> None:
    tid = todo["id"]
    # 카드 상태에 따라 container key 접두어를 바꿔 CSS가 다르게 적용되게 함
    state = "done_" if todo["done"] else ("overdue_" if is_overdue(todo) else "")
    with st.container(key=f"card_{state}{tid}"):
        c_chk, c_body, c_edit, c_del = st.columns([0.6, 7, 1, 1], vertical_alignment="center")

        with c_chk:
            # 고유 key + on_change 콜백 → 한 번 클릭으로 바로 반영
            st.checkbox("완료", value=todo["done"], key=f"done_{tid}",
                        on_change=on_toggle, args=(tid,), label_visibility="collapsed")

        with c_body:
            badges = [
                f'<span class="badge {PRIORITY_CLASS[todo["priority"]]}">{todo["priority"]}</span>',
                f'<span class="badge cat">{CATEGORY_ICONS[todo["category"]]} {todo["category"]}</span>',
            ]
            info = due_info(todo)
            if info:
                badges.append(f'<span class="badge {info[0]}">{info[1]}</span>')
            st.markdown(
                f'<p class="todo-title {"done" if todo["done"] else ""}">{esc(todo["title"])}</p>'
                f'<div class="todo-meta">{"".join(badges)}</div>',
                unsafe_allow_html=True,
            )

        with c_edit:
            render_edit_popover(todo)

        with c_del:
            st.button("🗑️", key=f"del_{tid}", help="삭제", on_click=on_delete, args=(tid,),
                      use_container_width=True)


def render_list(filters: dict) -> None:
    todos = st.session_state.todos
    visible = apply_filters(todos, filters)
    done_count = sum(t["done"] for t in todos)

    head_l, head_r = st.columns([3, 2], vertical_alignment="center")
    head_l.markdown(f"#### 할 일 목록 <span style='opacity:.45;font-weight:500'>{len(visible)}</span>",
                    unsafe_allow_html=True)
    head_r.button(f"🧹 완료 항목 정리 ({done_count})", on_click=on_clear_done,
                  disabled=done_count == 0, use_container_width=True)

    if not todos:
        st.markdown('<div class="empty">아직 할 일이 없어요.<br>위에서 첫 할 일을 추가해 보세요 ✍️</div>',
                    unsafe_allow_html=True)
        return
    if not visible:
        st.markdown('<div class="empty">조건에 맞는 할 일이 없어요.<br>사이드바 필터를 바꿔 보세요.</div>',
                    unsafe_allow_html=True)
        return

    for todo in visible:
        render_todo_card(todo)


def render_flash() -> None:
    """콜백에서 남긴 메시지를 토스트로 한 번 보여주고 지웁니다."""
    msg = st.session_state.flash
    if msg:
        kind, text = msg
        icons = {"success": "✅", "info": "ℹ️", "warning": "⚠️", "error": "❌"}
        if kind == "error":
            st.error(text)
        else:
            st.toast(text, icon=icons.get(kind))
        st.session_state.flash = None


# ═════════════════════════════════════════════
# 4. 실행
# ═════════════════════════════════════════════
def main() -> None:
    st.set_page_config(page_title="My To-Do", page_icon="✅", layout="centered")
    st.markdown(CSS, unsafe_allow_html=True)

    init_state()
    filters = render_sidebar()

    render_header()
    render_flash()
    render_dashboard()
    st.write("")
    render_add_form()
    st.write("")
    render_list(filters)


if __name__ == "__main__":
    main()
