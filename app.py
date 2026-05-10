import os
import sys
import tempfile
import contextlib
import streamlit as st
from dotenv import load_dotenv

# Ensure backend modules can be imported
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarize import summarize, generate_title
from core.extractor import extract_action_items, extract_key_decisions, extract_questions
from core.rag_engine import build_rag_chain, ask_question

# Load environment variables
load_dotenv()

# ==========================================
# PAGE CONFIGURATION
# ==========================================
st.set_page_config(
    page_title="Agentic Video Intelligence",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# CUSTOM CSS STYLING
# ==========================================
st.markdown("""
<style>
    /* Modern minimalist aesthetic */
    .stApp {
        background-color: #f4f6f9;
        color: #1e1e1e;
        font-family: 'Inter', sans-serif;
    }
    @media (prefers-color-scheme: dark) {
        .stApp {
            background-color: #0e1117;
            color: #fafafa;
        }
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s ease-in-out;
    }
    .stButton>button:hover {
        transform: scale(1.02);
    }
    .header-text {
        font-size: 2.5rem;
        font-weight: 800;
        background: -webkit-linear-gradient(45deg, #FF4B2B, #FF416C);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #6c757d;
        margin-bottom: 2rem;
    }
    .block-container {
        padding-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# UTILITY CLASSES FOR LIVE LOGGING
# ==========================================
class LogWriter:
    """Catches stdout and writes it to a Streamlit container for live updates."""
    def __init__(self, st_placeholder):
        self.placeholder = st_placeholder
        self.logs = []

    def write(self, text):
        if text.strip():
            self.logs.append(text.strip())
            # Display the last 30 lines to keep UI responsive
            self.placeholder.code("\n".join(self.logs[-30:]), language="bash")
            sys.__stdout__.write(text)

    def flush(self):
        sys.__stdout__.flush()

# ==========================================
# SESSION STATE INITIALIZATION
# ==========================================
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "rag_chain" not in st.session_state:
    st.session_state.rag_chain = None
if "result_data" not in st.session_state:
    st.session_state.result_data = None

# ==========================================
# MAIN APP UI
# ==========================================
st.markdown('<div class="header-text">🤖 Agentic Video Intelligence</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-header">Transform your videos, audio, and meetings into actionable insights, summaries, and conversational knowledge.</div>', unsafe_allow_html=True)

# Sidebar Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    input_type = st.radio("Input Source", ["YouTube URL", "File Upload"], index=0)
    
    source_val = None
    if input_type == "YouTube URL":
        source_val = st.text_input("🔗 YouTube URL", placeholder="https://www.youtube.com/watch?v=...")
    else:
        uploaded_file = st.file_uploader("📁 Upload Audio/Video", type=["mp3", "mp4", "wav", "m4a", "mkv"])
        if uploaded_file:
            with tempfile.NamedTemporaryFile(delete=False, suffix="." + uploaded_file.name.split('.')[-1]) as tmp:
                tmp.write(uploaded_file.read())
                source_val = tmp.name
                
    language = st.selectbox("🌐 Transcription Language", ["english", "hinglish", "spanish", "french", "german"], index=0)
    
    st.markdown("---")
    run_btn = st.button("🚀 Process Media", use_container_width=True, type="primary")

# Pipeline Execution
if run_btn:
    if not source_val:
        st.sidebar.error("⚠️ Please provide an input source.")
    else:
        st.session_state.chat_history = []  # Reset chat history for new media
        st.session_state.result_data = None
        st.session_state.rag_chain = None

        with st.status("🚀 Initializing Agentic Pipeline...", expanded=True) as status_container:
            
            # Placeholder for live logs
            st.markdown("**Live Backend Logs:**")
            log_placeholder = st.empty()
            
            # Wrapping pipeline with stdout redirection
            with contextlib.redirect_stdout(LogWriter(log_placeholder)):
                try:
                    # Step 1: Audio Processing
                    status_container.update(label="⏳ Step 1: Downloading & Processing Audio...", state="running")
                    st.write("---")
                    chunks = process_input(source_val)
                    
                    # Step 2: Transcription
                    status_container.update(label=f"⏳ Step 2: Transcribing Audio ({len(chunks)} chunks)...", state="running")
                    transcript = transcribe_all(chunks, language)
                    
                    # Step 3: Summarization
                    status_container.update(label="⏳ Step 3: Generating Title & Summary...", state="running")
                    title = generate_title(transcript)
                    summary = summarize(transcript)
                    
                    # Step 4: Insight Extraction
                    status_container.update(label="⏳ Step 4: Extracting Action Items & Decisions...", state="running")
                    action_items = extract_action_items(transcript)
                    key_decisions = extract_key_decisions(transcript)
                    open_questions = extract_questions(transcript)
                    
                    # Step 5: RAG Vector Store Build
                    status_container.update(label="⏳ Step 5: Building Conversational RAG Engine...", state="running")
                    rag_chain = build_rag_chain(transcript)
                    
                    # Persist results in session state
                    st.session_state.rag_chain = rag_chain
                    st.session_state.result_data = {
                        "title": title,
                        "transcript": transcript,
                        "summary": summary,
                        "action_items": action_items,
                        "key_decisions": key_decisions,
                        "open_questions": open_questions
                    }
                    
                    status_container.update(label="✅ Pipeline Completed Successfully!", state="complete", expanded=False)
                    
                except Exception as e:
                    status_container.update(label="❌ Pipeline Failed!", state="error", expanded=True)
                    st.error(f"An error occurred during execution:\n\n{str(e)}")

# ==========================================
# RESULTS DASHBOARD
# ==========================================
if st.session_state.result_data:
    res = st.session_state.result_data
    
    st.markdown("---")
    st.header(f"📑 {res['title']}")
    
    # Modern Tabs for content navigation
    tab_summary, tab_insights, tab_chat, tab_transcript = st.tabs([
        "📝 Executive Summary", 
        "💡 Key Insights", 
        "💬 Chat with Knowledge", 
        "📄 Raw Transcript"
    ])
    
    # --- Tab 1: Summary ---
    with tab_summary:
        st.markdown("### ✨ AI Generated Summary")
        st.info(res['summary'])
    
    # --- Tab 2: Insights ---
    with tab_insights:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### ✅ Action Items")
            st.success(res['action_items'])
            
            st.markdown("### ❓ Open Questions")
            st.error(res['open_questions'])
        with col2:
            st.markdown("### 🔑 Key Decisions")
            st.warning(res['key_decisions'])
            
    # --- Tab 3: Chat/Q&A ---
    with tab_chat:
        st.markdown("### 🤖 Ask questions about this media")
        st.markdown("The AI assistant has complete context of the transcript and can answer your questions accurately.")
        
        # Display chat history
        for msg in st.session_state.chat_history:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                
        # Chat Input
        if prompt := st.chat_input("Ask a question about the video or meeting..."):
            
            # Append user message
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
                
            # Generate AI response
            with st.chat_message("assistant"):
                with st.spinner("Analyzing transcript..."):
                    try:
                        # Redirect stdout here too, to avoid stray prints in UI, but actually we want cleaner UI
                        answer = ask_question(st.session_state.rag_chain, prompt)
                        st.markdown(answer)
                        st.session_state.chat_history.append({"role": "assistant", "content": answer})
                    except Exception as e:
                        st.error(f"Error querying RAG engine: {str(e)}")
                        
    # --- Tab 4: Transcript ---
    with tab_transcript:
        st.markdown("### 📜 Full Extracted Transcript")
        
        # Scrollable container for transcript
        st.markdown(
            f"""
            <div style="max-height: 500px; overflow-y: auto; padding: 15px; background-color: #f8f9fa; border-radius: 8px; border: 1px solid #ddd; color: #333;">
                {res['transcript']}
            </div>
            """, 
            unsafe_allow_html=True
        )
        
        st.download_button(
            label="💾 Download Full Transcript (.txt)",
            data=res['transcript'],
            file_name="transcript.txt",
            mime="text/plain",
            type="secondary"
        )
