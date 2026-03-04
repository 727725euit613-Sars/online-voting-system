import numpy as np
from deepface import DeepFace

THRESHOLD = 0.35


def generate_embedding(image_path):

    try:
        embedding = DeepFace.represent(
            img_path=image_path,
            model_name="ArcFace",
            enforce_detection=True
        )[0]["embedding"]

        return np.array(embedding)

    except Exception as e:
        print("Embedding error:", e)
        return None


def compare_embeddings(emb1, emb2):

    emb1 = np.array(emb1)
    emb2 = np.array(emb2)

    cosine_similarity = np.dot(emb1, emb2) / (
        np.linalg.norm(emb1) * np.linalg.norm(emb2)
    )

    return 1 - cosine_similarity


def is_verified(new_embedding, stored_embedding):

    distance = compare_embeddings(new_embedding, stored_embedding)

    print("Distance:", distance)

    return distance < THRESHOLD