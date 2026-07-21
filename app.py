import streamlit as st
import os
from history_manager import load_history, save_session, delete_session, clear_all_history
from ingestor import clone_repo, load_files
from chunker import chunk_files
from rag_pipeline import build_vectorstore, build_qa_chain
from features.doc_generator import generate_docs
from features.duplicate_finder import find_duplicates
from features.dependency_graph import build_dependency_graph, graph_to_pyvis_html
import streamlit.components.v1 as components

# ─── Page config ───────────────────────────────────────────────
st.set_page_config(
    page_title="AI Codebase Analyzer",
    layout="wide",
    page_icon="🧠"
)

# ─── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
.stApp { background-color: #0f1117; color: #e0e0e0; }
[data-testid="stSidebar"] {
    background-color: #161b22;
    border-right: 1px solid #30363d;
    padding-top: 20px;
}
.main-title {
    font-size: 2.2rem; font-weight: 700;
    background: linear-gradient(90deg, #58a6ff, #a371f7);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    margin-bottom: 0.2rem;
}
.sub-title { color: #8b949e; font-size: 0.95rem; margin-bottom: 2rem; }
.status-box {
    background-color: #1c2a1e; border: 1px solid #2ea043;
    border-radius: 8px; padding: 12px 16px;
    color: #3fb950; font-size: 0.9rem; margin-bottom: 1rem;
}
.chat-user {
    background-color: #1f2937; border-left: 3px solid #58a6ff;
    border-radius: 8px; padding: 12px 16px; margin: 8px 0;
    color: #e0e0e0; font-size: 0.95rem;
}
.chat-assistant {
    background-color: #161b22; border-left: 3px solid #a371f7;
    border-radius: 8px; padding: 12px 16px; margin: 8px 0;
    color: #e0e0e0; font-size: 0.95rem; line-height: 1.6;
}
.chat-label-user { font-size: 0.75rem; color: #58a6ff; font-weight: 600; margin-bottom: 4px; }
.chat-label-assistant { font-size: 0.75rem; color: #a371f7; font-weight: 600; margin-bottom: 4px; }
.stTabs [data-baseweb="tab-list"] {
    background-color: #161b22; border-radius: 8px; padding: 4px; gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 6px; color: #8b949e; font-weight: 500; padding: 8px 16px;
}
.stTabs [aria-selected="true"] { background-color: #21262d; color: #e0e0e0; }
.stButton > button {
    background: linear-gradient(90deg, #1f6feb, #8957e5);
    color: white; border: none; border-radius: 8px;
    padding: 8px 20px; font-weight: 600; width: 100%; transition: opacity 0.2s;
}
.stButton > button:hover { opacity: 0.85; }
.stTextInput > div > div > input {
    background-color: #21262d; border: 1px solid #30363d;
    border-radius: 8px; color: #e0e0e0;
}
.dup-card {
    background-color: #2d1f1f; border: 1px solid #f85149;
    border-radius: 8px; padding: 12px 16px; margin: 8px 0;
    color: #ffa198; font-size: 0.9rem;
}
.file-item {
    background-color: #161b22; border: 1px solid #30363d;
    border-radius: 6px; padding: 6px 12px; margin: 4px 0;
    color: #8b949e; font-size: 0.85rem; font-family: monospace;
}
.doc-output {
    background-color: #161b22; border: 1px solid #30363d;
    border-radius: 8px; padding: 20px; margin-top: 10px;
}
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ─── Session state ──────────────────────────────────────────────
if "qa_chain" not in st.session_state:
    st.session_state.qa_chain = None
if "files" not in st.session_state:
    st.session_state.files = []
if "messages" not in st.session_state:
    st.session_state.messages = []
if "repo_loaded" not in st.session_state:
    st.session_state.repo_loaded = False
if "repo_name" not in st.session_state:
    st.session_state.repo_name = ""
if "current_repo_url" not in st.session_state:
    st.session_state.current_repo_url = ""
if "prefill_url" not in st.session_state:
    st.session_state.prefill_url = ""

# ─── Sidebar ───────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 🧠 AI Codebase Analyzer")
    st.markdown("---")
    st.markdown("**Load a GitHub Repository**")

    repo_url = st.text_input(
        "GitHub URL",
        placeholder="https://github.com/user/repo",
        label_visibility="collapsed",
        key="repo_url_input",
        value=st.session_state.get("prefill_url", "")
    )

    # Clear prefill after it has been used to fill the box
    if st.session_state.prefill_url:
        st.session_state.prefill_url = ""

    load_btn = st.button("🚀 Analyze Repo")

    if st.session_state.repo_loaded:
        st.markdown(f"""
        <div class='status-box'>
        ✅ Repo loaded<br>
        <span style='color:#8b949e; font-size:0.8rem'>{st.session_state.repo_name}</span><br>
        <span style='color:#8b949e; font-size:0.8rem'>{len(st.session_state.files)} files indexed</span>
        </div>
        """, unsafe_allow_html=True)

    # ── Chat History Section ────────────────────────────────
    st.markdown("---")
    st.markdown("**🕘 Recent Sessions**")

    history = load_history()

    if not history:
        st.markdown(
            "<div style='color:#8b949e; font-size:0.82rem'>No history yet. Load a repo to start.</div>",
            unsafe_allow_html=True
        )
    else:
        if st.button("🗑️ Clear All History", key="clear_all"):
            clear_all_history()
            st.rerun()

        for i, session in enumerate(history):
            with st.container():
                st.markdown(f"""
                <div style='background:#161b22; border:1px solid #30363d;
                border-radius:8px; padding:10px 12px; margin-bottom:6px;'>
                    <div style='color:#58a6ff; font-size:0.88rem; font-weight:600'>
                        📁 {session['repo_name']}
                    </div>
                    <div style='color:#8b949e; font-size:0.75rem; margin-top:2px'>
                        🕘 {session['timestamp']}
                    </div>
                    <div style='color:#8b949e; font-size:0.75rem'>
                        💬 {session['message_count']} messages
                    </div>
                </div>
                """, unsafe_allow_html=True)

                col1, col2 = st.columns([3, 1])
                with col1:
                    if st.button("Load", key=f"load_hist_{i}"):
                        st.session_state.prefill_url = session["repo_url"]
                        st.rerun()
                with col2:
                    if st.button("❌", key=f"del_hist_{i}"):
                        delete_session(session["repo_url"])
                        st.rerun()

    st.markdown("---")
    st.markdown("""
    <div style='color:#8b949e; font-size:0.8rem'>
    <b>How to use</b><br><br>
    1. Paste a GitHub URL above<br>
    2. Click Analyze Repo<br>
    3. Ask questions in the chat<br>
    4. Explore other tabs for docs,<br>
    &nbsp;&nbsp;&nbsp;graphs and more
    </div>
    """, unsafe_allow_html=True)

# ─── Load repo ─────────────────────────────────────────────────
if load_btn and repo_url:
    progress = st.progress(0, text="Starting...")
    try:
        progress.progress(10, text="📥 Cloning repository...")
        repo_path = clone_repo(repo_url)

        progress.progress(35, text="📂 Reading files...")
        files = load_files(repo_path)
        st.session_state.files = files

        progress.progress(55, text="✂️ Chunking code...")
        docs = chunk_files(files)

        progress.progress(70, text="🧠 Creating embeddings...")
        vs = build_vectorstore(docs)

        progress.progress(90, text="⚡ Building QA chain...")
        st.session_state.qa_chain = build_qa_chain(vs)

        st.session_state.repo_loaded = True
        st.session_state.repo_name = repo_url.split("/")[-1]
        st.session_state.current_repo_url = repo_url
        st.session_state.messages = []

        # ✅ Save to history immediately when repo is loaded
        save_session(
            repo_url=repo_url,
            repo_name=repo_url.split("/")[-1],
            messages=[]
        )

        progress.progress(100, text="✅ Done!")
        st.rerun()
    except Exception as e:
        progress.empty()
        st.error(f"❌ Error: {e}")

# ─── Main header ───────────────────────────────────────────────
st.markdown('<div class="main-title">🧠 AI Codebase Analyzer</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Upload a GitHub repo · Ask questions · Understand any codebase instantly</div>', unsafe_allow_html=True)

# ─── Tabs ──────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "💬 Ask Questions",
    "📚 Documentation",
    "🔗 Dependency Graph",
    "🔁 Duplicate Code",
    "🗂️ File Structure"
])

# ── Tab 1: Chat ─────────────────────────────────────────────────
with tab1:
    if not st.session_state.repo_loaded:
        st.info("👈 Load a GitHub repo from the sidebar to start asking questions.")
    else:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.markdown(f"""
                <div class='chat-label-user'>YOU</div>
                <div class='chat-user'>{msg['content']}</div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class='chat-label-assistant'>AI</div>
                <div class='chat-assistant'>{msg['content']}</div>
                """, unsafe_allow_html=True)

        if prompt := st.chat_input("Ask anything about the codebase..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.spinner("🤔 Thinking..."):
                answer = st.session_state.qa_chain.invoke(prompt)
            st.session_state.messages.append({"role": "assistant", "content": answer})

            # ✅ Save to history only after a message — inside the if block
            save_session(
                repo_url=st.session_state.current_repo_url,
                repo_name=st.session_state.repo_name,
                messages=st.session_state.messages
            )
            st.rerun()  # ✅ rerun only after a message, not on every load

# ── Tab 2: Documentation ────────────────────────────────────────
with tab2:
    if not st.session_state.repo_loaded:
        st.info("👈 Load a GitHub repo first.")
    else:
        st.markdown("Generate documentation for the top Python files in this repo.")
        if st.button("📝 Generate Documentation"):
            with st.spinner("✍️ Generating documentation... this may take 30-60 seconds"):
                try:
                    docs_text = generate_docs(st.session_state.files)
                    st.markdown(f'<div class="doc-output">{docs_text}</div>', unsafe_allow_html=True)
                except Exception as e:
                    st.error(f"Error: {e}")

# ── Tab 3: Dependency Graph ─────────────────────────────────────
with tab3:
    if not st.session_state.repo_loaded:
        st.info("👈 Load a GitHub repo first.")
    else:
        st.markdown("Visual map of how files import and depend on each other.")
        if st.button("🔗 Build Dependency Graph"):
            with st.spinner("🔗 Building dependency graph..."):
                try:
                    G = build_dependency_graph(st.session_state.files)
                    html = graph_to_pyvis_html(G)
                    components.html(html, height=520)
                except Exception as e:
                    st.error(f"Error: {e}")

# ── Tab 4: Duplicate Finder ─────────────────────────────────────
with tab4:
    if not st.session_state.repo_loaded:
        st.info("👈 Load a GitHub repo first.")
    else:
        st.markdown("Finds Python files that are suspiciously similar to each other.")
        if st.button("🔍 Find Duplicate Code"):
            with st.spinner("🔍 Scanning files for duplicates..."):
                try:
                    dups = find_duplicates(st.session_state.files)
                    if dups:
                        st.markdown(f"**Found {len(dups)} potential duplicate(s):**")
                        for a, b, score in dups:
                            st.markdown(f"""
                            <div class='dup-card'>
                            ⚠️ <b>{a}</b><br>
                            &nbsp;&nbsp;&nbsp;≈ similar to <b>{b}</b><br>
                            &nbsp;&nbsp;&nbsp;Similarity score: <b>{score}</b>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.success("✅ No duplicate files found above the 92% similarity threshold.")
                except Exception as e:
                    st.error(f"Error: {e}")

# ── Tab 5: File Structure ───────────────────────────────────────
with tab5:
    if not st.session_state.repo_loaded:
        st.info("👈 Load a GitHub repo first.")
    else:
        st.markdown(f"**{len(st.session_state.files)} files indexed from this repo:**")
        for f in st.session_state.files:
            st.markdown(f"<div class='file-item'>📄 {f['path']}</div>", unsafe_allow_html=True)