# ⚙️ Configuration Guide

This document covers everything you need to know to set up, configure, and run the AI Codebase Understanding System on your own machine.

---

## 📋 System Requirements

| Requirement | Minimum | Recommended |
|---|---|---|
| Python | 3.10 | 3.11+ |
| RAM | 4 GB | 8 GB |
| Storage | 2 GB free | 5 GB free |
| Internet | Required | Required |
| OS | Windows 10 / macOS / Linux | Any |

> 💡 The HuggingFace embedding model (`all-MiniLM-L6-v2`) downloads automatically on first run and is cached locally (~90 MB). After the first run it works offline for embeddings.

---

## 📦 Dependencies

All dependencies are listed in `requirements.txt`. Here is what each one does:

| Package | Version | Purpose |
|---|---|---|
| `streamlit` | ≥1.32 | Web frontend |
| `langchain` | ≥0.3 | RAG framework core |
| `langchain-core` | ≥0.3 | Prompts, runnables, output parsers |
| `langchain-groq` | ≥0.2 | Groq LLM integration |
| `langchain-chroma` | ≥0.1 | ChromaDB integration |
| `langchain-huggingface` | ≥0.1 | HuggingFace embeddings |
| `langchain-text-splitters` | ≥0.3 | Code chunking |
| `langchain-community` | ≥0.3 | Community integrations |
| `chromadb` | ≥0.5 | Vector database |
| `sentence-transformers` | ≥3.0 | Embedding model + duplicate detection |
| `gitpython` | ≥3.1 | Clone GitHub repos |
| `networkx` | ≥3.0 | Dependency graph logic |
| `pyvis` | ≥0.3 | Interactive graph rendering |
| `python-dotenv` | ≥1.0 | Load `.env` API keys |
| `beautifulsoup4` | ≥4.12 | Web scraping (GitHub repo info) |
| `pygments` | ≥2.0 | Code syntax support |
| `tiktoken` | ≥0.7 | Token counting |

---

## 🔑 Environment Variables

Create a file named `.env` in the project root. This file must **never be committed to GitHub**.

```env
GROQ_API_KEY=your_groq_api_key_here
```

### Getting a Groq API Key (Free)

