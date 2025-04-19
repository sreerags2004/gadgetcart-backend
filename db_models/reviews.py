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


async def add_review_to_db(review_data: ReviewCreate) -> str:
    review_dict = review_data.dict()

    # Check if a review already exists with the same user_id and product_id
    filter_query = {"user_id": review_data.user_id, "product_id": review_data.product_id}

    # If a review exists, we update it, otherwise, we insert a new one.
    update_result = await review_collection.update_one(
        filter_query,
        {"$set": review_dict},
        upsert=True  # If no match found, insert a new document
    )

    # If an update happens, we return the existing review's ID
    if update_result.upserted_id:
        return str(update_result.upserted_id)  # Inserted a new review
    else:
        # If no new document was inserted, return the updated review's ID
        existing_review = await review_collection.find_one(filter_query)
        return str(existing_review["_id"])  # Updated an existing review


# Database methods
async def review_available(user_id: str, product_id: str) -> bool:
    result = await review_collection.find_one({"user_id": user_id, "product_id": product_id})
    return result is not None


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
