import motor.motor_asyncio
from elasticsearch import Elasticsearch
from config import INDEX_NAME
import asyncio

# MongoDB client setup
client = motor.motor_asyncio.AsyncIOMotorClient("mongodb://localhost:27017")  # Use your MongoDB connection string
db = client["gadgetcart"]  # Database name

# Initialize MongoDB collections here, so they are available when models are imported
product_collection = db["products"]  # Example collection for products
order_collection = db["orders"]
address_collection = db["addresses"]
review_collection = db["reviews"]

# Elasticsearch client setup
#es = Elasticsearch("http://localhost:9200")

# Ensure index exists
'''def create_index():
    if not es.indices.exists(index=INDEX_NAME):
        es.indices.create(index=INDEX_NAME, body={
            "mappings": {
                "properties": {
                    "id": {"type": "text"},
                    "name": {"type": "text"},
                    "description": {"type": "text"},
                    "category": {"type": "text"},
                    "price": {"type": "float"},
                    "stock": {"type": "text"},
                    "seller_id": {"type": "text"},
                    "image_path": {"type": "text"},
                }
            }
        })'''

# Sync all products to Elasticsearch using asyncio.to_thread
'''async def sync_all_products():
    async for document in product_collection.find():
        document["id"] = str(document.pop("_id"))
        try:
            # Run the index operation in a separate thread
            response = await asyncio.to_thread(
                es.index,
                index=INDEX_NAME,  # index as a keyword argument
                id=document["id"],  # id as a keyword argument
                document={key: value for key, value in document.items()}  # document as a keyword argument
            )
            print(f"Successfully indexed product: {document['id']}")
        except Exception as e:
            print(f"Error indexing product {document['id']}: {e}")'''
