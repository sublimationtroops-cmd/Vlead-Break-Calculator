import io
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="VLEAD Break Calculator",
    page_icon="⏱️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Check if openpyxl is available so the app won't crash on Streamlit Cloud
try:
    import openpyxl  # noqa: F401
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

# Live timestamps for banner and clock cards
now_ist = datetime.now(ZoneInfo("Asia/Kolkata"))
now_fjt = datetime.now(ZoneInfo("Pacific/Fiji"))
now_est = datetime.now(ZoneInfo("America/New_York"))

ist_time = now_ist.strftime("%I:%M:%S %p")
ist_date = now_ist.strftime("%d %b %Y")
fjt_time = now_fjt.strftime("%I:%M:%S %p")
fjt_date = now_fjt.strftime("%d %b %Y")
est_time = now_est.strftime("%I:%M:%S %p")
est_date = now_est.strftime("%d %b %Y")

# Custom CSS matching the warm cream + stitched leather 3D dashboard
st.markdown(
    """
    <style>
        /* Hide Streamlit default top header bar (Share, Star, GitHub, menu) */
        header[data-testid="stHeader"],
        #MainMenu,
        footer,
        div[data-testid="stToolbar"],
        div[data-testid="stDecoration"] {
            display: none !important;
            visibility: hidden !important;
        }

        .stApp {
            background-color: #f2ede4;
        }
        .block-container {
            padding-top: 1rem !important;
            padding-bottom: 2.5rem;
            max-width: 1280px;
        }

        /* Outer cream frame matching reference */
        .top-leather-banner {
            background: linear-gradient(180deg, #3a2312 0%, #2a180c 100%);
            border-radius: 18px;
            padding: 12px;
            box-shadow: 0 10px 24px rgba(42, 24, 12, 0.28),
                        inset 0 1px 0 rgba(255, 255, 255, 0.12);
            margin-bottom: 1.3rem;
        }
        .top-leather-inner {
            border: 1.5px dashed rgba(218, 170, 118, 0.48);
            border-radius: 12px;
            padding: 0.85rem 1.4rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 1rem;
        }
        .brand-left {
            display: flex;
            align-items: center;
            gap: 1rem;
        }
        .brand-icon {
            width: 56px;
            height: 56px;
            border-radius: 14px;
            background: linear-gradient(145deg, #f38a2e, #c95d0d);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #ffffff;
            font-size: 1.8rem;
            font-weight: 900;
            box-shadow: 0 4px 10px rgba(0, 0, 0, 0.35),
                        inset 0 1px 1px rgba(255, 255, 255, 0.45);
            border: 1.5px dashed rgba(255, 245, 230, 0.65);
        }
        .brand-title {
            font-size: 1.65rem;
            font-weight: 800;
            margin: 0;
            line-height: 1.1;
            color: #ffffff;
            letter-spacing: -0.2px;
        }
        .brand-title span {
            color: #f38a2e;
        }
        .brand-sub {
            font-size: 0.82rem;
            color: #d6c5b3;
            margin-top: 0.25rem;
        }

        .banner-right {
            display: flex;
            align-items: center;
            gap: 1.4rem;
        }
        .online-pill {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            background: rgba(18, 12, 8, 0.65);
            border: 1px solid rgba(255, 255, 255, 0.14);
            border-radius: 999px;
            padding: 0.32rem 0.9rem;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.8px;
            color: #f8fafc;
            box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.4);
        }
        .online-dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background-color: #22c55e;
            box-shadow: 0 0 8px #22c55e;
        }
        .banner-clock {
            text-align: right;
            line-height: 1.15;
        }
        .banner-time {
            font-family: 'Courier New', monospace;
            font-size: 1.25rem;
            font-weight: 800;
            color: #ffffff;
            letter-spacing: 1px;
        }
        .banner-date {
            font-size: 0.72rem;
            color: #d6c5b3;
            margin-top: 2px;
        }
        .hsenid-badge {
            display: inline-block;
            margin-top: 5px;
            background: linear-gradient(145deg, #f38a2e, #c95d0d);
            color: #ffffff;
            font-size: 0.68rem;
            font-weight: 800;
            padding: 0.18rem 0.75rem;
            border-radius: 6px;
            box-shadow: 0 2px 5px rgba(0, 0, 0, 0.35);
        }

        /* Welcome section + 3 screwed clock cards */
        .welcome-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 1.2rem;
            margin-bottom: 1.25rem;
        }
        .welcome-left h2 {
            font-size: 1.35rem;
            font-weight: 800;
            color: #1f1f1f;
            margin: 0 0 0.35rem 0;
        }
        .welcome-left p {
            font-size: 0.88rem;
            color: #5c574f;
            margin: 0 0 0.85rem 0;
        }
        .pill-group {
            display: flex;
            gap: 0.65rem;
            flex-wrap: wrap;
        }
        .feature-pill {
            background: #fdfbf7;
            border: 1px solid #e5dfd3;
            border-radius: 999px;
            padding: 0.38rem 0.95rem;
            font-size: 0.76rem;
            font-weight: 700;
            color: #2c2620;
            box-shadow: 3px 3px 8px rgba(140, 128, 110, 0.18),
                        -2px -2px 6px rgba(255, 255, 255, 0.9);
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
        }

        .clock-cards-wrap {
            display: flex;
            gap: 0.85rem;
            flex-wrap: wrap;
        }
        .clock-card {
            position: relative;
            width: 148px;
            background: linear-gradient(145deg, #fdfcf9, #f0ebe2);
            border: 1px solid #dfd7c9;
            border-radius: 14px;
            padding: 0.9rem 0.95rem;
            box-shadow: 5px 5px 12px rgba(135, 122, 102, 0.22),
                        -3px -3px 8px rgba(255, 255, 255, 0.9);
        }
        .screw {
            position: absolute;
            width: 6px;
            height: 6px;
            border-radius: 50%;
            background: radial-gradient(circle at 30% 30%, #e5e7eb, #9ca3af);
            box-shadow: inset 0 1px 1px rgba(0,0,0,0.25);
        }
        .screw.tl { top: 6px; left: 6px; }
        .screw.tr { top: 6px; right: 6px; }
        .screw.bl { bottom: 6px; left: 6px; }
        .screw.br { bottom: 6px; right: 6px; }

        .cc-zone {
            font-size: 0.68rem;
            font-weight: 800;
            color: #c95d0d;
            letter-spacing: 0.5px;
            margin-bottom: 0.2rem;
        }
        .cc-time {
            font-family: 'Courier New', monospace;
            font-size: 0.95rem;
            font-weight: 800;
            color: #1f1f1f;
            white-space: nowrap;
        }
        .cc-date {
            font-size: 0.66rem;
            color: #6b655c;
            margin-top: 0.18rem;
        }

        /* Label above input grid */
        .input-label {
            font-size: 0.95rem;
            font-weight: 700;
            color: #2a180c;
            margin: 0.3rem 0 0.5rem 0.15rem;
        }

        /* Tactile 3D Buttons */
        .stButton > button, .stDownloadButton > button {
            background: linear-gradient(145deg, #f38a2e, #c95d0d) !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 0.95rem !important;
            border-radius: 12px !important;
            padding: 0.58rem 1.4rem !important;
            border: 1px solid rgba(255, 255, 255, 0.28) !important;
            box-shadow: 4px 5px 12px rgba(42, 24, 12, 0.22),
                        -2px -2px 8px rgba(255, 255, 255, 0.85) !important;
            width: 100%;
            transition: all 0.15s ease;
        }
        .stButton > button:hover, .stDownloadButton > button:hover {
            transform: translateY(-1px);
            filter: brightness(1.05);
        }

        /* Embossed KPI Cards */
        .kpi-box {
            background: linear-gradient(145deg, #fdfcf9, #ede7dc);
            border-radius: 14px;
            overflow: hidden;
            border: 1px solid #dfd7c9;
            box-shadow: 5px 5px 14px rgba(135, 122, 102, 0.22),
                        -4px -4px 10px rgba(255, 255, 255, 0.9);
            margin-bottom: 1rem;
        }
        .kpi-body {
            padding: 1rem 1.25rem 0.8rem 1.25rem;
        }
        .kpi-val {
            font-size: 1.8rem;
            font-weight: 800;
            color: #2a180c;
            line-height: 1.15;
        }
        .kpi-lbl {
            font-size: 0.76rem;
            font-weight: 700;
            color: #6b655c;
            margin-top: 0.22rem;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }
        .kpi-footer {
            padding: 0.4rem 1.25rem;
            font-size: 0.74rem;
            font-weight: 700;
            color: #ffffff;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .bg-blue { background: linear-gradient(90deg, #1b365d, #2b6cb0); }
        .bg-green { background: linear-gradient(90deg, #0d6e66, #10b981); }
        .bg-amber { background: linear-gradient(90deg, #c95d0d, #f38a2e); }
        .bg-coral { background: linear-gradient(90deg, #991b1b, #ef4444); }

        /* Exact Dark Navy Output Table */
        .output-table-wrap {
            background: #ffffff;
            border-radius: 14px;
            overflow-x: auto;
            border: 1px solid #dfd7c9;
            box-shadow: 6px 6px 16px rgba(135, 122, 102, 0.2),
                        -4px -4px 10px rgba(255, 255, 255, 0.9);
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
            padding: 0.58rem 0.68rem;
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
            padding: 0.58rem 0.68rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- TOP LEATHER-STITCHED BANNER ---
st.markdown(
    f"""
    <div class="top-leather-banner">
        <div class="top-leather-inner">
            <div class="brand-left">
                <div class="brand-icon">V</div>
                <div>
                    <div class="brand-title">VLEAD <span>Break Calculator</span></div>
                    <div class="brand-sub">Swipe Log Break Time Calculator</div>
                </div>
            </div>
            <div class="banner-right">
                <div class="online-pill"><span class="online-dot"></span>ONLINE</div>
                <div class="banner-clock">
                    <div class="banner-time">{ist_time}</div>
                    <div class="banner-date">{ist_date}</div>
                    <div class="hsenid-badge">Hsenid</div>
                </div>
            </div>
        </div>
    </div>

    <div class="welcome-row">
        <div class="welcome-left">
            <h2>Welcome Back Sublimation Team...! 👋</h2>
            <p>Paste your raw swipe data below and get the formatted break calculation instantly.</p>
            <div class="pill-group">
                <span class="feature-pill">🔍 No Steps</span>
                <span class="feature-pill">💻 No Manual Counting</span>
                <span class="feature-pill">⚡ Instant Excel</span>
            </div>
        </div>
        <div class="clock-cards-wrap">
            <div class="clock-card">
                <span class="screw tl"></span><span class="screw tr"></span>
                <span class="screw bl"></span><span class="screw br"></span>
                <div class="cc-zone">🇮🇳 IST</div>
                <div class="cc-time">{ist_time}</div>
                <div class="cc-date">{ist_date}</div>
            </div>
            <div class="clock-card">
                <span class="screw tl"></span><span class="screw tr"></span>
                <span class="screw bl"></span><span class="screw br"></span>
                <div class="cc-zone">🇫🇯 FJT</div>
                <div class="cc-time">{fjt_time}</div>
                <div class="cc-date">{fjt_date}</div>
            </div>
            <div class="clock-card">
                <span class="screw tl"></span><span class="screw tr"></span>
                <span class="screw bl"></span><span class="screw br"></span>
                <div class="cc-zone">🇺🇸 EST</div>
                <div class="cc-time">{est_time}</div>
                <div class="cc-date">{est_date}</div>
            </div>
        </div>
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

st.markdown("<div style='height: 0.6rem;'></div>", unsafe_allow_html=True)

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

    st.markdown("<div style='height: 0.9rem;'></div>", unsafe_allow_html=True)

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

    dl_col, _ = st.columns([2, 4])
    with dl_col:
        if HAS_OPENPYXL:
            st.download_button(
                label="Download Output Excel (.xlsx)",
                data=to_excel_bytes(result_df),
                file_name="vlead_break_report.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
        else:
            st.download_button(
                label="Download Output CSV (.csv)",
                data=result_df.to_csv(index=False).encode("utf-8"),
                file_name="vlead_break_report.csv",
                mime="text/csv",
            )
            st.caption("Tip: Add `openpyxl` to `requirements.txt` in GitHub to enable `.xlsx` downloads.")
