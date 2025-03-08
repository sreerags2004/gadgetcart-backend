from fastapi import FastAPI, APIRouter, HTTPException, Depends
from pydantic import BaseModel
from db_models.orders import (OrderCreate, add_order_to_db,
                              get_orders_from_db, get_orders_by_seller_id_from_db,
                              update_order_status, get_orders_by_user_id_from_db)

router = APIRouter()

# Define the request model
class OrderRequest(BaseModel):
    user_id: str
    user: str
    address: str
    phone_number: str
    product_id: str


# Receive order route
@router.post("/orders/")
async def receive_order(order: OrderRequest):
    try:
        # Create an order data object
        order_data = OrderCreate(
            user_id=order.user_id,
            user=order.user,
            address=order.address,
            phone_number=order.phone_number,
            product_id=order.product_id
        )

        # Add the order to the database
        order_id = await add_order_to_db(order_data)
        return {"detail": "Order placed successfully", "order_id": order_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {e}")

@router.put("/orders/{order_id}")
async def update_order(order_id: str, status:str):
    try:
        # Add the order to the database
        order_id = await update_order_status(order_id, status)
        return {"detail": "Order placed successfully", "order_id": order_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {e}")

# Receive order route
@router.get("/orders/")
async def get_order_list():
    try:
        order_list = await get_orders_from_db()
        return order_list

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {e}")


@router.get("/sellerorders/{seller_id}")
async def get_seller_order_list(seller_id:str):
    try:
        orders_by_seller = await get_orders_by_seller_id_from_db(seller_id)
        return orders_by_seller

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {e}")


@router.get("/userorders/{user_id}")
async def get_user_order_list(user_id:str):
    try:
        orders_by_user = await get_orders_by_user_id_from_db(user_id)
        return orders_by_user

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {e}")