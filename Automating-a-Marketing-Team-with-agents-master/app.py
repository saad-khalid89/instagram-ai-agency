import streamlit as st
import datetime
import sys
import io
import threading
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(
    page_title="Instagram Marketing Crew",
    page_icon="📸",
    layout="wide",
)

st.title("📸 Instagram Marketing Crew")
st.markdown("Automate your Instagram content strategy using AI agents.")

# ── Sidebar inputs ──────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Configuration")
    instagram_description = st.text_area(
        "Instagram Account Description",
        placeholder="e.g. A fitness and wellness brand helping people live healthier lives...",
        height=120,
    )
    topic_of_the_week = st.text_input(
        "Topic of the Week",
        placeholder="e.g. Morning workout routines and healthy breakfast ideas",
    )
    run_button = st.button("🚀 Run Crew", use_container_width=True, type="primary")

# ── Main area ────────────────────────────────────────────────────────────────
if run_button:
    if not instagram_description.strip():
        st.error("Please enter an Instagram account description.")
        st.stop()
    if not topic_of_the_week.strip():
        st.error("Please enter a topic of the week.")
        st.stop()

    st.info("Agents are working... This may take a few minutes.")
    log_box = st.empty()
    logs = []

    # Capture stdout in real time
    class StreamCapture(io.TextIOBase):
        def write(self, text):
            if text.strip():
                logs.append(text)
                log_box.code("\n".join(logs[-80:]), language="text")
            return len(text)

    captured = StreamCapture()
    old_stdout = sys.stdout
    old_stderr = sys.stderr
    sys.stdout = captured
    sys.stderr = captured

    result = None
    error = None
    try:
        # Add src to path so instagram package is importable
        src_path = os.path.join(os.path.dirname(__file__), "src")
        if src_path not in sys.path:
            sys.path.insert(0, src_path)

        from instagram.crew import InstagramCrew

        inputs = {
            "current_date": datetime.datetime.now().strftime("%Y-%m-%d"),
            "instagram_description": instagram_description,
            "topic_of_the_week": topic_of_the_week,
        }
        result = InstagramCrew().crew().kickoff(inputs=inputs)
    except Exception as e:
        error = e
    finally:
        sys.stdout = old_stdout
        sys.stderr = old_stderr

    if error:
        st.error(f"Crew failed: {error}")
    else:
        st.success("✅ Crew finished successfully!")

        # ── Show output files ──────────────────────────────────────────────
        tabs = st.tabs(["📊 Market Research", "🗓️ Content Strategy", "🖼️ Visual Content", "📄 Final Report"])

        output_files = {
            0: "market_research.md",
            2: "visual-content.md",
            3: "final-content-strategy.md",
        }

        for idx, filename in output_files.items():
            with tabs[idx]:
                if os.path.exists(filename):
                    with open(filename, "r") as f:
                        st.markdown(f.read())
                else:
                    st.info(f"{filename} was not generated.")

        with tabs[1]:
            if result:
                st.markdown("### Content Calendar")
                # Find content strategy task output from crew result
                for task_output in result.tasks_output:
                    if "content_strategy" in str(task_output.name).lower() or "calendar" in str(task_output.raw).lower():
                        st.markdown(task_output.raw)
                        break
                else:
                    st.info("Content strategy is included in the Final Report tab.")

# ── Welcome screen (no run yet) ───────────────────────────────────────────
else:
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Agents", "4")
    with col2:
        st.metric("Tasks", "5")
    with col3:
        st.metric("LLM", "Groq Llama 4")
    with col4:
        st.metric("Output Files", "3")

    st.markdown("---")
    st.markdown("""
    ### How it works
    1. **Fill in** your Instagram account description and weekly topic in the sidebar
    2. **Click Run Crew** to start the AI agents
    3. Watch the agents work in real time and view the results

    ### Agents
    | Agent | Role |
    |---|---|
    | 🔍 Market Researcher | Searches Instagram trends, hashtags & competitors |
    | 📅 Content Strategist | Builds a weekly content calendar |
    | 🎨 Visual Creator | Writes detailed image prompts for each post |
    | ✍️ Copywriter | Crafts SEO-friendly captions with hashtags |
    """)
