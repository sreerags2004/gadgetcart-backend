# db_models/__init__.py
import motor.motor_asyncio

# MongoDB client setup
client = motor.motor_asyncio.AsyncIOMotorClient("mongodb://localhost:27017")  # Use your MongoDB connection string
db = client["gadgetcart"]  # Database name

# Initialize MongoDB collections here, so they are available when models are imported
product_collection = db["products"]  # Example collection for products
order_collection = db["orders"]
address_collection = db["addresses"]
review_collection = db["reviews"]

