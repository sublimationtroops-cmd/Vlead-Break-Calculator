import io
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="VLEAD BREAK CALCULATOR",
    page_icon="⏱️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS matching the attached Excel navy header & clean grid look
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 2rem;
            max-width: 1280px;
        }
        .vlead-header {
            background-color: #1b365d;
            color: #ffffff;
            text-align: center;
            padding: 1.1rem 1rem;
            border-radius: 6px;
            margin-bottom: 1.2rem;
            font-size: 1.85rem;
            font-weight: 800;
            letter-spacing: 1px;
            box-shadow: 0 3px 8px rgba(27, 54, 93, 0.2);
        }
        .stButton > button {
            background-color: #1b365d !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            font-size: 1.05rem !important;
            padding: 0.6rem 1.8rem !important;
            border-radius: 6px !important;
            border: none !important;
            width: 100%;
        }
        .stButton > button:hover {
            background-color: #274c82 !important;
            color: #ffffff !important;
        }
        .break-result-box {
            background-color: #f0f4fa;
            border: 2px solid #1b365d;
            border-radius: 8px;
            padding: 1.2rem;
            text-align: center;
            margin: 1.2rem 0;
        }
        .break-result-label {
            font-size: 0.95rem;
            font-weight: 700;
            color: #1b365d;
            letter-spacing: 0.8px;
            text-transform: uppercase;
            margin-bottom: 0.2rem;
        }
        .break-result-value {
            font-size: 2.6rem;
            font-weight: 900;
            color: #0d1f3a;
            line-height: 1.1;
        }
        /* Style table headers to match the dark navy Excel header */
        thead tr th {
            background-color: #1b365d !important;
            color: #ffffff !important;
            font-weight: 700 !important;
            text-align: center !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Headline
st.markdown('<div class="vlead-header">VLEAD BREAK CALCULATOR</div>', unsafe_allow_html=True)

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
    # Keep only rows that have data
    work = df.copy()
    for col in COLUMNS:
        work[col] = work[col].fillna("").astype(str).str.strip()
    work = work[(work["Staff ID"] != "") | (work["Reader Name"] != "") | (work["Swipe Time"] != "")].reset_index(drop=True)

    if work.empty:
        return pd.DataFrame(), 0.0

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
    return work.drop(columns=["_dt"]), total_secs


def to_excel_bytes(detail_df: pd.DataFrame) -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        detail_df.to_excel(writer, index=False, sheet_name="OUTPUT")
    return output.getvalue()


if "grid_data" not in st.session_state:
    st.session_state["grid_data"] = make_empty_df(INITIAL_ROWS)

if "editor_key" not in st.session_state:
    st.session_state["editor_key"] = 0

st.caption("Click the first cell below and paste your raw Excel rows (`Ctrl + V`), then click **Break Calculate**.")

# Excel-like editable grid with exact headers from screenshot
edited_df = st.data_editor(
    st.session_state["grid_data"],
    num_rows="dynamic",
    use_container_width=True,
    height=520,
    hide_index=False,
    key=f"data_editor_{st.session_state['editor_key']}",
)

col1, col2, col3 = st.columns([3, 1, 1])
with col1:
    calc_clicked = st.button("Break Calculate")
with col2:
    if st.button("Clear Sheet"):
        st.session_state["grid_data"] = make_empty_df(INITIAL_ROWS)
        st.session_state["editor_key"] += 1
        st.session_state.pop("calc_output", None)
        st.rerun()
with col3:
    add_rows = st.button("+ Add 20 Rows")
    if add_rows:
        extra = make_empty_df(20)
        st.session_state["grid_data"] = pd.concat([edited_df, extra], ignore_index=True)
        st.session_state["editor_key"] += 1
        st.rerun()

if calc_clicked:
    result_df, total_secs = calculate_breaks(edited_df)
    if result_df.empty:
        st.warning("Please paste raw swipe data into the sheet above first.")
    else:
        st.session_state["calc_output"] = (result_df, total_secs)

# Display Break Result in Bold
if "calc_output" in st.session_state:
    result_df, total_secs = st.session_state["calc_output"]
    formatted_total = format_seconds(total_secs)

    st.markdown(
        f"""
        <div class="break-result-box">
            <div class="break-result-label">Total Break Time</div>
            <div class="break-result-value">{formatted_total}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    def style_rows(row):
        if row["Break Calculation"] != "":
            return ["background-color: #fff3cd; font-weight: 700;" for _ in row]
        return ["" for _ in row]

    st.dataframe(
        result_df.style.apply(style_rows, axis=1),
        use_container_width=True,
        hide_index=True,
    )

    st.download_button(
        label="📥 Download Calculated Excel (.xlsx)",
        data=to_excel_bytes(result_df),
        file_name="vlead_break_report.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )