import io
import pandas as pd
import streamlit as st
from datetime import timedelta

st.set_page_config(
    page_title="Break Time Calculator",
    page_icon="⏱️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom UI Styling
st.markdown(
    """
    <style>
        .main {
            background-color: #f4f6fa;
        }
        .header-banner {
            background: linear-gradient(135deg, #1f3864 0%, #2b5494 100%);
            color: white;
            padding: 1.4rem 1.8rem;
            border-radius: 12px;
            margin-bottom: 1.2rem;
            box-shadow: 0 4px 12px rgba(31, 56, 100, 0.15);
        }
        .header-banner h1 {
            margin: 0;
            font-size: 1.7rem;
            font-weight: 700;
            letter-spacing: -0.3px;
        }
        .header-banner p {
            margin: 0.35rem 0 0 0;
            font-size: 0.92rem;
            opacity: 0.9;
        }
        .kpi-card {
            background: white;
            padding: 1.1rem 1.3rem;
            border-radius: 10px;
            border-left: 5px solid #1f3864;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
            text-align: center;
        }
        .kpi-card.green {
            border-left-color: #2e7d32;
        }
        .kpi-card.orange {
            border-left-color: #ef6c00;
        }
        .kpi-label {
            font-size: 0.82rem;
            color: #5f6b7a;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.4px;
            margin-bottom: 0.25rem;
        }
        .kpi-value {
            font-size: 1.65rem;
            font-weight: 700;
            color: #1f3864;
        }
        .kpi-card.green .kpi-value {
            color: #2e7d32;
        }
        .kpi-card.orange .kpi-value {
            color: #e65100;
        }
        div.stButton > button:first-child {
            background-color: #1f3864;
            color: white;
            font-weight: 600;
            border-radius: 8px;
            padding: 0.6rem 1.5rem;
            border: none;
            width: 100%;
            font-size: 1rem;
            transition: all 0.2s ease;
        }
        div.stButton > button:first-child:hover {
            background-color: #2b5494;
            color: white;
        }
        .rule-note {
            background-color: #e8eef7;
            color: #1f3864;
            padding: 0.65rem 1rem;
            border-radius: 8px;
            font-size: 0.85rem;
            margin-bottom: 0.8rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Header Banner
st.markdown(
    """
    <div class="header-banner">
        <h1>⏱️ Break Time Calculation Dashboard</h1>
        <p>Paste raw swipe data directly from Excel or Sheets below and click <b>Break Calculate</b> for instant results.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

WORK_AREA_READERS = {"1ST FLOOR MAIN IN", "2ND FLOOR MAIN IN"}
EXPECTED_COLS = [
    "S.No.",
    "Staff ID",
    "Name",
    "Swipe Date",
    "Swipe Time",
    "Reader Name",
    "Punch Type",
    "Swipe Location",
]

SAMPLE_DATA = """S.No.\tStaff ID\tName\tSwipe Date\tSwipe Time\tReader Name\tPunch Type\tSwipe Location
1\tVL462\tAravindasamy P\t24-Dec-2026\t08:57:54\tTURNSTILE IN\tIN\tChennai
2\tVL462\tAravindasamy P\t24-Dec-2026\t08:58:19\t1ST FLOOR MAIN IN\tIN\tChennai
3\tVL462\tAravindasamy P\t24-Dec-2026\t13:26:19\t1ST FLOOR MAIN OUT\tOUT\tChennai
4\tVL462\tAravindasamy P\t24-Dec-2026\t13:26:36\tTURNSTILE OUT\tOUT\tChennai
5\tVL462\tAravindasamy P\t24-Dec-2026\t13:27:30\tTURNSTILE IN\tIN\tChennai
6\tVL462\tAravindasamy P\t24-Dec-2026\t13:48:47\tTURNSTILE OUT\tOUT\tChennai
7\tVL462\tAravindasamy P\t24-Dec-2026\t13:49:43\tTURNSTILE IN\tIN\tChennai
8\tVL462\tAravindasamy P\t24-Dec-2026\t13:50:08\t1ST FLOOR MAIN IN\tIN\tChennai
9\tVL462\tAravindasamy P\t24-Dec-2026\t17:02:41\t1ST FLOOR MAIN OUT\tOUT\tChennai
10\tVL462\tAravindasamy P\t24-Dec-2026\t17:02:57\tTURNSTILE OUT\tOUT\tChennai
11\tVL462\tAravindasamy P\t24-Dec-2026\t17:23:03\tTURNSTILE IN\tIN\tChennai
12\tVL462\tAravindasamy P\t24-Dec-2026\t17:23:30\t1ST FLOOR MAIN IN\tIN\tChennai
13\tVL462\tAravindasamy P\t24-Dec-2026\t17:43:02\t1ST FLOOR MAIN OUT\tOUT\tChennai
14\tVL462\tAravindasamy P\t24-Dec-2026\t17:43:20\tTURNSTILE OUT\tOUT\tChennai"""


def format_seconds(total_seconds: float) -> str:
    if pd.isna(total_seconds) or total_seconds < 0:
        return ""
    secs = int(round(total_seconds))
    h, rem = divmod(secs, 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def parse_raw_data(raw_text: str) -> pd.DataFrame:
    cleaned = raw_text.strip()
    if not cleaned:
        return pd.DataFrame()

    # Auto-detect delimiter (Tab from Excel/Sheets, else comma)
    sep = "\t" if "\t" in cleaned.splitlines()[0] else ","
    first_line = cleaned.splitlines()[0].upper()
    has_header = "STAFF ID" in first_line or "READER NAME" in first_line or "SWIPE TIME" in first_line

    df = pd.read_csv(
        io.StringIO(cleaned),
        sep=sep,
        header=0 if has_header else None,
        dtype=str,
    )

    if not has_header:
        if df.shape[1] >= 8:
            df = df.iloc[:, :8]
            df.columns = EXPECTED_COLS
        else:
            raise ValueError(
                f"Expected 8 columns ({', '.join(EXPECTED_COLS)}), but detected {df.shape[1]}."
            )
    else:
        df.columns = [c.strip() for c in df.columns]

    # Trim whitespace in all string columns
    for col in df.columns:
        df[col] = df[col].astype(str).str.strip()

    # Parse datetime for accurate time differences
    df["_dt"] = pd.to_datetime(
        df["Swipe Date"] + " " + df["Swipe Time"],
        errors="coerce",
    )
    return df


def calculate_breaks(df: pd.DataFrame):
    df = df.copy().reset_index(drop=True)
    n = len(df)
    break_secs = [None] * n
    break_display = [""] * n
    status_list = [""] * n

    current_break_start = None
    prev_staff = None
    prev_date = None
    prev_reader = None

    for i in range(n):
        staff = df.at[i, "Staff ID"]
        sdate = df.at[i, "Swipe Date"]
        reader = str(df.at[i, "Reader Name"]).upper().strip()
        dt = df.at[i, "_dt"]

        is_work_in = reader in WORK_AREA_READERS
        status_list[i] = "Work Area" if is_work_in else "Break / Outside"

        # Reset or start break when Staff ID or Date changes
        if i == 0 or staff != prev_staff or sdate != prev_date:
            current_break_start = None if is_work_in else dt
        else:
            prev_was_work_in = prev_reader in WORK_AREA_READERS
            if prev_was_work_in and not is_work_in:
                current_break_start = dt
            elif not is_work_in and current_break_start is None:
                current_break_start = dt

        # Check if next row is a different staff/date or end of table
        is_last_for_group = (
            i == n - 1
            or df.at[i + 1, "Staff ID"] != staff
            or df.at[i + 1, "Swipe Date"] != sdate
        )

        # Calculate break duration on return to work area OR last punch of the day
        if current_break_start is not None and pd.notna(dt) and pd.notna(current_break_start):
            if is_work_in:
                diff = (dt - current_break_start).total_seconds()
                if diff >= 0:
                    break_secs[i] = diff
                    break_display[i] = format_seconds(diff)
                current_break_start = None
            elif is_last_for_group:
                diff = (dt - current_break_start).total_seconds()
                if diff >= 0:
                    break_secs[i] = diff
                    break_display[i] = format_seconds(diff)
                current_break_start = None

        prev_staff = staff
        prev_date = sdate
        prev_reader = reader

    df["Status"] = status_list
    df["Break Seconds"] = break_secs
    df["Break Calculation"] = break_display

    # Per-employee daily summary
    summary = (
        df.groupby(["Staff ID", "Name", "Swipe Date"], as_index=False, sort=False)
        .agg(
            Total_Punches=("Reader Name", "count"),
            Break_Intervals=("Break Seconds", lambda s: s.notna().sum()),
            Total_Break_Seconds=("Break Seconds", lambda s: s.fillna(0).sum()),
        )
    )
    summary["Total Break Time"] = summary["Total_Break_Seconds"].apply(format_seconds)
    summary = summary[["Staff ID", "Name", "Swipe Date", "Total_Punches", "Break_Intervals", "Total Break Time"]]
    summary.columns = ["Staff ID", "Name", "Swipe Date", "Total Punches", "Break Intervals", "Total Break Time"]

    total_all_secs = df["Break Seconds"].fillna(0).sum()
    return df.drop(columns=["_dt", "Break Seconds"]), summary, total_all_secs


def to_excel_bytes(detail_df: pd.DataFrame, summary_df: pd.DataFrame) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        summary_df.to_excel(writer, index=False, sheet_name="Summary")
        detail_df.to_excel(writer, index=False, sheet_name="OUTPUT")
    return output.getvalue()


# --- MAIN PAGE INPUT ---
st.markdown(
    '<div class="rule-note"><b>Rule Applied:</b> Only <code>1ST FLOOR MAIN IN</code> and '
    '<code>2ND FLOOR MAIN IN</code> count as inside the work area. All other punches '
    '(<code>TURNSTILE IN/OUT</code>, <code>1ST/2ND FLOOR MAIN OUT</code>, etc.) are counted as break time.</div>',
    unsafe_allow_html=True,
)

raw_input = st.text_area(
    "Paste Raw Swipe Data (with or without headers):",
    height=230,
    placeholder="Copy rows from Excel and paste them here (Tab or Comma separated)...",
    key="raw_swipe_input",
)

col_btn1, col_btn2, col_btn3 = st.columns([2, 1, 1])
with col_btn1:
    calc_clicked = st.button("🚀 Break Calculate")
with col_btn2:
    if st.button("📋 Load Sample Data"):
        st.session_state["raw_swipe_input_sample"] = SAMPLE_DATA
        st.rerun()
with col_btn3:
    if st.button("🗑️ Clear"):
        st.session_state.pop("raw_swipe_input_sample", None)
        st.session_state.pop("results", None)
        st.rerun()

# Use sample if triggered
active_text = raw_input if raw_input.strip() else st.session_state.get("raw_swipe_input_sample", "")

if calc_clicked or (st.session_state.get("raw_swipe_input_sample") and not st.session_state.get("results")):
    if not active_text.strip():
        st.warning("Please paste your raw swipe data into the box above first.")
    else:
        try:
            parsed_df = parse_raw_data(active_text)
            detail_df, summary_df, total_secs = calculate_breaks(parsed_df)
            st.session_state["results"] = {
                "detail": detail_df,
                "summary": summary_df,
                "total_secs": total_secs,
            }
        except Exception as e:
            st.error(f"Could not process the data: {e}")

# --- RESULTS SECTION ---
if "results" in st.session_state:
    res = st.session_state["results"]
    detail_df = res["detail"]
    summary_df = res["summary"]
    total_secs = res["total_secs"]

    st.markdown("---")

    # KPI Cards
    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f'<div class="kpi-card green"><div class="kpi-label">Overall Total Break</div>'
            f'<div class="kpi-value">{format_seconds(total_secs)}</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Total Records</div>'
            f'<div class="kpi-value">{len(detail_df)}</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-label">Employees</div>'
            f'<div class="kpi-value">{summary_df["Staff ID"].nunique()}</div></div>',
            unsafe_allow_html=True,
        )
    with k4:
        break_count = (detail_df["Break Calculation"] != "").sum()
        st.markdown(
            f'<div class="kpi-card orange"><div class="kpi-label">Break Intervals</div>'
            f'<div class="kpi-value">{break_count}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Employee Summary Table
    st.subheader("Employee Daily Summary")
    st.dataframe(summary_df, use_container_width=True, hide_index=True)

    # Detailed Breakdown Table
    st.subheader("Detailed Break Calculation Report")

    def highlight_break(row):
        if row["Break Calculation"] != "":
            return ["background-color: #fff3cd; font-weight: 600;" for _ in row]
        return ["" for _ in row]

    st.dataframe(
        detail_df.style.apply(highlight_break, axis=1),
        use_container_width=True,
        hide_index=True,
    )

    # Download Buttons
    dl1, dl2, _ = st.columns([1.2, 1.2, 2])
    with dl1:
        st.download_button(
            label="📥 Download Excel (.xlsx)",
            data=to_excel_bytes(detail_df, summary_df),
            file_name="break_time_report.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )
    with dl2:
        st.download_button(
            label="📄 Download CSV",
            data=detail_df.to_csv(index=False).encode("utf-8"),
            file_name="break_time_report.csv",
            mime="text/csv",
            use_container_width=True,
        )