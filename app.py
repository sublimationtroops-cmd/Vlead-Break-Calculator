import io
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="VLEAD BREAK CALCULATOR",
    page_icon="⏱️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Clean Soft-3D Embossed Dashboard CSS
st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(145deg, #e8edf5 0%, #f4f7fb 100%);
        }
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2.5rem;
            max-width: 1320px;
        }

        /* Embossed Top Header Banner */
        .hero-banner {
            background: linear-gradient(135deg, #1b365d 0%, #27528c 100%);
            border-radius: 16px;
            padding: 1.35rem 2rem;
            color: #ffffff;
            margin-bottom: 1.2rem;
            box-shadow: 8px 8px 18px rgba(27, 54, 93, 0.22),
                        -4px -4px 12px rgba(255, 255, 255, 0.75);
        }
        .hero-title {
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: 0.8px;
            margin: 0;
        }
        .hero-sub {
            font-size: 0.9rem;
            opacity: 0.9;
            margin-top: 0.2rem;
        }

        /* Soft 3D Raised Input Container */
        .input-label {
            font-size: 0.95rem;
            font-weight: 700;
            color: #1b365d;
            margin: 0.2rem 0 0.5rem 0.1rem;
        }

        /* 3D Embossed Buttons */
        .stButton > button {
            background: linear-gradient(145deg, #244775, #1b365d) !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            border-radius: 12px !important;
            padding: 0.55rem 1.4rem !important;
            border: 1px solid rgba(255, 255, 255, 0.18) !important;
            box-shadow: 5px 5px 12px rgba(27, 54, 93, 0.28),
                        -3px -3px 8px rgba(255, 255, 255, 0.85) !important;
            width: 100%;
            transition: all 0.15s ease;
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 6px 7px 14px rgba(27, 54, 93, 0.34),
                        -3px -3px 8px rgba(255, 255, 255, 0.9) !important;
        }
        .stButton > button:active {
            transform: translateY(1px);
            box-shadow: inset 3px 3px 7px rgba(10, 22, 40, 0.45) !important;
        }

        /* 3D Embossed KPI Cards */
        .kpi-box {
            background: linear-gradient(145deg, #f8fafd, #e9eff7);
            border-radius: 14px;
            overflow: hidden;
            box-shadow: 6px 6px 14px rgba(163, 177, 198, 0.45),
                        -5px -5px 12px rgba(255, 255, 255, 0.9);
            margin-bottom: 1rem;
        }
        .kpi-body {
            padding: 1rem 1.2rem 0.8rem 1.2rem;
        }
        .kpi-val {
            font-size: 1.75rem;
            font-weight: 800;
            color: #1b365d;
            line-height: 1.15;
        }
        .kpi-lbl {
            font-size: 0.8rem;
            font-weight: 700;
            color: #64748b;
            margin-top: 0.2rem;
            text-transform: uppercase;
            letter-spacing: 0.4px;
        }
        .kpi-footer {
            padding: 0.4rem 1.2rem;
            font-size: 0.76rem;
            font-weight: 700;
            color: #ffffff;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .bg-blue { background: linear-gradient(90deg, #1b365d, #2b6cb0); }
        .bg-green { background: linear-gradient(90deg, #0f766e, #10b981); }
        .bg-amber { background: linear-gradient(90deg, #d97706, #f59e0b); }
        .bg-coral { background: linear-gradient(90deg, #b91c1c, #ef4444); }

        /* Exact Dark Navy Output Table */
        .output-table-wrap {
            background: #ffffff;
            border-radius: 14px;
            overflow-x: auto;
            box-shadow: 6px 6px 16px rgba(163, 177, 198, 0.45),
                        -5px -5px 12px rgba(255, 255, 255, 0.9);
            margin-top: 0.6rem;
        }
        table.vlead-table {
            width: 100%;
            border-collapse: collapse;
            font-family: 'Segoe UI', Calibri, sans-serif;
            font-size: 0.88rem;
        }
        table.vlead-table thead th {
            background-color: #1e3a5f;
            color: #ffffff;
            font-weight: 700;
            text-align: center;
            padding: 0.55rem 0.65rem;
            border: 1px solid #162c47;
            white-space: nowrap;
        }
        table.vlead-table tbody td {
            padding: 0.34rem 0.6rem;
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
            padding: 0.55rem 0.65rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header Banner (badge removed)
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-title">VLEAD BREAK CALCULATOR</div>
        <div class="hero-sub">Paste your raw swipe rows below and click <b>Break Calculate</b> to generate the exact report.</div>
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
INITIAL_ROWS = 50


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

# --- INPUT GRID (50 rows, compact height, index hidden) ---
st.markdown(
    "<div class='input-label'>1. Paste Raw Swipe Data (Click the first cell below, press <code>Ctrl + V</code>, then click <b>Break Calculate</b>)</div>",
    unsafe_allow_html=True,
)

edited_df = st.data_editor(
    st.session_state["grid_data"],
    num_rows="dynamic",
    use_container_width=True,
    height=380,
    row_height=26,
    hide_index=True,
    key=f"data_editor_{st.session_state['editor_key']}",
)

st.markdown("<div style='height: 0.5rem;'></div>", unsafe_allow_html=True)

btn1, _, btn2 = st.columns([2, 3, 1.2])
with btn1:
    calc_clicked = st.button("Break Calculate")
with btn2:
    if st.button("Clear Sheet"):
        st.session_state["grid_data"] = make_empty_df(INITIAL_ROWS)
        st.session_state["editor_key"] += 1
        st.session_state.pop("calc_output", None)
        st.rerun()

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

    st.markdown("<div style='height: 0.8rem;'></div>", unsafe_allow_html=True)

    # 4 Embossed KPI Cards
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

    # Exact Output Table
    st.markdown(render_html_table(result_df, total_str), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.download_button(
        label="Download Output Excel (.xlsx)",
        data=to_excel_bytes(result_df),
        file_name="vlead_break_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
