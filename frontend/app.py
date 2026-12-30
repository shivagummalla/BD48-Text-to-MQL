import pandas as pd
import requests
import streamlit as st
import json
from pathlib import Path

API_URL = "http://127.0.0.1:8000"
PROJECT_DIR = Path(__file__).resolve().parent.parent
RESULTS_DIR = PROJECT_DIR / "evaluation" / "results"

st.set_page_config(
    page_title="BD-48 · Intelligence Dashboard",
    page_icon="B",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

:root {
    --bg: #080d18;
    --panel: #101827;
    --panel-2: #151f31;
    --line: #26344a;
    --text: #edf3ff;
    --muted: #98a8c3;
    --blue: #72a7ff;
    --cyan: #54d6c9;
    --green: #42d392;
}

html, body, [class*="css"] { font-family: "Inter", sans-serif; }
.stApp { background: radial-gradient(circle at top right, #13213a 0, #080d18 34%, #080d18 100%); color: var(--text); }
[data-testid="stSidebar"] { background: #0d1422; border-right: 1px solid #1d2940; }
[data-testid="stSidebar"] > div { padding-top: 1.25rem; }
.block-container { max-width: 1320px; padding-top: 1.35rem; padding-bottom: 3rem; }

.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, rgba(20,43,82,.96), rgba(32,30,92,.92));
    border: 1px solid rgba(114,167,255,.24);
    border-radius: 18px;
    padding: 26px 30px;
    margin-bottom: 18px;
}
.hero:after {
    content: "";
    position: absolute;
    width: 240px;
    height: 240px;
    right: -70px;
    top: -150px;
    border-radius: 50%;
    background: rgba(84,214,201,.12);
}
.hero h1 { color: #fff; font-size: 31px; line-height: 1.15; margin: 0 0 8px 0; letter-spacing: -.6px; }
.hero p { color: #b8c7e2; margin: 0; font-size: 14px; }

.status-bar {
    display:flex; align-items:center; justify-content:space-between;
    padding:10px 14px; border-radius:12px;
    background:rgba(16,24,39,.82); border:1px solid var(--line);
    margin-bottom:18px;
}
.status-online { color:#68dda9; font-size:13px; font-weight:700; }
.status-offline { color:#ff8f8f; font-size:13px; font-weight:700; }
.status-caption { color:var(--muted); font-size:12px; }

.metric-card {
    min-height:104px;
    background:linear-gradient(145deg,rgba(21,31,49,.96),rgba(14,23,38,.96));
    padding:18px 18px 14px;
    border-radius:14px;
    border:1px solid var(--line);
}
.metric-label { color:var(--muted); font-size:11px; font-weight:700; letter-spacing:.8px; text-transform:uppercase; }
.metric-value { color:var(--text); font-size:27px; font-weight:750; margin-top:8px; }

.section { display:flex; align-items:center; gap:9px; color:#dbe8ff; font-size:17px; font-weight:700; margin:18px 0 12px; }
.section-number {
    display:grid; place-items:center; width:28px; height:28px;
    border-radius:8px; background:#1b3558; color:#82b1ff;
    font-size:12px;
}

[data-testid="stTextArea"] textarea {
    background:#101827!important; border:1px solid #2b3a53!important;
    border-radius:12px!important; color:#edf3ff!important;
}
[data-testid="stSelectbox"] > div > div { background:#101827!important; border-radius:10px!important; }
.stButton>button {
    min-height:48px; border-radius:11px!important; border:0;
    background:linear-gradient(135deg,#4f89e8,#6074e8)!important;
    color:white!important; font-weight:700!important;
    box-shadow:0 10px 28px rgba(79,137,232,.16);
}
[data-testid="stExpander"] { background:#101827; border:1px solid var(--line); border-radius:10px; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
div[data-testid="stDataFrame"] * { font-size:12px; }
</style>
""", unsafe_allow_html=True)


def metric_card(label, value):
    st.markdown(
        f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>',
        unsafe_allow_html=True,
    )


def section(title, number):
    st.markdown(f'<div class="section"><span class="section-number">{number}</span>{title}</div>', unsafe_allow_html=True)


# ---------- SIDEBAR ----------
st.sidebar.markdown("## BD-48")
st.sidebar.caption("Text-to-MQL Intelligence")
st.sidebar.divider()

page = st.sidebar.radio(
    "Workspace",
    ["Query Generator", "Evaluation Dashboard", "Project Overview"],
    label_visibility="collapsed",
)

st.sidebar.divider()
st.sidebar.caption("SYSTEM")
st.sidebar.markdown("**MongoDB** · Live execution  \n**Ollama** · Qwen 2.5  \n**FastAPI** · REST API  \n**Streamlit** · Interface")

# ---------- HEADER ----------
st.markdown("""
<div class="hero">
  <h1 style="margin-top:8px">Text-to-MQL Generator</h1>
  <p>Schema-aware query generation with validation, execution and repair.</p>
</div>
""", unsafe_allow_html=True)

try:
    health = requests.get(f"{API_URL}/health", timeout=3)
    api_online = health.ok
except requests.RequestException:
    api_online = False

status_class = "status-online" if api_online else "status-offline"
status_text = "● API ONLINE" if api_online else "● API OFFLINE"
st.markdown(
    f'<div class="status-bar"><span class="{status_class}">{status_text}</span><span class="status-caption">Natural language → MQL → MongoDB execution</span></div>',
    unsafe_allow_html=True,
)

# ---------- QUERY GENERATOR ----------
if page == "Query Generator":

    section("Query workspace", "01")

    databases = [
        "concert_singer",
        "flight_2",
        "car_1",
        "pets_1",
        "world_1",
        "student_transcripts_tracking",
    ]

    left, right = st.columns([3, 1], gap="medium")

    st.session_state.setdefault("question_input", "")
    st.session_state.setdefault("database_input", "concert_singer")

    def set_example(question, database):
        st.session_state.question_input = question
        st.session_state.database_input = database

    prompt_cols = st.columns(3)
    prompt_examples = (
        ("Show all airports", "flight_2", "All airports"),
        ("Show all singers from France", "concert_singer", "French singers"),
        ("Show all student names", "student_transcripts_tracking", "Student names"),
    )

    for column, (question, database, label) in zip(prompt_cols, prompt_examples):
        with column:
            st.button(
                label,
                key=f"example_{database}",
                on_click=set_example,
                args=(question, database),
                width="stretch",
            )

    with left:
        question = st.text_area(
            "Natural language question",
            placeholder="Example: Show name, country and age of singers in descending age",
            height=118,
            key="question_input",
        )

    with right:
        database_id = st.selectbox(
            "Target database",
            databases,
            key="database_input",
        )
        st.caption("MongoDB collection discovery uses the selected database.")

    generate = st.button(
        "Generate and execute",
        type="primary",
        icon=":material/play_arrow:",
        width="stretch",
    )

    if generate:
        if not question.strip():
            st.warning("Enter a natural language question first.")
        elif not api_online:
            st.error("Start the FastAPI backend before generating queries.")
        else:
            with st.spinner("Generating MQL and executing against MongoDB..."):
                try:
                    response = requests.post(
                        f"{API_URL}/generate",
                        json={
                            "question": question,
                            "database_id": database_id,
                        },
                        timeout=180,
                    )
                    response.raise_for_status()
                    data = response.json()
                    st.session_state["last_result"] = data

                except requests.RequestException as error:
                    st.error(f"API request failed: {error}")
                except ValueError as error:
                    st.error(f"Invalid API response: {error}")

    data = st.session_state.get("last_result")

    if data:
        st.divider()
        section("Execution summary", "02")

        success = data.get("success", False)
        results = data.get("results") or []

        a, b, c, d = st.columns(4)
        with a:
            metric_card("Execution", "Success" if success else "Failed")
        with b:
            metric_card("Attempts", data.get("attempts", 0))
        with c:
            metric_card("Documents", len(results))
        with d:
            metric_card("Database", data.get("database_id", "—"))

        mql = data.get("mql")
        if isinstance(mql, str):
            try:
                mql = json.loads(mql)
            except ValueError:
                pass

        section("Response details", "03")
        mql_tab, result_tab, history_tab = st.tabs(
            ["Generated MQL", "Results", "Repair history"]
        )

        with mql_tab:
            st.code(
                json.dumps(mql, indent=2, default=str)
                if isinstance(mql, (dict, list))
                else str(mql),
                language="json",
            )

        with result_tab:
            if results:
                st.dataframe(
                    pd.DataFrame(results),
                    width="stretch",
                    hide_index=True,
                )
            else:
                st.info("No documents returned.")

        with history_tab:
            history = data.get("history") or []
            if history:
                for i, event in enumerate(history, 1):
                    stage = event.get("stage", "unknown").upper()
                    passed = event.get("success", False)
                    label = "Success" if passed else "Failed"

                    with st.expander(
                        f"{i:02d} · {stage} · {label}",
                        expanded=i == len(history),
                    ):
                        st.json(event)
            else:
                st.info("No repair history was returned by the API.")

# ---------- EVALUATION ----------
elif page == "Evaluation Dashboard":

    st.markdown('<div class="section">01 / DocSpider Benchmark</div>',
                unsafe_allow_html=True)

    st.caption("620 development questions · extra_fields comparison mode")

    models = pd.DataFrame({
        "Model": [
            "Qwen 2.5 3B · Baseline",
            "Qwen 2.5 3B · Repair",
            "Llama 3.2 3B · Repair",
        ],
        "Accuracy (%)": [62.90, 65.00, 59.03],
    })

    x, y, z = st.columns(3)
    with x:
        metric_card("BASELINE QWEN", "62.90%")
    with y:
        metric_card("QWEN + REPAIR", "65.00%")
    with z:
        metric_card("LLAMA + REPAIR", "59.03%")

    st.markdown("#### Model accuracy comparison")
    st.bar_chart(models.set_index("Model"), y="Accuracy (%)")
    st.dataframe(models, width="stretch", hide_index=True)

    st.caption(
        "Missing predictions were counted as incorrect. "
        "Results use the same 620 benchmark question IDs."
    )

    st.divider()
    st.markdown('<div class="section">02 / Internal Repair Evaluation</div>',
                unsafe_allow_html=True)

    csv_path = RESULTS_DIR / "evaluation_results.csv"

    if csv_path.exists():
        df = pd.read_csv(csv_path)

        if not df.empty:
            total = len(df)
            final_rate = df["success"].astype(bool).mean() * 100
            initial_rate = df["initial_execution_success"].astype(bool).mean() * 100

            a, b, c, d = st.columns(4)
            with a:
                metric_card("TEST QUESTIONS", total)
            with b:
                metric_card("INITIAL SUCCESS", f"{initial_rate:.1f}%")
            with c:
                metric_card("FINAL SUCCESS", f"{final_rate:.1f}%")
            with d:
                metric_card("REPAIR ATTEMPTS", int(df["repair_attempts"].sum()))

            st.markdown("#### Repair statistics")
            stats = pd.DataFrame({
                "Metric": [
                    "Successful repairs",
                    "Repair-rescued executions",
                    "Validation failures",
                    "Execution failures",
                ],
                "Count": [
                    int(df["successful_repairs"].sum()),
                    int(df["repair_rescued_execution"].astype(bool).sum()),
                    int(df["validation_failures"].sum()),
                    int(df["execution_failures"].sum()),
                ],
            })
            st.dataframe(stats, hide_index=True)

            st.markdown("#### Latency")
            st.write(
                f"Median: **{df['latency_seconds'].median():.2f} seconds**  |  "
                f"Mean: **{df['latency_seconds'].mean():.2f} seconds**"
            )
            st.caption(
                "Mean includes extreme failed-request outliers. "
                "Median better represents typical latency."
            )
        else:
            st.warning("Internal evaluation CSV is empty.")
    else:
        st.warning("Internal evaluation CSV was not found.")

# ---------- PROJECT OVERVIEW ----------
elif page == "Project Overview":

    section("Project summary", "01")

    st.write(
        "BD-48 is a schema-aware Text-to-MQL system that converts natural-language "
        "questions into MongoDB queries. It combines live collection sampling, "
        "Ollama-based generation, schema validation, execution feedback and automated repair."
    )

    section("System workflow", "02")

    steps = [
        ("01", "Natural language input", "Receive and interpret the user's database question."),
        ("02", "Schema sampling", "Inspect collections, fields, types and representative values."),
        ("03", "MQL generation", "Generate a find or aggregate query with the selected LLM."),
        ("04", "Validation", "Check collections, fields and query structure before execution."),
        ("05", "MongoDB execution", "Run the validated query against the selected database."),
        ("06", "Automatic repair", "Use execution or validation feedback to repair and retry."),
    ]

    for number, title, description in steps:
        with st.container(border=True):
            col1, col2 = st.columns([1, 5], vertical_alignment="center")
            with col1:
                st.metric("Step", number)
            with col2:
                st.markdown(f"**{title}**")
                st.caption(description)

    section("Project details", "03")

    details = st.columns(2)
    with details[0]:
        st.markdown("**Project**")
        st.write("BD-48")
        st.markdown("**Team members**")
        st.write("Siva Ganesh Gummalla · SK Javeed")
    with details[1]:
        st.markdown("**Title**")
        st.write("Schema-Sampling and Execution-Repair Text-to-MQL Generator")
        st.markdown("**Technology stack**")
        st.write("Python · MongoDB · Ollama · FastAPI · Streamlit")
