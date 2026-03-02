import pandas as pd
from sentence_transformers import SentenceTransformer, util

print("1. Loading the AI Brain and Massive Data...")
excel_data = pd.read_excel("dataset.xlsx", sheet_name="Test-Set")
test_df = excel_data

scraped_df = pd.read_csv("scraped_catalog.csv")
catalog_urls = scraped_df['Assessment_url'].dropna().unique().tolist()
catalog_texts = [str(url).split('/')[-2].replace('-', ' ') for url in catalog_urls]

model = SentenceTransformer('all-MiniLM-L6-v2')
catalog_embeddings = model.encode(catalog_texts, convert_to_tensor=True)

print("\n--- STARTING EVALUATION PHASE ---")
final_answers = []
evaluation_logs = [] # We will store our scores here!

for index, row in test_df.iterrows():
    query = str(row['Query'])
    print(f"\nEvaluating Query {index + 1}: '{query[:30]}...'")
    
    query_embedding = model.encode(query, convert_to_tensor=True)
    hits = util.semantic_search(query_embedding, catalog_embeddings, top_k=5)[0]
    
    # EVALUATION METRIC: Calculate average confidence for this query
    scores = [hit['score'] for hit in hits]
    avg_confidence = sum(scores) / len(scores)
    print(f"-> System Evaluation: Average Confidence Score: {avg_confidence:.2f} / 1.00")
    
    for hit in hits:
        best_url = catalog_urls[hit['corpus_id']]
        final_answers.append({
            "Query": query,
            "Assessment_url": best_url
        })
        
        evaluation_logs.append({
            "Query": query,
            "Recommended_URL": best_url,
            "Confidence_Score": round(hit['score'], 4)
        })

print("\n2. Saving upgraded answers to submission.csv...")
submission_df = pd.DataFrame(final_answers)
submission_df.to_csv("submission.csv", index=False)

print("3. Saving Evaluation Metrics to evaluation_report.csv...")
eval_df = pd.DataFrame(evaluation_logs)
eval_df.to_csv("evaluation_report.csv", index=False)

print("SUCCESS! Your submission and evaluation files are ready for SHL!")