from bson import ObjectId
from pydantic import BaseModel, Field
from typing import Optional, List
from db_models import order_collection, product_collection  # Import the MongoDB collection
from pymongo.errors import PyMongoError
from fastapi import HTTPException

class OrderBase(BaseModel):
    user_id: str
    user: str
    address: str
    phone_number: str
    product_id: str
    status: str = 'IN-PROGRESS'

class OrderCreate(OrderBase):
    pass

class Order(OrderBase):
    id: str
    class Config:
        orm_mode = True

class OrderDetails(Order):
    product_name: str
    seller_contact: str

# Define the request model
# class OrderRequest(BaseModel):
#     user_id: str
#     user: str
#     address: str
#     phone_number: str
#     product_id: str

class OrderRequest(BaseModel):
    user_id: str
    user: str
    address: str
    phone_number: str
    product_id: str
    amount: int

# Database methods
async def add_order_to_db(order_data: OrderCreate) -> str:
    order_dict = order_data.dict()
    result = await order_collection.insert_one(order_dict)
    return str(result.inserted_id)

async def get_orders_from_db() -> List[Order]:
    try:
        orders = []
        async for order in order_collection.find():
            order["id"] = str(order.pop("_id"))
            orders.append(Order(**order))
        return orders
    except PyMongoError as e:
        print(f"Error fetching orders: {e}")
        return []

async def get_order_by_id_from_db(order_id: str) -> Optional[Order]:
    order = await order_collection.find_one({"_id": ObjectId(order_id)})
    if order:
        order["id"] = str(order.pop("_id"))
        return Order(**order)
    return None

async def update_order_status(order_id: str, status: str):
    # Convert order_id to ObjectId if necessary
    try:
        order_object_id = ObjectId(order_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid order ID format")

    update_result = await order_collection.update_one(
        {"_id": order_object_id},  # Ensure proper filtering by ObjectId
        {"$set": {"status": status}}  # Correctly updating only the status field
    )

    if update_result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Order not found")

    return {"message": "Order status updated successfully"}

async def get_orders_by_seller_id_from_db(seller_id: str) -> List:
    seller_orders = []
    # Use async for to iterate over the cursor
    async for product in product_collection.find({"seller_id": seller_id}):
        # Fetch orders for each product
        async for order in order_collection.find({"product_id": str(product["_id"])}):
            order["product_name"], order["id"], order["seller_contact"] = (product["name"], str(order.pop("_id")),
                                                                           product["seller_id"])
            order_details = OrderDetails(**order)
            seller_orders.append(order_details)  # Append each order to the list
    return seller_orders


async def get_orders_by_user_id_from_db(user_id: str) -> List:
    user_orders = []
    async for order in order_collection.find({"user_id": user_id}):
        product = await product_collection.find_one({"_id": ObjectId(order["product_id"])})
        order["product_name"], order["id"], order["seller_contact"] = (product["name"], str(order.pop("_id")),
                                                                       product["seller_id"])
        order_details = OrderDetails(**order)
        user_orders.append(order_details)  # Append each order to the list
    return user_orders


async def delete_order_from_db(order_id: str) -> int:
    delete_result = await order_collection.delete_one({"_id": ObjectId(order_id)})
    return delete_result.deleted_count