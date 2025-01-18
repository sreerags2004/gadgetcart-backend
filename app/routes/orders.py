from fastapi import FastAPI
from fastapi import APIRouter, HTTPException, Form, Depends
from db_models.orders import OrderCreate, add_order_to_db

router = APIRouter()


# Receive order route
@router.post("/orders/")
async def receive_order(
        name: str = Form(...),
        address: str = Form(...),
        lane: str = Form(...),
        house_number: str = Form(...),
        pincode: str = Form(...),
        phone_number: str = Form(...),
        product_id: str = Form(...),
):
    try:
        # Create an order data object
        order_data = OrderCreate(
            name=name,
            address=address,
            lane=lane,
            house_number=house_number,
            pincode=pincode,
            phone_number=phone_number,
            product_id=product_id,
        )

        # Add the order to the database
        order_id = await add_order_to_db(order_data)
        return {"detail": "Order placed successfully", "order_id": order_id}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"An error occurred: {e}")
