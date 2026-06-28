from fastapi import APIRouter, Query, HTTPException
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from pydantic import BaseModel
from db.ConnectQdrant import scroll_user_points, search_points

router = APIRouter()

class SimilarUser(BaseModel):
    user_id: str
    similarity_score: float

@router.get("/similar-users")
async def similar_users(userId: str = Query(...), limit: int = Query(5)) -> list[SimilarUser]:

    target_user_vectors = scroll_user_points(userId)

    if not target_user_vectors:
        raise HTTPException(
            status_code=404,
            detail=f"No events found for user '{userId}'"
        )

    target_profile = np.mean(target_user_vectors, axis=0) #get the average 

    search_results = search_points(target_profile.tolist(), limit=500)

    other_user_profiles = {}

    for result in search_results:
        other_user_id = result.payload.get("user_id", "")

        if other_user_id == userId or other_user_id in other_user_profiles:
            continue  # Skip target user and already processed users

        # Get all vectors for this other user
        other_vectors = scroll_user_points(other_user_id)
        if other_vectors:
            other_user_profiles[other_user_id] = np.mean(other_vectors, axis=0)

    # Step 4: Calculate cosine similarity between target user and each other user
    similar_users_list = []
    target_reshaped = target_profile.reshape(1, -1) # reshape each others_users with the target_users 

    for other_user_id, other_profile in other_user_profiles.items():
        other_reshaped = other_profile.reshape(1, -1)

        # Cosine similarity ranges from -1 to 1 (1 = identical direction)
        cos_sim = cosine_similarity(target_reshaped, other_reshaped)[0][0]

        similar_users_list.append(
            SimilarUser(user_id=other_user_id, similarity_score=round(cos_sim, 4))
        )

    # Step 5: Sort by highest similarity first and return top N
    similar_users_list.sort(key=lambda u: u.similarity_score, reverse=True)

    return similar_users_list[:limit]
