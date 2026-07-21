import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

def generate_docs(files: list) -> str:

    # Debug check — if no files came in
    if not files:
        return "⚠️ No files were passed to the doc generator. Please load a repo first."

    llm = ChatGroq(
        model_name="qwen/qwen3.6-27b",
        temperature=0.3,
        groq_api_key=os.getenv("GROQ_API_KEY")
    )

    all_docs = []

    # Only process Python files, limit to 5 to stay within free tier
    py_files = [f for f in files if f["extension"] == ".py"]

    if not py_files:
        return "⚠️ No Python files found in this repository."

    for file in py_files[:5]:

        file_path = file["path"]
        file_content = file["content"]

        if len(file_content.strip()) < 50:
            continue

        prompt = f"""You are a senior software engineer.
Analyze the following Python file and write clear documentation.

File: {file_path}

Code:
{file_content[:2000]}

Write:
1. Purpose - what does this file do?
2. Key functions or classes - list each with a short explanation
3. Dependencies - what does it import?
4. Usage example - how would someone use this?"""

        try:
            response = llm.invoke(prompt)
            doc_text = response.content
            all_docs.append(f"## 📄 `{file_path}`\n\n{doc_text}\n\n---\n")
            print(f"✅ Generated docs for {file_path}")  # shows in terminal
        except Exception as e:
            all_docs.append(f"## 📄 `{file_path}`\n\n⚠️ Error: {str(e)}\n\n---\n")
            print(f"❌ Error on {file_path}: {e}")

    if not all_docs:
        return "⚠️ Files were found but documentation could not be generated. Check your API key and rate limits."

    return "\n".join(all_docs)