import pandas as pd
import chromadb
from chromadb.utils import embedding_functions
from huggingface_hub import hf_hub_download

# 1. Download official dataset
print("Downloading Saarthi's knowledge base...")
file_path = hf_hub_download(
    repo_id="JDhruv14/Bhagavad-Gita_Dataset", 
    filename="geeta_dataset.csv", 
    repo_type="dataset"
)

# 2. Setup Local Vector DB
client = chromadb.PersistentClient(path="./saarthi_db")

# FIX: Use SentenceTransformerEmbeddingFunction for LOCAL execution (no API key needed)
local_ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

collection = client.get_or_create_collection(
    name="gita_wisdom", 
    embedding_function=local_ef
)

# 3. Process and Index
df = pd.read_csv(file_path)
print(f"Indexing {len(df)} verses into Saarthi's memory...")

# Prepare data for batch insertion (faster)
documents = []
metadatas = []
ids = []

for idx, row in df.iterrows():
    text_content = f"Chapter {row['chapter']}, Verse {row['verse']}: {row['hindi']} | {row['english']}"
    documents.append(text_content)
    metadatas.append({"ch": int(row['chapter']), "vs": int(row['verse'])})
    ids.append(f"v_{row['chapter']}_{row['verse']}")

# Add in batches to avoid memory overhead
collection.add(
    documents=documents,
    metadatas=metadatas,
    ids=ids
)

print("[OK] Success! Saarthi's local brain is initialized.")