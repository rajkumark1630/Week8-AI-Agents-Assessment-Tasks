
import json
import numpy as np

from sentence_transformers import SentenceTransformer

from agent.database import get_connection

# Load local embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# Create embedding
def create_embedding(text):

    vector = model.encode(text)

    return vector.tolist()


# Save long-term memory
def save_long_term_memory(run_id, facts):

    conn = get_connection()

    try:
        for fact in facts[:3]:

            embedding = create_embedding(fact)

            conn.execute("""
                INSERT INTO memories
                (run_id, fact, embedding)
                VALUES (?, ?, ?)
            """, (
                run_id,
                fact,
                json.dumps(embedding)
            ))

        conn.commit()

    finally:
        conn.close()


# Retrieve relevant memories
def retrieve_memory(query, top_k=3):

    query_vector = np.array(
        create_embedding(query)
    )

    conn = get_connection()

    try:
        rows = conn.execute("""
            SELECT fact, embedding
            FROM memories
            WHERE embedding IS NOT NULL
        """).fetchall()

    finally:
        conn.close()

    results = []

    for row in rows:

        stored_vector = np.array(
            json.loads(row["embedding"])
        )

        similarity = np.dot(
            query_vector, stored_vector
        ) / (
            np.linalg.norm(query_vector)
            * np.linalg.norm(stored_vector)
            + 1e-10
        )

        results.append({
            "fact": row["fact"],
            "similarity": float(similarity)
        })

    results.sort(
        key=lambda x: x["similarity"],
        reverse=True
    )

    return results[:top_k]


if __name__ == "__main__":

    save_long_term_memory(
        "test-run",
        [
            "March sales were 482000",
            "Company refunds take 5 business days"
        ]
    )

    print("Retrieved memories:")

    memories = retrieve_memory("March sales")

    for memory in memories:
        print(memory)
