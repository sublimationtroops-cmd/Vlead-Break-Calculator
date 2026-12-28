import io
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="VLEAD BREAK CALCULATOR",
    page_icon="⏱️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Modern Dashboard CSS inspired by the attached reference UI
st.markdown(
    """
    <style>
        .stApp {
            background-color: #f0f4f9;
        }
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2.5rem;
            max-width: 1320px;
        }

        /* Top Blue Gradient Banner */
        .hero-banner {
            background: linear-gradient(120deg, #1b4f8c 0%, #2d7dd2 100%);
            border-radius: 14px;
            padding: 1.5rem 2rem;
            color: #ffffff;
            margin-bottom: 1.4rem;
            box-shadow: 0 8px 20px rgba(27, 79, 140, 0.18);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .hero-title {
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: 0.6px;
            margin: 0;
        }
        .hero-sub {
            font-size: 0.92rem;
            opacity: 0.88;
            margin-top: 0.25rem;
        }
        .hero-badge {
            background: rgba(255, 255, 255, 0.18);
            border: 1px solid rgba(255, 255, 255, 0.3);
            padding: 0.45rem 1rem;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 600;
            white-space: nowrap;
        }

        /* White Card Containers */
        .ui-card {
            background: #ffffff;
            border-radius: 14px;
            padding: 1.2rem 1.4rem;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.05);
            margin-bottom: 1.2rem;
        }

        /* KPI Metric Cards with Colored Footer Bars */
        .kpi-box {
            background: #ffffff;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 4px 14px rgba(15, 23, 42, 0.06);
            margin-bottom: 1rem;
        }
        .kpi-body {
            padding: 1.1rem 1.2rem 0.9rem 1.2rem;
        }
        .kpi-val {
            font-size: 1.8rem;
            font-weight: 800;
            color: #1e293b;
            line-height: 1.15;
        }
        .kpi-lbl {
            font-size: 0.82rem;
            font-weight: 600;
            color: #64748b;
            margin-top: 0.25rem;
        }
        .kpi-footer {
            padding: 0.45rem 1.2rem;
            font-size: 0.78rem;
            font-weight: 700;
            color: #ffffff;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .bg-blue { background: linear-gradient(90deg, #2563eb, #3b82f6); }
        .bg-green { background: linear-gradient(90deg, #10b981, #34d399); }
        .bg-amber { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
        .bg-coral { background: linear-gradient(90deg, #ef4444, #f87171); }

        /* Action Buttons */
        .stButton > button {
            background: linear-gradient(90deg, #1b365d, #2b5494) !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 0.98rem !important;
            border-radius: 10px !important;
            padding: 0.58rem 1.2rem !important;
            border: none !important;
            width: 100%;
            box-shadow: 0 4px 10px rgba(27, 54, 93, 0.2);
            transition: transform 0.1s ease;
        }
        .stButton > button:hover {
            opacity: 0.94;
            transform: translateY(-1px);
        }

        /* Exact Dark Navy Output Table matching screenshot */
        .output-table-wrap {
            background: #ffffff;
            border-radius: 12px;
            overflow-x: auto;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.06);
            margin-top: 0.6rem;
        }
        table.vlead-table {
            width: 100%;
            border-collapse: collapse;
            font-family: 'Segoe UI', Calibri, sans-serif;
            font-size: 0.9rem;
        }
        table.vlead-table thead th {
            background-color: #1e3a5f;
            color: #ffffff;
            font-weight: 700;
            text-align: center;
            padding: 0.65rem 0.7rem;
            border: 1px solid #162c47;
            white-space: nowrap;
        }
        table.vlead-table tbody td {
            padding: 0.42rem 0.65rem;
            border: 1px solid #cbd5e1;
            color: #1e293b;
            white-space: nowrap;
        }
        table.vlead-table tbody tr:nth-child(even) {
            background-color: #f8fafc;
        }
        table.vlead-table tbody tr:hover {
            background-color: #eef4ff;
        }
        td.center { text-align: center; }
        td.left { text-align: left; }
        td.break-bold {
            text-align: center;
            font-weight: 800;
            color: #0f172a;
        }
        tr.total-row td {
            background-color: #e2efda !important;
            font-weight: 800;
            color: #1e3a5f;
            border-top: 2px solid #1e3a5f;
            padding: 0.6rem 0.7rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header Banner
st.markdown(
    """
    <div class="hero-banner">
        <div>
            <div class="hero-title">VLEAD BREAK CALCULATOR</div>
            <div class="hero-sub">Paste your raw swipe rows below and click <b>Break Calculate</b> to generate the exact report.</div>
        </div>
        <div class="hero-badge">Work Area: 1ST / 2ND FLOOR MAIN IN</div>
    </div>
    """,
    unsafe_allow_html=True,
)

COLUMNS = [
    "S.No.",
    "Staff ID",
    "Name",
    "Swipe Date",
    "Swipe Time",
    "Reader Name",
    "Punch Type",
    "Swipe Location",
]
WORK_AREA_READERS = {"1ST FLOOR MAIN IN", "2ND FLOOR MAIN IN"}
INITIAL_ROWS = 30


def make_empty_df(rows: int = INITIAL_ROWS) -> pd.DataFrame:
    return pd.DataFrame({col: [""] * rows for col in COLUMNS})


def format_seconds(total_seconds: float) -> str:
    if pd.isna(total_seconds) or total_seconds < 0:
        return ""
    secs = int(round(total_seconds))
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def calculate_breaks(df: pd.DataFrame):
    work = df.copy()
    for col in COLUMNS:
        work[col] = work[col].fillna("").astype(str).str.strip()
    work = work[
        (work["Staff ID"] != "") | (work["Reader Name"] != "") | (work["Swipe Time"] != "")
    ].reset_index(drop=True)

    if work.empty:
        return pd.DataFrame(), 0.0, 0

    work["_dt"] = pd.to_datetime(work["Swipe Date"] + " " + work["Swipe Time"], errors="coerce")

    n = len(work)
    break_secs = [None] * n
    break_display = [""] * n

    current_break_start = None
    prev_staff = None
    prev_date = None
    prev_reader = None

    for i in range(n):
        staff = work.at[i, "Staff ID"]
        sdate = work.at[i, "Swipe Date"]
        reader = work.at[i, "Reader Name"].upper().strip()
        dt = work.at[i, "_dt"]

        is_work_in = reader in WORK_AREA_READERS

        if i == 0 or staff != prev_staff or sdate != prev_date:
            current_break_start = None if is_work_in else dt
        else:
            prev_was_work_in = prev_reader in WORK_AREA_READERS
            if prev_was_work_in and not is_work_in:
                current_break_start = dt
            elif not is_work_in and current_break_start is None:
                current_break_start = dt

        is_last_for_group = (
            i == n - 1
            or work.at[i + 1, "Staff ID"] != staff
            or work.at[i + 1, "Swipe Date"] != sdate
        )

        if current_break_start is not None and pd.notna(dt) and pd.notna(current_break_start):
            if is_work_in or is_last_for_group:
                diff = (dt - current_break_start).total_seconds()
                if diff >= 0:
                    break_secs[i] = diff
                    break_display[i] = format_seconds(diff)
                current_break_start = None

        prev_staff = staff
        prev_date = sdate
        prev_reader = reader

    work["Break Calculation"] = break_display
    total_secs = sum(s for s in break_secs if s is not None)
    break_count = sum(1 for s in break_secs if s is not None)
    return work.drop(columns=["_dt"]), total_secs, break_count


def render_html_table(df: pd.DataFrame, total_str: str) -> str:
    headers = COLUMNS + ["Break Calculation"]
    thead = "".join(f"<th>{h}</th>" for h in headers)
    rows_html = []
    for _, r in df.iterrows():
        brk = r["Break Calculation"]
        rows_html.append(
            f"<tr>"
            f"<td class='center'>{r['S.No.']}</td>"
            f"<td class='center'>{r['Staff ID']}</td>"
            f"<td class='left'>{r['Name']}</td>"
            f"<td class='center'>{r['Swipe Date']}</td>"
            f"<td class='center'>{r['Swipe Time']}</td>"
            f"<td class='left'>{r['Reader Name']}</td>"
            f"<td class='center'>{r['Punch Type']}</td>"
            f"<td class='center'>{r['Swipe Location']}</td>"
            f"<td class='break-bold'>{brk}</td>"
            f"</tr>"
        )
    rows_html.append(
        f"<tr class='total-row'>"
        f"<td colspan='8' style='text-align:right;'>OVER ALL BREAK</td>"
        f"<td class='center'>{total_str}</td>"
        f"</tr>"
    )
    return (
        f"<div class='output-table-wrap'>"
        f"<table class='vlead-table'><thead><tr>{thead}</tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody></table></div>"
    )


def to_excel_bytes(detail_df: pd.DataFrame) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        detail_df.to_excel(writer, index=False, sheet_name="OUTPUT")
    return output.getvalue()


if "grid_data" not in st.session_state:
    st.session_state["grid_data"] = make_empty_df(INITIAL_ROWS)
if "editor_key" not in st.session_state:
    st.session_state["editor_key"] = 0

# --- INPUT CARD ---
st.markdown("<div class='ui-card'>", unsafe_allow_html=True)
st.markdown("**1. Paste Raw Swipe Data** *(Click the first cell below, press `Ctrl + V`, then click **Break Calculate**)*")

edited_df = st.data_editor(
    st.session_state["grid_data"],
    num_rows="dynamic",
    use_container_width=True,
    height=380,
    hide_index=False,
    key=f"data_editor_{st.session_state['editor_key']}",
)

btn1, btn2, btn3 = st.columns([3, 1, 1])
with btn1:
    calc_clicked = st.button("Break Calculate")
with btn2:
    if st.button("+ Add 20 Rows"):
        extra = make_empty_df(20)
        st.session_state["grid_data"] = pd.concat([edited_df, extra], ignore_index=True)
        st.session_state["editor_key"] += 1
        st.rerun()
with btn3:
    if st.button("Clear Sheet"):
        st.session_state["grid_data"] = make_empty_df(INITIAL_ROWS)
        st.session_state["editor_key"] += 1
        st.session_state.pop("calc_output", None)
        st.rerun()
st.markdown("</div>", unsafe_allow_html=True)

if calc_clicked:
    result_df, total_secs, break_count = calculate_breaks(edited_df)
    if result_df.empty:
        st.warning("Please paste raw swipe data into the table above first.")
    else:
        st.session_state["calc_output"] = (result_df, total_secs, break_count)

# --- OUTPUT DASHBOARD ---
if "calc_output" in st.session_state:
    result_df, total_secs, break_count = st.session_state["calc_output"]
    total_str = format_seconds(total_secs)
    emp_count = result_df["Staff ID"].replace("", pd.NA).dropna().nunique()

    # 4 Modern KPI Cards matching the reference dashboard
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"""
            <div class="kpi-box">
                <div class="kpi-body">
                    <div class="kpi-val">{total_str}</div>
                    <div class="kpi-lbl">Overall Total Break</div>
                </div>
                <div class="kpi-footer bg-blue"><span>HH:MM:SS</span><span>TOTAL</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""
            <div class="kpi-box">
                <div class="kpi-body">
                    <div class="kpi-val">{len(result_df)}</div>
                    <div class="kpi-lbl">Total Swipe Records</div>
                </div>
                <div class="kpi-footer bg-green"><span>Rows Processed</span><span>INPUT</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
            <div class="kpi-box">
                <div class="kpi-body">
                    <div class="kpi-val">{break_count}</div>
                    <div class="kpi-lbl">Break Intervals</div>
                </div>
                <div class="kpi-footer bg-amber"><span>Completed Pairs</span><span>COUNT</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f"""
            <div class="kpi-box">
                <div class="kpi-body">
                    <div class="kpi-val">{emp_count}</div>
                    <div class="kpi-lbl">Employees</div>
                </div>
                <div class="kpi-footer bg-coral"><span>Unique Staff IDs</span><span>STAFF</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Exact Output Table matching your screenshot
    st.markdown(render_html_table(result_df, total_str), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.download_button(
        label="Download Output Excel (.xlsx)",
        data=to_excel_bytes(result_df),
        file_name="vlead_break_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