1. Visit [https://console.groq.com](https://console.groq.com)
2. Click **Sign Up** — no credit card required
3. Once logged in, go to **API Keys** in the left sidebar
4. Click **Create API Key**
5. Give it a name (e.g. `codebase-analyzer`)
6. Copy the key — it starts with `gsk_`
7. Paste it into your `.env` file:
   ```
   GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

> ⚠️ Never share your API key publicly or commit it to GitHub. The `.gitignore` already excludes `.env`.

### Groq Free Tier Limits

| Limit | Value |
|---|---|
| Requests per minute | 30 RPM |
| Requests per day | 1,000 RPD |
| Tokens per minute | 8,000 TPM |
| Tokens per day | 200,000 TPD |

These limits are generous enough for development and portfolio demos.

---

## 🤖 LLM Model Configuration

The LLM model is set in two places. If you want to change the model, update both files.

### `rag_pipeline.py` — for Q&A chat

```python
llm = ChatGroq(
    model_name="qwen/qwen3.6-27b",   # ← change model here
    temperature=0.2,                  # ← 0=factual, 1=creative
    groq_api_key=os.getenv("GROQ_API_KEY")
)
```

### `features/doc_generator.py` — for documentation generation

```python
llm = ChatGroq(
    model_name="qwen/qwen3.6-27b",   # ← change model here
    temperature=0.3,
    groq_api_key=os.getenv("GROQ_API_KEY")
)
```

### Available Groq Models (as of July 2026)

| Model | Context | Speed | Best for |
|---|---|---|---|
| `qwen/qwen3.6-27b` | 32K | Fast | Default — recommended |
| `openai/gpt-oss-120b` | 8K | Fast | Higher quality answers |
| `llama-3.1-8b-instant` | 128K | Very fast | Quick responses |

> ⚠️ `llama3-70b-8192` and `mixtral-8x7b-32768` are **decommissioned** — do not use them.

---

## 🧠 Embedding Model Configuration

The embedding model is set in `rag_pipeline.py`:

```python
EMBED_MODEL = "all-MiniLM-L6-v2"
```

This model:
- Downloads automatically on first run (~90 MB)
- Runs **locally on your CPU** — no API needed
- Produces 384-dimensional vectors
- Is cached in `~/.cache/huggingface/` after first download

To use a different embedding model, replace the string with any model from [HuggingFace](https://huggingface.co/models?pipeline_tag=sentence-similarity):

```python
EMBED_MODEL = "all-mpnet-base-v2"        # higher quality, slower
EMBED_MODEL = "all-MiniLM-L12-v2"        # balanced
EMBED_MODEL = "paraphrase-MiniLM-L3-v2"  # fastest, lower quality
```

> ⚠️ If you change the embedding model after already indexing a repo, delete the `chroma_db/` folder and re-index. Mixed embeddings from different models will give wrong results.

---

## 📁 Chunking Configuration

Controlled in `chunker.py`:

```python
splitter = RecursiveCharacterTextSplitter(
    chunk_size=1000,      # max characters per chunk
    chunk_overlap=100,    # overlap between chunks
    separators=["\nclass ", "\ndef ", "\n\n", "\n", " "]
)
```

| Parameter | Default | Effect of increasing | Effect of decreasing |
|---|---|---|---|
| `chunk_size` | 1000 | More context per chunk, fewer chunks | Less context, more precise retrieval |
| `chunk_overlap` | 100 | Less chance of cutting context | Faster, less redundancy |

---

## 🔍 Retrieval Configuration

Controlled in `rag_pipeline.py`:

```python
retriever = vectorstore.as_retriever(search_kwargs={"k": 5})
```

`k=5` means the top 5 most relevant chunks are retrieved for each question. Increase for broader answers, decrease for more focused ones.

---

## 🔁 Duplicate Detection Threshold

Controlled in `features/duplicate_finder.py`:

```python
def find_duplicates(files: list, threshold: float = 0.92):
```

| Threshold | Behaviour |
|---|---|
| `0.99` | Only flags near-identical files |
| `0.92` | Default — flags very similar files |
| `0.85` | Flags loosely similar files (more false positives) |

---

## 📂 Supported File Types

Controlled in `ingestor.py`:

```python
SUPPORTED_EXTENSIONS = {'.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rs', '.md'}
```

To add more file types, add their extension to this set:

```python
SUPPORTED_EXTENSIONS = {'.py', '.js', '.ts', '.java', '.cpp', '.c', '.go', '.rs', '.md', '.rb', '.php', '.swift'}
```

---

## 🕘 Chat History Configuration

Controlled in `history_manager.py`:

```python
HISTORY_FILE = "chat_history.json"   # file location
history = history[:10]               # max sessions stored
```

To change how many sessions are saved, update the slice number:

```python
history = history[:20]   # keep last 20 sessions
```

The history file is stored in the project root and is excluded from Git via `.gitignore`.

---

## 📄 Documentation Generation Limit

Controlled in `features/doc_generator.py`:

```python
for file in py_files[:5]:    # only processes first 5 Python files
    ...
    {file_content[:2000]}    # only sends first 2000 chars per file
```

These limits exist to stay within Groq's free tier rate limits. Increase them if you have a paid Groq plan:

```python
for file in py_files[:15]:       # process more files
    ...
    {file_content[:4000]}         # send more of each file
```

---

## 🗄️ Vector Store

ChromaDB stores embeddings in the `chroma_db/` folder in the project root. This folder is created automatically.

**To clear the vector store** (e.g. if you want to re-index from scratch):

```bash
# Windows
rmdir /s /q chroma_db

# Mac/Linux
rm -rf chroma_db
```

Then re-run the app and load your repo again.

---

## 🚫 .gitignore

The following are excluded from Git and should never be committed:

```gitignore
venv/               # virtual environment
.env                # API keys
chroma_db/          # vector database (large, re-creatable)
temp_repo/          # cloned repos (temporary)
chat_history.json   # personal session data
__pycache__/        # Python cache
*.pyc               # compiled Python files
```

---

## 🐛 Common Errors and Fixes

### `ModuleNotFoundError: No module named 'langchain_groq'`
```bash
pip install langchain-groq
```

### `AuthenticationError` or `401 Unauthorized`
Your `.env` file is missing or the API key is wrong. Check:
- File is named exactly `.env` (not `.env.txt`)
- No spaces around the `=` sign
- Key starts with `gsk_`

### `RateLimitError` from Groq
You hit the free tier limit. Wait 60 seconds and try again. Or reduce the number of files processed in `doc_generator.py`.

### `[WinError 5] Access is denied` on Windows
This is a Git file permission issue fixed in `ingestor.py` with `force_remove()`. Make sure you have the latest version of `ingestor.py`.

### `streamlit: command not found`
Your venv is not activated. Run:
```bash
# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### ChromaDB gives wrong answers after changing embedding model
Delete `chroma_db/` folder and re-index the repo.

---

## 📞 Support

If you run into issues not covered here, open a GitHub Issue at:
```
https://github.com/Nav-ee-n/ai-codebase-analyzer/issues
```
