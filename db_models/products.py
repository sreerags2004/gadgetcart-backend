import os
from bson import ObjectId
from pydantic import BaseModel, Field
from typing import Optional, List
from db_models import product_collection, order_collection  # Import the MongoDB collection
from pymongo.errors import PyMongoError
from  config import BASE_IMAGE_URL
from db_models import review_collection
from db_models.reviews import Review


class ProductBase(BaseModel):
    name: str
    description: str
    category: str
    price: float
    stock: str
    seller_id: str
    image_path: str

class ProductCreate(ProductBase):
    pass

class Product(ProductBase):
    id: str
    avg_rating: float = Field(default=0.0)

class ProductDetails(Product):
    reviews: List[Review]


# Database methods
async def add_product_to_db(product_data: ProductCreate) -> str:
    product_dict = product_data.dict()
    result = await product_collection.insert_one(product_dict)
    return str(result.inserted_id)

async def get_products_from_db() -> List[Product]:
    try:
        products = []
        async for product in product_collection.find():
            # If the document contains `_id`, it will be mapped to `id`
            product["id"] = str(product.pop("_id"))
            product["image_path"] = f"{BASE_IMAGE_URL}{os.path.basename(product['image_path'])}"
            product["avg_rating"] = await get_average_rating(product["id"])
            products.append(Product(**product))
        return products
    except PyMongoError as e:
        print(f"Error fetching products: {e}")
        return []

async def get_reviews_by_product_id(product_id: str) -> List[Review]:
    reviews = []
    cursor = review_collection.find({"product_id": product_id})
    async for doc in cursor:
        doc["id"] = str(doc.pop("_id"))
        reviews.append(Review(**doc))
    return reviews

async def get_product_by_id_from_db(product_id: str) -> Optional[Product]:
    product = await product_collection.find_one({"_id": ObjectId(product_id)})
    if product:
        product["id"] = str(product.pop("_id"))
        product["image_path"] = f"{BASE_IMAGE_URL}{os.path.basename(product['image_path'])}"
        product["avg_rating"] = await get_average_rating(product["id"])
        product["reviews"] = await get_reviews_by_product_id(product_id)
        return ProductDetails(**product)
    return None

async def get_products_by_category_from_db(category : str):
    try:
        products_category = []
        async for product in product_collection.find({"category": category}):
            # If the document contains `_id`, it will be mapped to `id`
            product["id"] = str(product.pop("_id"))
            product["image_path"] = f"{BASE_IMAGE_URL}{os.path.basename(product['image_path'])}"
            product["avg_rating"] = await get_average_rating(product["id"])
            products_category.append(Product(**product))
        return products_category
    except PyMongoError as e:
        print(f"Error fetching products: {e}")
        return []

async def get_products_by_seller_id_from_db(seller_id: str) -> List[Product]:
    products = await get_products_from_db()
    products_by_seller_id = list(filter(lambda x : x.seller_id == seller_id, products))
    return products_by_seller_id

async def update_product_in_db(product_id: str, product_data: dict) -> int:
    update_result = await product_collection.update_one(
        {"_id": ObjectId(product_id)},
        {"$set": product_data}
    )
    return update_result.matched_count

async def delete_product_from_db(product_id: str) -> int:
    delete_result = await product_collection.delete_one({"_id": ObjectId(product_id)})
    return delete_result.deleted_count


async def get_average_rating(product_id: str) -> float:
    pipeline = [
        {"$match": {"product_id": product_id}},
        {"$group": {
            "_id": None,
            "averageRating": {"$avg": "$rating"}
        }}
    ]
    result = await review_collection.aggregate(pipeline).to_list(length=1)

    if result:
        return round(result[0]['averageRating'], 1)
    return 0.0
