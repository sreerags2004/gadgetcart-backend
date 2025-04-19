from fastapi import APIRouter
from db_models.reviews import ReviewCreate ,Review, add_review_to_db, get_reviews_from_db
from typing import List

router = APIRouter()

@router.post("/add_review/")
async def add_review(review : ReviewCreate):
    review_id = await add_review_to_db(review)
    return {**review.dict(), "id": review_id}


@router.get("/reviews/", response_model=List[Review])
async def list_reviews():
    return await get_reviews_from_db()







