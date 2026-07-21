from sentence_transformers import SentenceTransformer
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity

model = SentenceTransformer("all-MiniLM-L6-v2")

def find_duplicates(files: list[dict], threshold: float = 0.92) -> list[tuple]:
    py_files = [f for f in files if f["extension"] == ".py"]
    if len(py_files) < 2:
        return []
    contents = [f["content"][:1000] for f in py_files]
    embeddings = model.encode(contents)
    sim_matrix = cosine_similarity(embeddings)
    duplicates = []
    for i in range(len(py_files)):
        for j in range(i + 1, len(py_files)):
            if sim_matrix[i][j] >= threshold:
                duplicates.append((
                    py_files[i]["path"],
                    py_files[j]["path"],
                    round(float(sim_matrix[i][j]), 3)
                ))
    return duplicates