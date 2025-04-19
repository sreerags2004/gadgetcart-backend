import os

from pydantic import BaseModel, Field
from db_models import review_collection
from bson import ObjectId
from typing import Optional, List
from pymongo.errors import PyMongoError

class ReviewCreate(BaseModel):
    product_id: str
    user_id: str
    username: str
    rating: int = Field(..., ge=1, le=5)
    comment: str = Field(...)


class Review(ReviewCreate):
    id: str
    class Config:
        orm_mode = True

# Database methods
async def add_review_to_db(review_data: ReviewCreate) -> str:
    review_dict = review_data.dict()
    result = await review_collection.insert_one(review_dict)
    return str(result.inserted_id)

async def get_reviews_from_db() -> List[Review]:
    try:
        reviews = []
        async for review in review_collection.find():
            # If the document contains `_id`, it will be mapped to `id`
            review["id"] = str(review.pop("_id"))
            reviews.append(Review(**review))
        return reviews
    except PyMongoError as e:
        print(f"Error fetching reviews: {e}")
        return []

async def get_review_by_id_from_db(review_id: str) -> Optional[Review]:
    review = await review_collection.find_one({"_id": ObjectId(review_id)})
    if review:
        review["id"] = str(review.pop("_id"))
        return Review(**review)
    return None

async def get_reviews_by_seller_id_from_db(seller_id: str) -> List[Review]:
    reviews = await get_reviews_from_db()
    reviews_by_seller_id = list(filter(lambda x : x.seller_id == seller_id, reviews))
    return reviews_by_seller_id

async def update_review_in_db(review_id: str, review_data: dict) -> int:
    update_result = await review_collection.update_one(
        {"_id": ObjectId(review_id)},
        {"$set": review_data}
    )
    return update_result.matched_count

async def delete_review_from_db(review_id: str) -> int:
    delete_result = await review_collection.delete_one({"_id": ObjectId(review_id)})
    return delete_result.deleted_count
