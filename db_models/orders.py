from bson import ObjectId
from pydantic import BaseModel, Field
from typing import Optional, List
from db_models import order_collection  # Import the MongoDB collection
from pymongo.errors import PyMongoError

class OrderBase(BaseModel):
    name: str
    address: str
    lane: str
    house_number: str
    pincode: str
    phone_number: str
    product_id: str

class OrderCreate(OrderBase):
    pass

class Order(OrderBase):
    id: str
    class Config:
        orm_mode = True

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

async def delete_order_from_db(order_id: str) -> int:
    delete_result = await order_collection.delete_one({"_id": ObjectId(order_id)})
    return delete_result.deleted_count
