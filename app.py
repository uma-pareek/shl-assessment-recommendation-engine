import pandas as pd
from sentence_transformers import SentenceTransformer, util
from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn

print("1. Loading the Massive Scraped Catalog and AI Brain...")
scraped_df = pd.read_csv("scraped_catalog.csv")
catalog_urls = scraped_df['Assessment_url'].dropna().unique().tolist()
catalog_texts = [str(url).split('/')[-2].replace('-', ' ') for url in catalog_urls]

model = SentenceTransformer('all-MiniLM-L6-v2')
catalog_embeddings = model.encode(catalog_texts, convert_to_tensor=True)

app = FastAPI()

class QueryRequest(BaseModel):
    query: str

@app.get("/health")
def health_check():
    return {"status": "healthy"}

# THIS IS THE NEW "GET" ENDPOINT THEY ASKED FOR
@app.get("/search")
def search_get(query: str):
    query_embedding = model.encode(query, convert_to_tensor=True)
    hits = util.semantic_search(query_embedding, catalog_embeddings, top_k=5)[0]
    
    results = []
    for hit in hits:
        idx = hit['corpus_id']
        results.append({
            "url": catalog_urls[idx],
            "name": catalog_texts[idx].title(),
            "confidence_score": round(hit['score'], 4)
        })
    return {"recommended_assessments": results}

@app.post("/recommend")
def recommend_post(request: QueryRequest):
    return search_get(request.query)

if __name__ == "__main__":
    print("Starting the upgraded API server...")
    uvicorn.run(app, host="127.0.0.1", port=8000)