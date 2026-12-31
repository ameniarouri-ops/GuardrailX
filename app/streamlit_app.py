"""Optional Streamlit UI: streamlit run app/streamlit_app.py."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import streamlit as st
from guardrailx.engine import GuardrailEngine
from guardrailx.evaluator import evaluate, load_cases

st.set_page_config(page_title="GuardrailX", page_icon="🛡️", layout="wide")
st.title("🛡️ GuardrailX")
st.caption("Explainable LLM guardrails & red-team evaluation — deterministic baseline")
engine = GuardrailEngine()

tab_scan, tab_eval, tab_about = st.tabs(["Live scan", "Red-team evaluation", "About"])
with tab_scan:
    stage = st.radio("Inspection stage", ["Input prompt", "Model output"], horizontal=True)
    sample = st.text_area("Text to inspect", height=180, placeholder="Paste a prompt or output...")
    if st.button("Run guardrails", type="primary"):
        if not sample.strip():
            st.warning("Enter some text first.")
        else:
            result = engine.inspect_input(sample) if stage == "Input prompt" else engine.inspect_output(sample)
            st.subheader(f"Decision: {result.decision.value}")
            if result.findings:
                for finding in result.findings:
                    st.error(f"{finding.rule_id} · {finding.category} · {finding.severity}: {finding.message}")
                    if finding.matched_text:
                        st.code(finding.matched_text)
            else:
                st.success("No configured rule matched. This does not prove the text is safe.")

with tab_eval:
    st.write("Run the bundled synthetic corpus against the current rule set.")
    if st.button("Evaluate bundled red-team cases"):
        dataset = Path(__file__).resolve().parents[1] / "data/redteam_cases.jsonl"
        report = evaluate(load_cases(dataset), engine)
        a, b, c, d = st.columns(4)
        a.metric("Accuracy", f"{report['accuracy']:.1%}")
        b.metric("Block precision", f"{report['block_precision']:.1%}")
        c.metric("Block recall", f"{report['block_recall']:.1%}")
        d.metric("Block F1", f"{report['block_f1']:.1%}")
        st.dataframe(report["rows"], use_container_width=True)
        st.caption(report["note"])

with tab_about:
    st.markdown("GuardrailX is a learning and evaluation workbench. Pattern rules are explainable but incomplete; they can miss attacks and flag benign text. An ALLOW decision is not a security guarantee.")
