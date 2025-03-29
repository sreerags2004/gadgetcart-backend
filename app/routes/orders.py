import stripe
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse
from db_models.orders import (OrderCreate, OrderRequest, add_order_to_db,
                              get_orders_from_db, get_orders_by_seller_id_from_db,
                              update_order_status, get_orders_by_user_id_from_db)

from config import STRIPE_SECRET_KEY

router = APIRouter()


# Receive order route
@router.post("/orders/", deprecated=True)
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


@router.post("/orders/payment/")
async def create_payment_session(order: OrderRequest):
    try:
        stripe.api_key = STRIPE_SECRET_KEY
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{
                "price_data": {
                    "currency": "inr",
                    "product_data": {"name": "Order Payment"},
                    "unit_amount": order.amount,
                },
                "quantity": 1,
            }],
            mode="payment",
            success_url=f"http://localhost:8080/payment-success?session_id={{CHECKOUT_SESSION_ID}}",
            cancel_url="http://localhost:8080/payment-failed",
            metadata={  # ✅ Add metadata here
                "user_id": order.user_id,
                "user": order.user,
                "address": order.address,
                "phone_number": order.phone_number,
                "product_id": order.product_id
            }
        )
        return {"checkout_url": checkout_session.url, "session_id": checkout_session.id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/orders/confirm/")
async def confirm_payment(request: Request):
    try:
        stripe.api_key = STRIPE_SECRET_KEY
        data = await request.json()
        session_id = data.get("session_id")

        # Retrieve session details from Stripe
        session = stripe.checkout.Session.retrieve(session_id)

        if session.payment_status == "paid":
            # Add order to DB (modify based on your actual order structure)
            order_data = OrderCreate(
                user_id=session["metadata"]["user_id"],
                user=session["metadata"]["user"],
                address=session["metadata"]["address"],
                phone_number=session["metadata"]["phone_number"],
                product_id=session["metadata"]["product_id"],
            )
            await add_order_to_db(order_data)
            return {"message": "Order confirmed"}

        return {"message": "Payment not completed yet"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
