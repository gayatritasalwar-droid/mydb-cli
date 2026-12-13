import csv
import json
import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple

import google.generativeai as genai
import networkx as nx
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from main import DatabaseManager


# ---------------------------------------------------------------------------
# Styling
# ---------------------------------------------------------------------------

CUSTOM_CSS = """
<style>
    /* Global layout & typography */
    .stApp {
        background: linear-gradient(180deg, #0b1020 0%, #111827 100%);
        color: #e5e7eb;
    }

    .stApp h1, .stApp h2, .stApp h3, .stApp h4,
    .stApp label, .stApp label p,
    div[data-testid="stCaptionContainer"],
    div[data-testid="stMarkdownContainer"] p,
    div[data-testid="stMarkdownContainer"] li {
        color: #e2e8f0 !important;
    }

    code {
        background: rgba(30, 41, 59, 0.92) !important;
        color: #93c5fd !important;
        padding: 0.15rem 0.4rem !important;
        border-radius: 6px !important;
        border: 1px solid rgba(148, 163, 184, 0.25) !important;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%);
        border-right: 1px solid rgba(148, 163, 184, 0.18);
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {
        color: #e2e8f0 !important;
    }

    /* Inputs, textareas & selectboxes */
    div[data-baseweb="input"] > div,
    div[data-baseweb="textarea"] > div,
    div[data-baseweb="select"] > div {
        background-color: #0f172a !important;
        color: #f8fafc !important;
        border-color: rgba(148, 163, 184, 0.35) !important;
    }
    div[data-baseweb="input"] input,
    div[data-baseweb="textarea"] textarea,
    div[data-baseweb="select"] span {
        color: #f8fafc !important;
        -webkit-text-fill-color: #f8fafc !important;
    }
    ul[data-baseweb="menu"] {
        background-color: #0f172a !important;
        color: #f8fafc !important;
    }
    ul[data-baseweb="menu"] li {
        color: #f8fafc !important;
    }

    /* Alerts */
    div[data-testid="stAlert"] {
        background-color: rgba(30, 41, 59, 0.85) !important;
        border: 1px solid rgba(148, 163, 184, 0.28) !important;
    }
    div[data-testid="stAlert"] p {
        color: #f1f5f9 !important;
    }

    /* Hero banner */
    .mydb-hero {
        background: linear-gradient(135deg, rgba(37, 99, 235, 0.22), rgba(124, 58, 237, 0.18));
        border: 1px solid rgba(96, 165, 250, 0.30);
        border-radius: 14px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
    }
    .mydb-hero h1 {
        margin: 0;
        font-size: 1.75rem;
        font-weight: 700;
        color: #f8fafc;
        letter-spacing: -0.02em;
    }
    .mydb-hero p {
        margin: 0.35rem 0 0 0;
        color: #cbd5e1;
        font-size: 0.95rem;
    }

    /* Status pills */
    .mydb-pill {
        display: inline-block;
        padding: 0.25rem 0.7rem;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-right: 0.4rem;
        margin-top: 0.4rem;
    }
    .mydb-pill-ok {
        background: rgba(16, 185, 129, 0.16);
        color: #34d399;
        border: 1px solid rgba(52, 211, 153, 0.35);
    }
    .mydb-pill-err {
        background: rgba(239, 68, 68, 0.16);
        color: #f87171;
        border: 1px solid rgba(248, 113, 113, 0.35);
    }
    .mydb-pill-branch {
        background: rgba(59, 130, 246, 0.18);
        color: #93c5fd;
        border: 1px solid rgba(147, 197, 253, 0.35);
    }

    /* Metric cards */
    div[data-testid="stMetric"] {
        background: rgba(30, 41, 59, 0.72);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        box-shadow: 0 4px 14px rgba(0, 0, 0, 0.18);
    }
    div[data-testid="stMetric"] label {
        color: #94a3b8 !important;
        font-weight: 600 !important;
    }
    div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
        color: #f8fafc !important;
    }

    /* Section cards */
    .mydb-card {
        background: rgba(15, 23, 42, 0.65);
        border: 1px solid rgba(148, 163, 184, 0.18);
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
    }

    /* Buttons */
    .stButton > button {
        border-radius: 8px;
        font-weight: 600;
        border: 1px solid rgba(96, 165, 250, 0.35);
        background: linear-gradient(135deg, #2563eb, #4f46e5);
        color: #ffffff;
        transition: transform 0.12s ease, box-shadow 0.12s ease;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 6px 16px rgba(37, 99, 235, 0.35);
        border-color: #93c5fd;
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        font-weight: 600;
        color: #cbd5e1;
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #60a5fa !important;
    }

    /* Inputs & dataframes */
    div[data-testid="stDataFrame"], div[data-testid="stTable"] {
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid rgba(148, 163, 184, 0.18);
    }
</style>
"""


