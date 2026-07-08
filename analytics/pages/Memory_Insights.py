import streamlit as st
import pandas as pd
import sys
import os

project_root = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

if project_root not in sys.path:
    sys.path.append(project_root)
from memory.chroma_client import collection

st.set_page_config(
    page_title="Chroma Memory",
    page_icon="🧠",
    layout="wide"
)

st.title("🧠 Chroma Memory")

st.caption(
    "View and search memories stored in ChromaDB."
)

st.divider()

# ----------------------------
# Load all memories
# ----------------------------

data = collection.get(
    include=["documents", "metadatas"]
)

documents = data["documents"]
metadatas = data["metadatas"]

# ----------------------------
# Metrics
# ----------------------------

total_memories = len(documents)

skills = set()

for meta in metadatas:
    skills.add(meta["skill"])

c1, c2 = st.columns(2)

c1.metric(
    "Stored Memories",
    total_memories
)

c2.metric(
    "Skills Stored",
    len(skills)
)

st.divider()

# ----------------------------
# Search
# ----------------------------

query = st.text_input(
    "🔍 Search Memory",
    placeholder="Example: Leadership"
)

if query:

    results = collection.query(
        query_texts=[query],
        n_results=5
    )

    st.subheader("Top Matching Memories")

    if len(results["documents"][0]) == 0:

        st.warning("No memories found.")

    else:

        for doc, meta, distance in zip(

            results["documents"][0],

            results["metadatas"][0],

            results["distances"][0]

        ):

            with st.expander(
                f"Interview {meta['interview_id']} | Skill: {meta['skill']}"
            ):

                st.write(f"**Question Number:** {meta['question_number']}")
                st.write(f"**Score:** {meta['score']}")
                st.write(f"**Weakness:** {meta['weakness']}")

                st.write("### Stored Memory")

                st.write(doc)

                st.caption(
                    f"Similarity Distance : {distance:.4f}"
                )

st.divider()

# ----------------------------
# All Memories
# ----------------------------

from collections import defaultdict

st.subheader("📚 Stored Memories")

# Combine document + metadata
memories = list(zip(documents, metadatas))

# Sort by interview then question
memories.sort(
    key=lambda x: (
        x[1].get("interview_id", 0),
        x[1].get("question_number", 0)
    ),
    reverse=True
)

# Group by interview
grouped = defaultdict(list)

for doc, meta in memories:

    grouped[meta.get("interview_id", 0)].append(
        (doc, meta)
    )

# Display interviews
for interview_id, questions in grouped.items():

    with st.expander(
        f"📁 Interview {interview_id}",
        expanded=False
    ):

        for doc, meta in questions:

            st.markdown("---")

            c1, c2, c3 = st.columns(3)

            c1.metric(
                "Question",
                meta.get("question_number", "-")
            )

            c2.metric(
                "Skill",
                meta.get("skill", "Unknown")
            )

            c3.metric(
                "Score",
                meta.get("score", "N/A")
            )

            st.write("### Weakness")

            st.warning(
                meta.get(
                    "weakness",
                    "No weakness recorded"
                )
            )

            st.write("### Stored Memory")

            st.write(doc)