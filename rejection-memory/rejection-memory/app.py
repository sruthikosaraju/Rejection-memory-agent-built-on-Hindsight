"""Streamlit demo: draft -> accept/reject -> watch the agent stop repeating mistakes.

Run:  streamlit run app.py
"""
import time

import streamlit as st

from rejmem import agent, llm, simuser
from rejmem.memory import RejectionMemory
from rejmem.tasks import TASKS

st.set_page_config(page_title="Rejection Memory", layout="wide")
st.title("Agent that remembers what you reject")
st.caption("Every rejection is retained in Hindsight with your reason. "
           "Recall + reflect shape the next draft.")

if "bank" not in st.session_state:
    st.session_state.bank = f"rejmem-ui-{int(time.time())}"
    st.session_state.mem = RejectionMemory(st.session_state.bank)
    st.session_state.rules = ""
    st.session_state.draft = ""
    st.session_state.prefs = []
    st.session_state.rejections = 0
    st.session_state.rounds = 0

mem: RejectionMemory = st.session_state.mem
use_memory = st.sidebar.toggle("Use Hindsight memory", value=True)
st.sidebar.write(f"Bank: `{st.session_state.bank}`")
st.sidebar.metric("Rejections so far", st.session_state.rejections)

task = st.selectbox("Task", TASKS)
custom = st.text_input("...or write your own task")
task = custom or task


def generate(feedback=None):
    prefs = mem.recall_preferences(task) if use_memory else []
    prompt = agent.build_prompt(task, prefs, st.session_state.rules if use_memory else "",
                                feedback or [])
    st.session_state.prefs = prefs
    st.session_state.draft = llm.chat(agent.SYSTEM, prompt)
    st.session_state.last_task = task


col1, col2 = st.columns([3, 2])
with col1:
    if st.button("Generate draft", type="primary"):
        generate()
    if st.session_state.draft:
        st.subheader("Draft")
        st.write(st.session_state.draft)
        reason = st.text_input("Why reject? (leave empty to use the simulated user)")
        a, b = st.columns(2)
        if a.button("Accept"):
            mem.retain_acceptance(task, st.session_state.draft)
            st.success("Accepted and retained.")
            st.session_state.draft = ""
        if b.button("Reject"):
            ok, auto = simuser.judge(st.session_state.draft)
            why = reason or auto or "Not what I wanted."
            mem.retain_rejection(task, st.session_state.draft, why)
            st.session_state.rejections += 1
            st.session_state.rounds += 1
            if st.session_state.rounds % 3 == 0:
                st.session_state.rules = mem.reflect_rules()
            st.warning(f"Rejected: {why}")
            generate([why])
            st.rerun()

with col2:
    st.subheader("Why this draft looks like this")
    if st.session_state.prefs:
        for p in st.session_state.prefs:
            st.markdown(f"- {p}")
    else:
        st.caption("No relevant memories recalled yet.")
    st.subheader("Learned rules (Hindsight reflect)")
    st.write(st.session_state.rules or "_Reflect runs every 3 rejections._")