def inject_custom_css() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_hero(title: str, subtitle: str) -> None:
    branch = st.session_state.db_manager.config.get("current_branch", "main")
    connected = _check_connection()
    conn_pill = (
        '<span class="mydb-pill mydb-pill-ok">● MySQL Connected</span>'
        if connected
        else '<span class="mydb-pill mydb-pill-err">● MySQL Disconnected</span>'
    )
    branch_pill = f'<span class="mydb-pill mydb-pill-branch">⎇ Branch: {branch}</span>'
    st.markdown(
        f"""
        <div class="mydb-hero">
            <h1>{title}</h1>
            <p>{subtitle}</p>
            <div>{conn_pill}{branch_pill}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _decode_val(val):
    if isinstance(val, (bytes, bytearray)):
        return val.decode("utf-8", errors="replace")
    return val


def _get_branch_db_name(db_manager: DatabaseManager, branch_name: Optional[str] = None) -> str:
    branch = branch_name or db_manager.config["current_branch"]
    base_db = db_manager.config["connection"]["database"]
    return base_db if branch == "main" else f"{base_db}_{branch}"


def _check_connection() -> bool:
    db = st.session_state.db_manager
    ok = db.connect()
    if ok and db.connection and db.connection.is_connected():
        db.connection.close()
    return ok


def _list_branch_tables(db_manager: DatabaseManager) -> List[str]:
    if not db_manager.connect():
        return []
    cursor = None
    try:
        cursor = db_manager.connection.cursor()
        db_name = _get_branch_db_name(db_manager)
        cursor.execute(f"USE `{db_name}`")
        cursor.execute("SHOW TABLES")
        return [_decode_val(row[0]) for row in cursor.fetchall()]
    finally:
        if cursor:
            cursor.close()
        if db_manager.connection and db_manager.connection.is_connected():
            db_manager.connection.close()


def _clean_sql_response(text: str) -> str:
    cleaned = re.sub(r"^```(?:sql)?\s*", "", text.strip(), flags=re.IGNORECASE | re.MULTILINE)
    cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE)
    return cleaned.strip()


def _execute_sql_on_branch(sql: str) -> Tuple[bool, Optional[pd.DataFrame], str]:
    db = st.session_state.db_manager
    cleaned_sql = _clean_sql_response(sql)
    if not cleaned_sql:
        return False, None, "SQL query is empty."
    if not db.connect():
        return False, None, "Failed to connect to MySQL."

    cursor = None
    try:
        cursor = db.connection.cursor()
        db_name = _get_branch_db_name(db)
        cursor.execute(f"USE `{db_name}`")

        statements = [s.strip() for s in cleaned_sql.split(";") if s.strip()]
        last_df = None
        affected_total = 0

        for stmt in statements:
            cursor.execute(stmt)
            if cursor.description:
                columns = [_decode_val(desc[0]) for desc in cursor.description]
                rows = [[_decode_val(cell) for cell in row] for row in cursor.fetchall()]
                last_df = pd.DataFrame(rows, columns=columns)
            else:
                affected_total += max(cursor.rowcount, 0)

        db.connection.commit()
        if last_df is not None:
            return True, last_df, f"Returned {len(last_df)} row(s) from `{db_name}`."
        return True, None, f"Executed {len(statements)} statement(s) on `{db_name}` ({affected_total} row(s) affected)."
    except Exception as e:
        if db.connection and db.connection.is_connected():
            db.connection.rollback()
        return False, None, str(e)
    finally:
        if cursor:
            cursor.close()
        if db.connection and db.connection.is_connected():
            db.connection.close()


def _resolve_gemini_api_key() -> str:
    if st.session_state.get("gemini_api_key"):
        return st.session_state.gemini_api_key.strip()
    env_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or ""
    if env_key.strip():
        return env_key.strip()
    try:
        secret_key = st.secrets.get("GEMINI_API_KEY", "") or st.secrets.get("GOOGLE_API_KEY", "")
        if secret_key:
            return str(secret_key).strip()
    except Exception:
        pass
    return ""


def debug_print(message: str) -> None:
    if st.session_state.get("debug_mode", False):
        st.sidebar.caption(f"Debug: {message}")


# ---------------------------------------------------------------------------
# Session & Sidebar
# ---------------------------------------------------------------------------

def init_session_state() -> None:
    if "db_manager" not in st.session_state:
        st.session_state.db_manager = DatabaseManager()
    if "current_page" not in st.session_state:
        st.session_state.current_page = "Overview"
    if "gemini_api_key" not in st.session_state:
        st.session_state.gemini_api_key = ""
    if "debug_mode" not in st.session_state:
        st.session_state.debug_mode = False
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "last_generated_sql" not in st.session_state:
        st.session_state.last_generated_sql = ""


def render_sidebar() -> None:
    st.sidebar.title("MyDB Studio")
    st.sidebar.caption("Git-like branching for MySQL")

    pages = ["Overview", "Branches", "Tables", "Migrations", "History", "Ask Gemini"]
    st.session_state.current_page = st.sidebar.radio("Navigation", pages)

    st.sidebar.markdown("---")
    db = st.session_state.db_manager
    branches = list(db.config.get("branches", {}).keys())
    current_branch = db.config.get("current_branch", "main")

    st.sidebar.markdown(f"**Current Branch:** `{current_branch}`")
    if len(branches) > 1:
        quick_branch = st.sidebar.selectbox(
            "Quick Switch Branch",
            branches,
            index=branches.index(current_branch) if current_branch in branches else 0,
            key="sidebar_branch_select",
        )
        if quick_branch != current_branch:
            if db.switch_branch(quick_branch):
                st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.subheader("AI Assistant Settings")
    env_or_secret_key = _resolve_gemini_api_key()
    entered_key = st.sidebar.text_input(
        "Gemini API Key",
        value=st.session_state.gemini_api_key,
        type="password",
        placeholder="Paste AIza... key (optional)",
        help="Optional: Enables live Gemini LLM SQL generation. Without a key, Auto Analyze & Local Schema SQL Assistant still work.",
    )
    if entered_key != st.session_state.gemini_api_key:
        st.session_state.gemini_api_key = entered_key
        env_or_secret_key = _resolve_gemini_api_key()

    if env_or_secret_key:
        st.sidebar.success("Gemini API Key configured")
    else:
        st.sidebar.info("No Gemini key set — using Local SQL mode")

    st.session_state.debug_mode = st.sidebar.checkbox("Debug Mode", value=st.session_state.debug_mode)


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

def render_overview_page() -> None:
    render_hero("Database Overview", "Inspect branch topology, active tables, and migration status.")

    db = st.session_state.db_manager
    if not _check_connection():
        st.error("❌ Database Connection Failed. Verify MySQL is running and `.mydb/config.json` credentials are valid.")
        return

    branches = db.config.get("branches", {})
    current_branch = db.config.get("current_branch", "main")
    tables = _list_branch_tables(db)
    migrations = db.migration_manager.migrations.get(current_branch, [])
    applied_count = sum(1 for m in migrations if m.get("status") == "applied")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Branches", len(branches))
    col2.metric("Current Branch", current_branch)
    col3.metric("Tables in Branch", len(tables))
    col4.metric("Applied Migrations", applied_count)

    # Branch Timeline
    branch_data = []
    for branch_name, branch_info in branches.items():
        created_at = datetime.fromisoformat(branch_info["created_at"])
        branch_data.append(
            {
                "Branch": branch_name,
                "Created At": created_at,
                "End Date": datetime.now(),
            }
        )

    df = pd.DataFrame(branch_data)
    if not df.empty:
        fig = px.timeline(df, x_start="Created At", x_end="End Date", y="Branch", title="Branch Creation Timeline")
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(15,23,42,0.5)")
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")
    st.subheader("Branch Structure")

    if branches:
        G = nx.DiGraph()
        for branch_name, branch_info in branches.items():
            G.add_node(branch_name)
            parent = branch_info.get("created_from")
            if parent and parent in branches:
                G.add_edge(parent, branch_name)

        pos = nx.spring_layout(G, seed=42)
        edge_x, edge_y = [], []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

        edge_trace = go.Scatter(
            x=edge_x,
            y=edge_y,
            line=dict(width=1.5, color="#64748b"),
            hoverinfo="none",
            mode="lines",
        )

        node_x, node_y, node_text, node_colors = [], [], [], []
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)
            node_text.append(f"{node} (active)" if node == current_branch else node)
            node_colors.append("#34d399" if node == current_branch else "#3b82f6")

        node_trace = go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            hoverinfo="text",
            text=node_text,
            textposition="top center",
            marker=dict(size=22, color=node_colors, line=dict(width=2, color="#f8fafc")),
        )

        fig_graph = go.Figure(
            data=[edge_trace, node_trace],
            layout=go.Layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(15,23,42,0.5)",
                showlegend=False,
                hovermode="closest",
                margin=dict(b=10, l=10, r=10, t=10),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            ),
        )
        st.plotly_chart(fig_graph, use_container_width=True)


def render_branches_page() -> None:
    render_hero("Branch Management", "Create, switch, merge, or delete isolated MySQL branches.")

    db = st.session_state.db_manager
    if not _check_connection():
        st.error("❌ Database Connection Failed")
        return

    branches = db.config.get("branches", {})
    current_branch = db.config.get("current_branch", "main")

    # Summary Table
    branch_rows = []
    for b_name, b_info in branches.items():
        branch_rows.append(
            {
                "Branch": f"★ {b_name}" if b_name == current_branch else b_name,
                "Parent": b_info.get("created_from", "—"),
                "Database Schema": _get_branch_db_name(db, b_name),
                "Created At": b_info.get("created_at", "")[:19].replace("T", " "),
                "Last Accessed": b_info.get("last_accessed", "")[:19].replace("T", " "),
            }
        )
    st.subheader("All Branches")
    st.dataframe(pd.DataFrame(branch_rows), use_container_width=True, hide_index=True)

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Create New Branch")
        new_branch_name = st.text_input("Branch Name", placeholder="e.g. feature_orders")
        if st.button("Create Branch"):
            clean_name = new_branch_name.strip()
            if not clean_name:
                st.warning("Enter a branch name.")
            elif db.create_branch(clean_name):
                st.success(f"Created branch `{clean_name}` from `{current_branch}`.")
                st.rerun()
            else:
                st.error(f"Failed to create branch `{clean_name}`.")

    with col2:
        st.subheader("Switch Branch")
        branch_names = list(branches.keys())
        selected_branch = st.selectbox(
            "Select Branch",
            branch_names,
            index=branch_names.index(current_branch) if current_branch in branch_names else 0,
        )
        if st.button("Switch Branch"):
            if db.switch_branch(selected_branch):
                st.success(f"Switched to branch `{selected_branch}`.")
                st.rerun()
            else:
                st.error("Failed to switch branch.")

    st.markdown("---")
    col3, col4 = st.columns(2)

    with col3:
        st.subheader("Merge Branches")
        if len(branch_names) < 2:
            st.info("Create at least two branches to merge.")
        else:
            source_branch = st.selectbox("Source Branch (merge from)", branch_names, key="merge_src")
            target_options = [b for b in branch_names if b != source_branch]
            target_branch = st.selectbox("Target Branch (merge into)", target_options, key="merge_tgt")
            if st.button("Merge Branch"):
                ok, msg = db.merge_branch(source_branch, target_branch)
                db.history_manager.add_entry(
                    command="merge_branch",
                    details=f"Merged branch '{source_branch}' into '{target_branch}'" if ok else f"Failed to merge '{source_branch}' into '{target_branch}'",
                    status="success" if ok else "failed",
                    error=None if ok else msg,
                )
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    with col4:
        st.subheader("Delete Branch")
        deletable = [b for b in branch_names if b not in ("main", current_branch)]
        if not deletable:
            st.info("Only non-main, inactive branches can be deleted.")
        else:
            del_branch = st.selectbox("Branch to Delete", deletable, key="delete_branch_select")
            confirm_del = st.checkbox(f"Confirm deleting `{del_branch}` and its MySQL database", key="confirm_del_branch")
            if st.button("Delete Branch"):
                if not confirm_del:
                    st.warning("Check the confirmation box first.")
                elif db.delete_branch(del_branch):
                    db.history_manager.add_entry(
                        command="delete_branch",
                        details=f"Deleted branch '{del_branch}'",
                        status="success",
                    )
                    st.success(f"Deleted branch `{del_branch}`.")
                    st.rerun()
                else:
                    st.error(f"Failed to delete branch `{del_branch}`.")


def render_tables_page() -> None:
    render_hero("Table Management", "Create, inspect, query, drop, import, and export tables on the active branch.")

    db = st.session_state.db_manager
    if not _check_connection():
        st.error("❌ Database Connection Failed")
        return

    current_branch = db.config["current_branch"]
    db_name = _get_branch_db_name(db)
    tables = _list_branch_tables(db)

    # Tables overview
    st.subheader(f"Tables in `{current_branch}` (`{db_name}`)")
    if tables:
        overview_rows = []
        if db.connect():
            cursor = db.connection.cursor()
            try:
                cursor.execute(f"USE `{db_name}`")
                for tbl in tables:
                    cursor.execute(f"SELECT COUNT(*) FROM `{tbl}`")
                    overview_rows.append({"Table Name": tbl, "Row Count": cursor.fetchone()[0]})
            finally:
                cursor.close()
                db.connection.close()
        st.dataframe(pd.DataFrame(overview_rows), use_container_width=True, hide_index=True)
    else:
        st.info(f"No tables found in branch `{current_branch}`.")

    st.markdown("---")
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Create New Table")
        table_name = st.text_input("Table Name", placeholder="e.g. customers")
        columns_text = st.text_area(
            "Column Definitions (one per line)",
            value="",
            placeholder="id INT PRIMARY KEY AUTO_INCREMENT\nname VARCHAR(100) NOT NULL\nemail VARCHAR(120)",
            height=140,
        )
        if st.button("Create Table"):
            clean_tbl = table_name.strip()
            columns = [c.strip() for c in columns_text.splitlines() if c.strip()]
            if not clean_tbl or not columns:
                st.warning("Provide both a table name and at least one column definition.")
            else:
                ok = db.create_table(clean_tbl, columns)
                db.history_manager.add_entry(
                    command="create_table",
                    details=f"Created table '{clean_tbl}' in branch '{current_branch}'" if ok else f"Failed to create table '{clean_tbl}'",
                    status="success" if ok else "failed",
                )
                if ok:
                    st.success(f"Created table `{clean_tbl}` in branch `{current_branch}`.")
                    st.rerun()
                else:
                    st.error(f"Failed to create table `{clean_tbl}`.")

    with col2:
        st.subheader("Inspect, Preview & Drop Table")
        if tables:
            selected_table = st.selectbox("Select Table", tables, key="inspect_table_select")
            tab_schema, tab_rows, tab_sql = st.tabs(["Schema", "Preview Rows", "Drop Table"])

            with tab_schema:
                ok, df_desc, msg = _execute_sql_on_branch(f"DESCRIBE `{selected_table}`")
                if ok and df_desc is not None:
                    st.dataframe(df_desc, use_container_width=True, hide_index=True)
                else:
                    st.error(msg)

            with tab_rows:
                ok, df_rows, msg = _execute_sql_on_branch(f"SELECT * FROM `{selected_table}` LIMIT 100")
                if ok and df_rows is not None:
                    if df_rows.empty:
                        st.info(f"`{selected_table}` currently has 0 rows.")
                    else:
                        st.dataframe(df_rows, use_container_width=True, hide_index=True)
                else:
                    st.error(msg)

            with tab_sql:
                confirm_drop = st.checkbox(f"Confirm dropping `{selected_table}`", key="confirm_drop_table")
                if st.button("Drop Selected Table"):
                    if not confirm_drop:
                        st.warning("Check the confirmation box first.")
                    elif db.drop_table(selected_table):
                        db.history_manager.add_entry(
                            command="drop_table",
                            details=f"Dropped table '{selected_table}' from branch '{current_branch}'",
                            status="success",
                        )
                        st.success(f"Dropped table `{selected_table}`.")
                        st.rerun()
                    else:
                        st.error(f"Failed to drop table `{selected_table}`.")
        else:
            st.info("Create a table first to inspect or drop it.")

    st.markdown("---")
    st.subheader("Quick SQL Runner")
    quick_sql = st.text_area(
        "Run SQL on Current Branch",
        placeholder=f"SELECT * FROM {tables[0]} LIMIT 20;" if tables else "SHOW TABLES;",
        height=90,
        key="tables_quick_sql",
    )
    if st.button("Run SQL"):
        ok, df_res, msg = _execute_sql_on_branch(quick_sql)
        if ok:
            st.success(msg)
            if df_res is not None:
                st.dataframe(df_res, use_container_width=True, hide_index=True)
        else:
            st.error(msg)

    st.markdown("---")
    st.subheader("Export & Import Data")
    col3, col4 = st.columns(2)

    with col3:
        st.write("**Export Table Data**")
        if tables:
            export_table = st.selectbox("Select Table to Export", tables, key="export_table")
            export_fmt = st.selectbox("Format", ["csv", "pdf"], key="export_format")
            if st.button("Export Data"):
                ok, result = db.export_data(export_table, export_format=export_fmt)
                db.history_manager.add_entry(
                    command="export_data",
                    details=f"Exported '{export_table}' to {export_fmt.upper()}" if ok else f"Failed to export '{export_table}'",
                    status="success" if ok else "failed",
                    error=None if ok else result,
                )
                if ok:
                    st.success(f"Exported to `{result}`")
                    with open(result, "rb") as f:
                        st.download_button(
                            label=f"Download {export_fmt.upper()}",
                            data=f.read(),
                            file_name=os.path.basename(result),
                            mime="text/csv" if export_fmt == "csv" else "application/pdf",
                        )
                else:
                    st.warning(result)
        else:
            st.info("No tables available for export.")

    with col4:
        st.write("**Import Table Data (CSV)**")
        import_table = st.text_input("Target Table Name", placeholder="e.g. users")
        uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
        create_if_not_exists = st.checkbox("Create table if it doesn't exist")

        if uploaded_file is not None and st.button("Import Data"):
            clean_import_tbl = import_table.strip()
            if not clean_import_tbl:
                st.warning("Enter a target table name.")
            else:
                temp_path = os.path.join("exports", "_temp_import.csv")
                os.makedirs("exports", exist_ok=True)
                try:
                    with open(temp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    ok, msg = db.import_data(clean_import_tbl, temp_path, create_if_not_exists)
                    db.history_manager.add_entry(
                        command="import_data",
                        details=f"Imported CSV into '{clean_import_tbl}'",
                        status="success" if ok else "failed",
                        error=None if ok else msg,
                    )
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
                finally:
                    if os.path.exists(temp_path):
                        os.remove(temp_path)


def render_migrations_page() -> None:
    render_hero("Migration Management", "Create versioned SQL migrations, edit up/down scripts, and apply or rollback safely.")

    db = st.session_state.db_manager
    if not _check_connection():
        st.error("❌ Database Connection Failed")
        return

    current_branch = db.config["current_branch"]
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Create Migration")
        migration_name = st.text_input("Migration Name", placeholder="e.g. add_orders_table")
        migration_desc = st.text_area("Migration Description", placeholder="Describe the schema change...")

        if st.button("Create Migration"):
            clean_mig = migration_name.strip()
            if not clean_mig:
                st.warning("Enter a migration name.")
            else:
                ok = db.create_migration(clean_mig, migration_desc.strip())
                db.history_manager.add_entry(
                    command="create_migration",
                    details=f"Created migration '{clean_mig}' in branch '{current_branch}'" if ok else f"Failed to create migration '{clean_mig}'",
                    status="success" if ok else "failed",
                )
                if ok:
                    st.success(f"Created migration `{clean_mig}` in branch `{current_branch}`.")
                    st.rerun()
                else:
                    st.error("Failed to create migration.")

    with col2:
        st.subheader("Apply & Rollback")
        current_mig_num = db.get_current_migration()
        if current_mig_num >= 0:
            st.info(f"Latest Applied Migration Number: `{current_mig_num:04d}`")
        else:
            st.info("No migrations applied yet on this branch.")

        c2a, c2b = st.columns(2)
        with c2a:
            if st.button("Apply Next Migration ⬆️"):
                ok, queries = db.migrate_up()
                db.history_manager.add_entry(
                    command="migrate_up",
                    details=f"Applied next migration in branch '{current_branch}'" if ok else f"Failed migrate_up in '{current_branch}'",
                    status="success" if ok else "failed",
                    error="\n".join(queries) if queries else None,
                )
                if ok and queries:
                    st.success("Applied next pending migration.")
                    st.rerun()
                elif ok:
                    st.info("No pending migrations to apply.")
                else:
                    st.error("Failed to apply migration.")

        with c2b:
            if st.button("Rollback Last Migration ⬇️"):
                if current_mig_num < 0:
                    st.warning("No applied migration to roll back.")
                else:
                    res = db.rollback_migration(current_mig_num)
                    ok, queries = res if isinstance(res, tuple) else (bool(res), [])
                    db.history_manager.add_entry(
                        command="migrate_down",
                        details=f"Rolled back migration {current_mig_num:04d} in '{current_branch}'" if ok else f"Failed rollback {current_mig_num:04d}",
                        status="success" if ok else "failed",
                        error="\n".join(queries) if queries else None,
                    )
                    if ok:
                        st.success(f"Rolled back migration `{current_mig_num:04d}`.")
                        st.rerun()
                    else:
                        st.error("Failed to roll back migration.")

    st.markdown("---")
    st.subheader("Edit Migration SQL Files")
    branch_dir = os.path.join("migrations", current_branch)
    mig_folders = (
        sorted(d for d in os.listdir(branch_dir) if os.path.isdir(os.path.join(branch_dir, d)))
        if os.path.exists(branch_dir)
        else []
    )
    if mig_folders:
        chosen_mig = st.selectbox("Select Migration Folder", mig_folders, key="edit_mig_folder")
        up_path = os.path.join(branch_dir, chosen_mig, "up.sql")
        down_path = os.path.join(branch_dir, chosen_mig, "down.sql")

        up_val = open(up_path, "r", encoding="utf-8").read() if os.path.exists(up_path) else ""
        down_val = open(down_path, "r", encoding="utf-8").read() if os.path.exists(down_path) else ""

        ec1, ec2 = st.columns(2)
        with ec1:
            new_up = st.text_area("up.sql", value=up_val, height=160, key=f"up_{chosen_mig}")
        with ec2:
            new_down = st.text_area("down.sql", value=down_val, height=160, key=f"down_{chosen_mig}")

        if st.button("Save Migration SQL"):
            with open(up_path, "w", encoding="utf-8") as f:
                f.write(new_up)
            with open(down_path, "w", encoding="utf-8") as f:
                f.write(new_down)
            st.success(f"Saved `up.sql` and `down.sql` for `{chosen_mig}`.")
    else:
        st.info(f"No migration folders yet for branch `{current_branch}`.")

    st.markdown("---")
    st.subheader("Migration Status")
    ok, result, current_mig_obj = db.migration_status()
    if ok:
        if isinstance(result, list):
            df = pd.DataFrame(result, columns=["Number", "Name", "Status", "Applied At", "Error"])
            st.dataframe(df, use_container_width=True, hide_index=True)
            if current_mig_obj:
                st.info(f"Current Migration State: `{current_mig_obj['migration_number']:04d} - {current_mig_obj['name']}`")
            else:
                st.info("Current Migration State: No migrations applied yet")
        else:
            st.info(result)
    else:
        st.error(f"Error getting migration status: {result}")


def render_history_page() -> None:
    render_hero("Command History", "Audit CLI and Studio operations, export backups, or clear old logs.")

    db = st.session_state.db_manager
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        limit = st.number_input("Number of entries to show", min_value=1, max_value=500, value=20)
    with c2:
        st.write("")
        if st.button("Backup History"):
            if db.history_manager.backup_history():
                st.success("Backup created in `.mydb/`.")
            else:
                st.error("Failed to create history backup.")
    with c3:
        st.write("")
        confirm_clear = st.checkbox("Confirm Clear", key="confirm_clear_history")
        if st.button("Clear History"):
            if not confirm_clear:
                st.warning("Check Confirm Clear first.")
            elif db.history_manager.clear_history():
                st.success("History cleared.")
                st.rerun()
            else:
                st.error("Failed to clear history.")

    history_entries = db.history_manager.get_history(int(limit))
    if not history_entries:
        st.info("No history entries found.")
    else:
        df = pd.DataFrame(history_entries, columns=["Timestamp", "Status", "Command", "Details", "Error/SQL Query"])
        st.dataframe(df, use_container_width=True, hide_index=True)


# ---------------------------------------------------------------------------
# AI Assistant & Schema Analyzer
# ---------------------------------------------------------------------------

def get_table_schema() -> Dict[str, List[str]]:
    db = st.session_state.db_manager
    if not db.connect():
        return {}

    cursor = db.connection.cursor()
    db_name = _get_branch_db_name(db)
    schemas: Dict[str, List[str]] = {}
    try:
        cursor.execute(f"USE `{db_name}`")
        cursor.execute("SHOW TABLES")
        tables = [_decode_val(row[0]) for row in cursor.fetchall()]
        debug_print(f"Tables in {db_name}: {tables}")

        for table in tables:
            cursor.execute(f"DESCRIBE `{table}`")
            cols = cursor.fetchall()
            schemas[table] = [f"{_decode_val(col[0])} ({_decode_val(col[1])})" for col in cols]
    except Exception as e:
        st.error(f"Error fetching schema: {str(e)}")
        return {}
    finally:
        cursor.close()
        if db.connection and db.connection.is_connected():
            db.connection.close()

    return schemas


def auto_analyze_tables() -> None:
    db = st.session_state.db_manager
    schemas = get_table_schema()
    if not schemas:
        st.info("No tables found in the current branch to analyze.")
        return

    if not db.connect():
        st.error("Database connection failed.")
        return

    db_name = _get_branch_db_name(db)
    cursor = db.connection.cursor()
    try:
        cursor.execute(f"USE `{db_name}`")
        st.write("📊 **Automated Table Analysis**")

        for table, columns in schemas.items():
            with st.expander(f"Analysis for `{table}`", expanded=True):
                cursor.execute(f"SELECT COUNT(*) FROM `{table}`")
                row_count = cursor.fetchone()[0]

                c1, c2 = st.columns(2)
                with c1:
                    st.metric("Total Rows", row_count)
                    st.write("**Columns:**")
                    for col in columns:
                        st.write(f"- `{col}`")

                with c2:
                    cursor.execute(
                        """
                        SELECT COLUMN_NAME
                        FROM INFORMATION_SCHEMA.COLUMNS
                        WHERE TABLE_SCHEMA = %s
                          AND TABLE_NAME = %s
                          AND DATA_TYPE IN ('int', 'bigint', 'smallint', 'tinyint', 'decimal', 'float', 'double')
                        """,
                        (db_name, table),
                    )
                    numeric_cols = [_decode_val(r[0]) for r in cursor.fetchall()]
                    if numeric_cols:
                        st.write("**Numeric Column Statistics:**")
                        for col_name in numeric_cols:
                            cursor.execute(
                                f"SELECT MIN(`{col_name}`), MAX(`{col_name}`), AVG(`{col_name}`) FROM `{table}`"
                            )
                            stats = cursor.fetchone()
                            if stats:
                                avg_val = round(float(stats[2]), 2) if stats[2] is not None else "N/A"
                                st.write(f"- `{col_name}` → Min: `{stats[0]}`, Max: `{stats[1]}`, Avg: `{avg_val}`")
                    else:
                        st.write("No numeric columns detected.")
    except Exception as e:
        st.error(f"Error analyzing tables: {str(e)}")
    finally:
        cursor.close()
        if db.connection and db.connection.is_connected():
            db.connection.close()


def _local_sql_fallback(user_input: str, schemas: Dict[str, List[str]]) -> str:
    """Deterministic schema-aware SQL generator used when no Gemini API key is configured."""
    q = user_input.lower().strip()
    tables = list(schemas.keys())
    matched_table = next((t for t in tables if t.lower() in q), tables[0] if tables else None)

    if not matched_table:
        return "SHOW TABLES;"

    if any(k in q for k in ("tables", "list table", "show all table")):
        return "SHOW TABLES;"
    if any(k in q for k in ("describe", "schema", "columns", "structure")):
        return f"DESCRIBE `{matched_table}`;"
    if any(k in q for k in ("count", "how many", "total")):
        return f"SELECT COUNT(*) AS total_rows FROM `{matched_table}`;"
    if any(k in q for k in ("latest", "recent", "newest", "last")):
        cols = [c.split(" ")[0] for c in schemas[matched_table]]
        order_col = "created_at" if "created_at" in cols else cols[0]
        return f"SELECT * FROM `{matched_table}` ORDER BY `{order_col}` DESC LIMIT 10;"
    if "insert" in q or "add sample" in q:
        cols = [c.split(" ")[0] for c in schemas[matched_table] if "auto_increment" not in c.lower() and c.split(" ")[0] != "id" and c.split(" ")[0] != "created_at"]
        if not cols:
            cols = [c.split(" ")[0] for c in schemas[matched_table]]
        col_str = ", ".join(f"`{c}`" for c in cols)
        val_str = ", ".join(f"'sample_{c}'" for c in cols)
        return f"INSERT INTO `{matched_table}` ({col_str}) VALUES ({val_str});"
    return f"SELECT * FROM `{matched_table}` LIMIT 25;"


def sql_chat_assistant(user_input: str, schema_context: str, schemas: Dict[str, List[str]], api_key: str) -> Tuple[str, str]:
    """Generate SQL using Gemini if an API key is provided, otherwise use Local Schema SQL mode."""
    if not api_key:
        return _local_sql_fallback(user_input, schemas), "Local Schema Assistant"

    genai.configure(api_key=api_key)
    prompt = f"""As a MySQL expert, write a single valid MySQL query for the following schema.
{schema_context}

User request: {user_input}

Respond ONLY with the SQL query (no markdown fences, no explanation). Wrap table and column names in backticks."""

    last_err = None
    for model_name in ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"):
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return _clean_sql_response(response.text), f"Gemini ({model_name})"
        except Exception as e:
            last_err = str(e)

    return f"-- Gemini API error: {last_err}\n{_local_sql_fallback(user_input, schemas)}", "Local Fallback"


def render_ask_gemini_page() -> None:
    render_hero("Ask Gemini & Auto Analyze", "Analyze branch schemas, generate SQL queries, and execute them live.")

    if not _check_connection():
        st.error("❌ Database Connection Failed")
        return

    api_key = _resolve_gemini_api_key()
    if not api_key:
        st.info(
            "Running in **Local Schema SQL + Auto Analyze** mode (no Gemini API key set). "
            "Paste your personal Gemini API key in the sidebar (or set `GEMINI_API_KEY`) anytime for live Gemini LLM responses."
        )

    tab1, tab2 = st.tabs(["🔍 Auto Analyze", "💬 SQL Assistant"])

    with tab1:
        st.header("Automated Database Analysis")
        if st.button("Run Analysis"):
            with st.spinner("Analyzing database..."):
                auto_analyze_tables()

    with tab2:
        st.header("SQL Query Assistant")
        schemas = get_table_schema()
        if not schemas:
            st.warning("No tables found in the current branch yet. Create a table on the Tables page or switch branches.")
            return

        schema_context = "Available tables and their columns:\n"
        for table, columns in schemas.items():
            schema_context += f"\n{table}:\n" + "\n".join(f"- {col}" for col in columns) + "\n"

        if st.session_state.debug_mode:
            st.sidebar.markdown("### Schema Context")
            st.sidebar.code(schema_context)

        for idx, message in enumerate(st.session_state.messages):
            with st.chat_message(message["role"]):
                if message["role"] == "assistant":
                    if message.get("engine"):
                        st.caption(f"Engine: {message['engine']}")
                    st.code(message["sql"], language="sql")
                else:
                    st.markdown(message["content"])

        if prompt := st.chat_input("Describe the SQL query you need (e.g. 'show all users' or 'count posts')..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.spinner("Generating SQL query..."):
                sql_out, engine = sql_chat_assistant(prompt, schema_context, schemas, api_key)
            st.session_state.last_generated_sql = sql_out
            st.session_state.messages.append({"role": "assistant", "sql": sql_out, "engine": engine})
            st.rerun()

        if st.session_state.last_generated_sql:
            st.markdown("---")
            st.subheader("Execute Generated SQL")
            editable_sql = st.text_area(
                "Review or edit SQL before running",
                value=st.session_state.last_generated_sql,
                height=100,
                key="assistant_exec_sql_box",
            )
            c_run, c_clear = st.columns([1, 1])
            with c_run:
                if st.button("Execute Query", key="exec_generated_sql_btn"):
                    ok, df_res, msg = _execute_sql_on_branch(editable_sql)
                    if ok:
                        st.success(msg)
                        if df_res is not None:
                            st.dataframe(df_res, use_container_width=True, hide_index=True)
                    else:
                        st.error(f"Error executing query: {msg}")
            with c_clear:
                if st.button("Clear Chat", key="clear_assistant_chat"):
                    st.session_state.messages = []
                    st.session_state.last_generated_sql = ""
                    st.rerun()


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    st.set_page_config(page_title="MyDB Studio", page_icon="🌳", layout="wide")
    inject_custom_css()
    init_session_state()
    render_sidebar()

    page = st.session_state.current_page
    if page == "Overview":
        render_overview_page()
    elif page == "Branches":
        render_branches_page()
    elif page == "Tables":
        render_tables_page()
    elif page == "Migrations":
        render_migrations_page()
    elif page == "History":
        render_history_page()
    elif page == "Ask Gemini":
        render_ask_gemini_page()


if __name__ == "__main__":
    main()
