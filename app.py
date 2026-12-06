
import json
import streamlit as st
import pandas as pd
import networkx as nx
import plotly.graph_objects as go

from pathlib import Path

from engine.decision_engine import make_decision
from engine.error_attribution import attribute_error

from audit.evidence_graph import (
    build_evidence_graph,
    save_evidence_graph
)

from audit.trace_generator import (
    generate_audit_trace,
    verify_audit_log
)

from feedback.outcome_tracker import (
    initialize_feedback_db,
    record_outcome,
    get_feedback_history
)

from feedback.confidence_updater import calibrate_confidence


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="TrustChain AI",
    page_icon="🔗",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# INITIALIZATION
# ==========================================

initialize_feedback_db()

if "decision_result" not in st.session_state:
    st.session_state.decision_result = None

if "audit_record" not in st.session_state:
    st.session_state.audit_record = None

if "evidence_graph" not in st.session_state:
    st.session_state.evidence_graph = None

if "feedback_submitted" not in st.session_state:
    st.session_state.feedback_submitted = False


# ==========================================
# CUSTOM STYLING
# ==========================================

st.markdown("""
<style>
    .main-title {
        font-size: 2.4rem;
        font-weight: 750;
        margin-bottom: 0;
    }

    .subtitle {
        color: #9CA3AF;
        font-size: 1rem;
        margin-top: 5px;
    }

    .section-title {
        font-size: 1.3rem;
        font-weight: 650;
        margin-top: 15px;
    }

    div[data-testid="stMetric"] {
        background-color: rgba(128,128,128,0.08);
        padding: 15px;
        border-radius: 10px;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("🔗 TrustChain AI")

    st.caption("Self-Auditing AI Decision Engine")

    st.divider()

    page = st.radio(
        "Navigation",
        [
            "Decision Console",
            "Audit Trail",
            "Feedback & Analytics",
            "About"
        ]
    )

    st.divider()

    st.caption("Current version: MVP 1.0")

    st.caption("Domain: Expense Reimbursement")


# ==========================================
# HEADER
# ==========================================

st.markdown(
    '<p class="main-title">TrustChain AI</p>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="subtitle">Transparent, traceable and auditable AI decisions.</p>',
    unsafe_allow_html=True
)

st.divider()


# ==========================================
# HELPER: EVIDENCE GRAPH VISUALIZATION
# ==========================================

def display_evidence_graph(graph):

    if graph is None:
        st.info("No evidence graph available.")
        return

    positions = nx.spring_layout(
        graph,
        seed=42,
        k=1.5
    )

    edge_x = []
    edge_y = []

    for source, target in graph.edges():

        x0, y0 = positions[source]
        x1, y1 = positions[target]

        edge_x.extend([x0, x1, None])
        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(
        x=edge_x,
        y=edge_y,
        mode="lines",
        line=dict(width=1.5, color="#888888"),
        hoverinfo="none"
    )

    node_x = []
    node_y = []
    node_text = []
    node_colors = []

    color_map = {
        "CLAIM": "#2563EB",
        "EVIDENCE": "#16A34A",
        "SOURCE": "#64748B",
        "POLICY": "#9333EA",
        "CONFLICT": "#DC2626",
        "MISSING_INFORMATION": "#D97706",
        "DECISION": "#0891B2"
    }

    for node, attributes in graph.nodes(data=True):

        x, y = positions[node]

        node_x.append(x)
        node_y.append(y)

        node_type = attributes.get("node_type", "OTHER")

        node_text.append(
            f"{attributes.get('label', node)}<br>"
            f"Type: {node_type}"
        )

        node_colors.append(
            color_map.get(node_type, "#64748B")
        )

    node_trace = go.Scatter(
        x=node_x,
        y=node_y,
        mode="markers+text",
        text=[
            str(node)
            for node in graph.nodes()
        ],
        textposition="bottom center",
        hovertext=node_text,
        hoverinfo="text",
        marker=dict(
            size=28,
            color=node_colors,
            line=dict(width=1, color="white")
        )
    )

    figure = go.Figure(
        data=[edge_trace, node_trace]
    )

    figure.update_layout(
        showlegend=False,
        height=550,
        margin=dict(l=10, r=10, t=20, b=20),
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)"
    )

    st.plotly_chart(
        figure,
        use_container_width=True
    )


# ==========================================
# PAGE 1: DECISION CONSOLE
# ==========================================

if page == "Decision Console":

    st.subheader("Decision Console")

    st.write(
        "Enter reimbursement details and evidence "
        "to generate an auditable AI decision."
    )

    # --------------------------------------
    # CLAIM INPUT FORM
    # --------------------------------------

    with st.form("claim_form"):

        st.markdown("### 1. Claim Information")

        col1, col2 = st.columns(2)

        with col1:

            claim_id = st.text_input(
                "Claim ID",
                value="TC-001"
            )

            employee = st.text_input(
                "Employee Name",
                value="Employee A"
            )

            claim_amount = st.number_input(
                "Claim Amount (₹)",
                min_value=0.0,
                value=8000.0,
                step=500.0
            )

        with col2:

            maximum_amount = st.number_input(
                "Maximum Reimbursement Limit (₹)",
                min_value=0.0,
                value=10000.0,
                step=500.0
            )

            manager_approved = st.checkbox(
                "Manager Approval Received",
                value=False
            )

        st.divider()

        st.markdown("### 2. Evidence Information")

        receipt_amount = st.number_input(
            "Receipt Amount (₹)",
            min_value=0.0,
            value=7000.0,
            step=500.0
        )

        receipt_verified = st.checkbox(
            "Receipt Verified",
            value=True
        )

        receipt_reliability = st.slider(
            "Evidence Reliability",
            min_value=0.0,
            max_value=1.0,
            value=0.95,
            step=0.05
        )

        receipt_source = st.text_input(
            "Evidence Source",
            value="Uploaded receipt"
        )

        analyse_button = st.form_submit_button(
            "Analyse Claim",
            type="primary",
            use_container_width=True
        )

    # --------------------------------------
    # PROCESS CLAIM
    # --------------------------------------

    if analyse_button:

        if not claim_id.strip():
            st.error("Please enter a Claim ID.")

        elif not employee.strip():
            st.error("Please enter an employee name.")

        elif not receipt_source.strip():
            st.error("Please enter an evidence source.")

        else:

            claim = {
                "claim_id": claim_id.strip(),
                "employee": employee.strip(),
                "amount": claim_amount,
                "manager_approved": manager_approved
            }

            evidence = [
                {
                    "id": "E001",
                    "type": "receipt_amount",
                    "value": receipt_amount,
                    "source": receipt_source.strip(),
                    "verified": receipt_verified,
                    "reliability": receipt_reliability
                }
            ]

            policy = {
                "maximum_amount": maximum_amount
            }

            with st.spinner("Analysing claim..."):

                result = make_decision(
                    claim,
                    evidence,
                    policy
                )

                graph = build_evidence_graph(
                    claim,
                    result["evidence"],
                    policy,
                    result
                )

                save_evidence_graph(graph)

                audit_record = generate_audit_trace(
                    claim,
                    policy,
                    result,
                    graph
                )

                # Store the generated result
                st.session_state.decision_result = result
                st.session_state.audit_record = audit_record
                st.session_state.evidence_graph = graph
                st.session_state.feedback_submitted = False

            st.success("Claim analysis completed.")

    # --------------------------------------
    # DISPLAY DECISION
    # --------------------------------------

    result = st.session_state.decision_result

    if result is not None:

        st.divider()

        st.subheader("Decision Analysis")

        decision = result["decision"]
        confidence = result["confidence"]

        decision_colors = {
            "APPROVE": "success",
            "REJECT": "error",
            "REVIEW": "warning"
        }

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "AI Decision",
                decision
            )

        with col2:
            st.metric(
                "Heuristic Confidence",
                f"{confidence}%"
            )

        with col3:
            st.metric(
                "Evidence Count",
                len(result["evidence"])
            )

        if decision == "APPROVE":
            st.success("Claim approved by the decision engine.")

        elif decision == "REJECT":
            st.error("Claim rejected due to a policy violation.")

        else:
            st.warning(
                "Manual review required due to conflicts "
                "or missing information."
            )

        st.caption(
            "Confidence is an initial heuristic score, "
            "not a statistically calibrated probability."
        )

        # ----------------------------------
        # EVIDENCE ANALYSIS
        # ----------------------------------

        st.divider()

        st.subheader("Evidence Analysis")

        evidence_tab, conflict_tab, missing_tab, policy_tab = st.tabs(
            [
                "Evidence",
                "Conflicts",
                "Missing Information",
                "Policy Violations"
            ]
        )

        with evidence_tab:

            if result["evidence"]:

                st.dataframe(
                    pd.DataFrame(result["evidence"]),
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.info("No evidence available.")

        with conflict_tab:

            if result["conflicts"]:

                st.dataframe(
                    pd.DataFrame(result["conflicts"]),
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.success("No conflicts detected.")

        with missing_tab:

            if result["missing_information"]:

                st.dataframe(
                    pd.DataFrame(result["missing_information"]),
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.success("No missing information.")

        with policy_tab:

            if result["policy_violations"]:

                st.dataframe(
                    pd.DataFrame(result["policy_violations"]),
                    use_container_width=True,
                    hide_index=True
                )

            else:
                st.success("No policy violations detected.")

        # ----------------------------------
        # EVIDENCE GRAPH
        # ----------------------------------

        st.divider()

        st.subheader("Evidence Relationship Graph")

        display_evidence_graph(
            st.session_state.evidence_graph
        )

        # ----------------------------------
        # AUDIT SUMMARY
        # ----------------------------------

        st.divider()

        st.subheader("Audit Summary")

        audit_record = st.session_state.audit_record

        if audit_record:

            st.write(
                "**Decision ID:**",
                audit_record["decision_id"]
            )

            st.write(
                "**Timestamp:**",
                audit_record["timestamp"]
            )

            st.write(
                "**Record Hash:**"
            )

            st.code(
                audit_record["record_hash"],
                language="text"
            )

            with st.expander("View Complete Audit JSON"):

                st.json(audit_record)

            json_data = json.dumps(
                audit_record,
                indent=4
            )

            st.download_button(
                "Download Audit JSON",
                data=json_data,
                file_name=f"{audit_record['decision_id']}.json",
                mime="application/json"
            )

        # ----------------------------------
        # OUTCOME FEEDBACK
        # ----------------------------------

        st.divider()

        st.subheader("Submit Verified Outcome")

        st.write(
            "Record the reference decision for this claim. "
            "Use verified outcomes, not hypothetical test values."
        )

        if not st.session_state.feedback_submitted:

            with st.form("feedback_form"):

                actual_outcome = st.selectbox(
                    "Actual Reference Decision",
                    [
                        "APPROVE",
                        "REJECT",
                        "REVIEW"
                    ]
                )

                feedback_button = st.form_submit_button(
                    "Submit Feedback",
                    use_container_width=True
                )

            if feedback_button:

                error_category = attribute_error(
                    result["decision"],
                    actual_outcome
                )

                is_correct = record_outcome(
                    audit_record["decision_id"],
                    result["decision"],
                    result["confidence"],
                    actual_outcome,
                    error_category
                )

                st.session_state.feedback_submitted = True

                st.success("Feedback recorded successfully.")

                st.write(
                    "**Predicted Decision:**",
                    result["decision"]
                )

                st.write(
                    "**Reference Decision:**",
                    actual_outcome
                )

                st.write(
                    "**Exact Label Match:**",
                    bool(is_correct)
                )

                st.write(
                    "**Error Category:**",
                    error_category
                )

                calibration = calibrate_confidence(
                    result["confidence"]
                )

                st.write("**Confidence Calibration:**")

                st.json(calibration)

        else:

            st.info(
                "Feedback has already been submitted "
                "for this decision."
            )


# ==========================================
# PAGE 2: AUDIT TRAIL
# ==========================================

elif page == "Audit Trail":

    st.subheader("Audit Trail")

    st.write(
        "Review stored decisions and verify the integrity "
        "of the audit hash chain."
    )

    audit_log_path = Path("audit/audit_log.jsonl")

    if audit_log_path.exists():

        records = []

        with open(
            audit_log_path,
            "r",
            encoding="utf-8"
        ) as file:

            for line in file:

                if line.strip():
                    records.append(json.loads(line))

        if records:

            audit_table = []

            for record in records:

                audit_table.append({
                    "Decision ID": record["decision_id"],
                    "Timestamp": record["timestamp"],
                    "Claim ID": record["claim"]["claim_id"],
                    "Decision": record["decision"],
                    "Confidence": record["confidence"]["score"],
                    "Policy Status": record["policy_evaluation"]["status"]
                })

            st.dataframe(
                pd.DataFrame(audit_table),
                use_container_width=True,
                hide_index=True
            )

            st.metric(
                "Total Audit Records",
                len(records)
            )

            selected_id = st.selectbox(
                "Select Decision ID",
                [
                    record["decision_id"]
                    for record in records
                ]
            )

            selected_record = next(
                record
                for record in records
                if record["decision_id"] == selected_id
            )

            with st.expander("View Selected Audit Record"):

                st.json(selected_record)

            st.download_button(
                "Download Selected Audit Record",
                data=json.dumps(
                    selected_record,
                    indent=4
                ),
                file_name=f"{selected_id}.json",
                mime="application/json"
            )

        else:
            st.info("The audit log is empty.")

    else:

        st.info("No audit records found.")

    st.divider()

    st.subheader("Audit Integrity Verification")

    if st.button("Verify Audit Log", type="primary"):

        integrity_valid = verify_audit_log()

        if integrity_valid:
            st.success("Audit log integrity verified.")

        else:
            st.error("Audit log integrity verification failed.")


# ==========================================
# PAGE 3: FEEDBACK & ANALYTICS
# ==========================================

elif page == "Feedback & Analytics":

    st.subheader("Feedback & Analytics")

    st.write(
        "Analyse historical decisions and compare them "
        "with recorded reference outcomes."
    )

    history = get_feedback_history()

    if history:

        feedback_df = pd.DataFrame(
            history,
            columns=[
                "Decision ID",
                "Predicted Decision",
                "Predicted Confidence",
                "Actual Outcome",
                "Exact Match",
                "Error Category"
            ]
        )

        total = len(feedback_df)

        correct = int(
            feedback_df["Exact Match"].sum()
        )

        accuracy = (correct / total) * 100

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Feedback Records",
            total
        )

        col2.metric(
            "Exact Label Matches",
            correct
        )

        col3.metric(
            "Exact Label Match Rate",
            f"{accuracy:.2f}%"
        )

        st.divider()

        st.subheader("Feedback History")

        st.dataframe(
            feedback_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Decision Distribution")

        decision_counts = feedback_df[
            "Predicted Decision"
        ].value_counts()

        st.bar_chart(decision_counts)

        st.subheader("Confidence Calibration")

        confidence_value = st.slider(
            "Select Confidence Score",
            min_value=0.0,
            max_value=100.0,
            value=65.0
        )

        calibration = calibrate_confidence(
            confidence_value
        )

        st.json(calibration)

        st.caption(
            "Historical accuracy is a basic bucket-level estimate. "
            "It is not a validated probability calibration model."
        )

    else:

        st.info(
            "No feedback records yet. Submit verified outcomes "
            "from the Decision Console to populate analytics."
        )


# ==========================================
# PAGE 4: ABOUT
# ==========================================

elif page == "About":

    st.subheader("About TrustChain AI")

    st.write("""
    TrustChain AI is a self-auditing AI decision engine
    designed to make automated decisions transparent,
    traceable and reviewable.
    """)

    st.markdown("### Core Capabilities")

    st.markdown("""
    - **Decision Engine:** Generates APPROVE, REJECT or REVIEW decisions.
    - **Evidence Processing:** Extracts and structures evidence.
    - **Conflict Detection:** Identifies contradictions between claims and evidence.
    - **Policy Validation:** Checks decisions against predefined rules.
    - **Confidence Engine:** Calculates an initial heuristic confidence score.
    - **Evidence Graph:** Maps relationships between claims, evidence and decisions.
    - **Audit Trail:** Stores machine-readable decision records with hash chaining.
    - **Outcome Feedback:** Records reference outcomes and tracks decision performance.
    - **Error Attribution:** Categorizes differences between predicted and reference decisions.
    """)

    st.markdown("### Technology Stack")

    technologies = {
        "Programming Language": "Python",
        "Frontend": "Streamlit",
        "Graph Processing": "NetworkX",
        "Database": "SQLite",
        "Data Analysis": "Pandas",
        "Visualization": "Plotly",
        "Audit Security": "SHA-256 Hashing"
    }

    st.table(
        pd.DataFrame(
            list(technologies.items()),
            columns=["Component", "Technology"]
        )
    )

    st.markdown("### Current Limitations")

    st.warning("""
    This is an MVP prototype. Evidence is currently entered manually,
    confidence is heuristic rather than statistically calibrated,
    and feedback uses simplified exact-label comparisons.
    It is not yet a production-grade reimbursement or fraud detection system.
    """)


# ==========================================
# FOOTER
# ==========================================

st.divider()

st.caption(
    "TrustChain AI | Self-Auditing AI Decision Engine | MVP 1.0"
)
