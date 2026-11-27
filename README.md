# 🧠 AI Codebase Understanding System

> Upload any GitHub repository → ask questions → understand any codebase instantly using RAG (Retrieval Augmented Generation)

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![LangChain](https://img.shields.io/badge/LangChain-0.3+-green?style=flat-square)
![Streamlit](https://img.shields.io/badge/Streamlit-1.x-red?style=flat-square&logo=streamlit)
![Groq](https://img.shields.io/badge/Groq-Free_Tier-orange?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-purple?style=flat-square)

---

## 📌 What is this?

The **AI Codebase Understanding System** is a Generative AI powered web application that lets you load any public GitHub repository and:

- 💬 **Ask natural language questions** about the codebase and get grounded, accurate answers
- 📚 **Auto-generate documentation** for every Python file
- 🔗 **Visualize dependencies** as an interactive graph
- 🔁 **Detect duplicate code** using embedding similarity
- 🗂️ **Browse the file structure** of the indexed repo
- 🕘 **Resume past sessions** from chat history

Built as a capstone project for the Generative AI module at **Luminar Technolab, Trivandrum**.

---

## 🖼️ Screenshots

### Main Interface — Chat Q&A
> *Paste a GitHub URL in the sidebar, click Analyze Repo, then ask anything*

![Chat Interface](screenshots/chat.png)

### Dependency Graph
> *Interactive visual map of file-level import relationships*

![Dependency Graph](screenshots/dependency_graph.png)

### Auto Documentation
> *Automatically generated docs for every Python file in the repo*

![Documentation](screenshots/documentation.png)

### Chat History
> *Recent sessions saved in the sidebar — click Load to restore a repo URL*

![History](screenshots/history.png)

---

## 🏗️ How it works

```
GitHub URL entered by user
        ↓
ingestor.py     → Clones repo, reads all supported code files
        ↓
chunker.py      → Splits files into 1000-char overlapping chunks
        ↓
rag_pipeline.py → Embeds chunks using HuggingFace all-MiniLM-L6-v2
                  Stores vectors in ChromaDB
        ↓
User asks a question
        ↓
rag_pipeline.py → Retrieves top 5 relevant chunks via cosine similarity
                  Sends chunks + question to Groq LLM
        ↓
app.py          → Displays answer in Streamlit chat UI
```

### What is RAG?
**Retrieval Augmented Generation** — instead of asking the LLM from memory, we first retrieve relevant code chunks from a vector database and include them in the prompt. This grounds the answer in the actual codebase rather than the model's training data.

---

## 🗂️ Project Structure

```
ai-codebase-analyzer/
│
├── app.py                      # Streamlit frontend — main entry point
├── ingestor.py                 # Clone GitHub repo + read all code files
├── chunker.py                  # Split files into overlapping chunks
├── rag_pipeline.py             # Embeddings, ChromaDB, LangChain QA chain
├── history_manager.py          # Save/load/delete chat sessions (JSON)
│
├── features/
│   ├── __init__.py
│   ├── doc_generator.py        # Auto-generate documentation via Groq
│   ├── duplicate_finder.py     # Find similar files using cosine similarity
│   └── dependency_graph.py     # AST parsing + NetworkX + PyVis graph
│
├── .env                        # Your API keys (never commit this)
├── .gitignore
├── requirements.txt
│
├── chroma_db/                  # Auto-created — vector store on disk
├── temp_repo/                  # Auto-created — cloned repo goes here
└── chat_history.json           # Auto-created — saved sessions
```

---

## ⚙️ Tech Stack

| Component | Technology | Purpose |
|---|---|---|
| Frontend | Streamlit | Web UI, chat interface, tabs |
| LLM | ChatGroq (qwen/qwen3.6-27b) | Answer generation |
| RAG Framework | LangChain (LCEL) | Pipeline, retrieval, prompt templates |
| Embeddings | HuggingFace all-MiniLM-L6-v2 | Convert code to vectors (runs locally) |
| Vector DB | ChromaDB | Store and search embeddings |
| Dependency Graph | NetworkX + PyVis | AST parsing → directed graph → HTML |
| Duplicate Finder | sentence-transformers | Cosine similarity across files |
| Repo Cloning | GitPython | Clone GitHub repos programmatically |
| History | JSON file | Save and restore chat sessions |

---

## 🚀 Getting Started

### Prerequisites

- Python 3.10 or higher
- Git installed on your system
- A free [Groq API key](https://console.groq.com)
- VS Code (recommended)

---

### Step 1 — Clone this repository

```bash
git clone https://github.com/Nav-ee-n/ai-codebase-analyzer.git
cd ai-codebase-analyzer
```

---

### Step 2 — Create and activate a virtual environment

```bash
python -m venv venv
```

**Windows:**
```bash
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

You should see `(venv)` appear in your terminal prompt.

---

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages. The first run may take a few minutes as it downloads the HuggingFace embedding model.

---

### Step 4 — Set up your API key

Create a file called `.env` in the project root:

```
GROQ_API_KEY=your_groq_api_key_here
```

To get a free Groq API key:
1. Go to [console.groq.com](https://console.groq.com)
2. Sign up for a free account (no credit card needed)
3. Click **API Keys** → **Create API Key**
4. Copy and paste it into your `.env` file

---

### Step 5 — Run the app

```bash
streamlit run app.py
```

Your browser will automatically open at `http://localhost:8501`

---

## 🎯 How to Use

1. **Paste a GitHub URL** into the sidebar input box
   ```
   https://github.com/pallets/flask
   ```

2. **Click Analyze Repo** — the app will clone the repo and index all files (takes 30–60 seconds depending on repo size)

3. **Ask questions** in the chat box at the bottom of Tab 1:
   - *"How does routing work in this project?"*
   - *"What is the main entry point of this application?"*
   - *"How are errors handled?"*
   - *"What design patterns are used?"*

4. **Explore other tabs:**
   - 📚 Documentation — click Generate Documentation
   - 🔗 Dependency Graph — click Build Dependency Graph
   - 🔁 Duplicate Code — click Find Duplicate Code
   - 🗂️ File Structure — browse all indexed files

5. **Resume sessions** — past repos appear in the sidebar under Recent Sessions. Click Load to restore the URL.

---

## 🔍 Suggested Repos to Try

| Repo | URL | Best for |
|---|---|---|
| Flask | `https://github.com/pallets/flask` | Q&A demo |
| Requests | `https://github.com/psf/requests` | Dependency graph |
| Click | `https://github.com/pallets/click` | Documentation |
| Rich | `https://github.com/Textualize/rich` | All features |

> ⚠️ Avoid very large repos (React, TensorFlow) — they will hit the free tier rate limit.

---

## ⚠️ Known Limitations

- **Free tier rate limits** — Groq's free tier allows ~8K tokens/minute. Large repos may hit this during documentation generation. If this happens, wait 60 seconds and try again.
- **Python files only** for documentation and duplicate detection. The Q&A chat works across all supported file types.
- **Public repos only** — private GitHub repos require authentication which is not currently implemented.
- **Repo size** — very large repos (1000+ files) will be slow to index and may hit token limits.

---

## 🔮 Future Improvements

- [ ] Support for private GitHub repos via personal access token
- [ ] Streaming responses in the chat (word-by-word like ChatGPT)
- [ ] Web scraping to pull README and PyPI dependency info
- [ ] Support for uploading local zip files instead of GitHub URLs
- [ ] Export chat history as PDF

---

## 👤 Author

**Naveen Felix**
- GitHub: [@Nav-ee-n](https://github.com/Nav-ee-n)
- Built as part of the Generative AI module at Luminar Technolab, Trivandrum

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
