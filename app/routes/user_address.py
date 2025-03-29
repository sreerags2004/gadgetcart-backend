from fastapi import APIRouter, HTTPException
from db_models import address_collection
from db_models.user_address import Address, AddressCreate
import uuid

router = APIRouter()


# ✅ Add Address (User doesn't send address_id)
@router.post("/add_address/")
async def add_address(user_id: str, address: AddressCreate):
    new_address = Address(**address.dict(), address_id=str(uuid.uuid4()))  # ✅ Auto-generate UUID

    await address_collection.update_one(
        {"user_id": user_id},
        {"$push": {"addresses": new_address.dict()}},  # Append to addresses list
        upsert=True
    )

    return {"message": "Address added successfully", "address_id": new_address.address_id}


# ✅ Get All Addresses for a User
@router.get("/get_addresses/{user_id}")
async def get_addresses(user_id: str):
    user_data = await address_collection.find_one({"user_id": user_id}, {"_id": 0, "addresses": 1})

    if not user_data or "addresses" not in user_data:
        raise HTTPException(status_code=404, detail="No addresses found for this user")

    return {"user_id": user_id, "addresses": user_data["addresses"]}


# ✅ Get a Single Address by Address ID
@router.get("/get_address/{user_id}/{address_id}")
async def get_single_address(user_id: str, address_id: str):
    user_data = await address_collection.find_one({"user_id": user_id}, {"_id": 0, "addresses": 1})

    if not user_data or "addresses" not in user_data:
        raise HTTPException(status_code=404, detail="User has no addresses")

    address = next((addr for addr in user_data["addresses"] if addr["address_id"] == address_id), None)

    if not address:
        raise HTTPException(status_code=404, detail="Address not found")

    return {"user_id": user_id, "address": address}


# ✅ Update Address (User sends address_id)
@router.put("/update_address/")
async def update_address(user_id: str, address_id: str, updated_address: AddressCreate):
    result = await address_collection.update_one(
        {"user_id": user_id, "addresses.address_id": address_id},
        {"$set": {"addresses.$": {**updated_address.dict(), "address_id": address_id}}}  # Keep same address_id
    )

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Address not found")

    return {"message": "Address updated successfully"}


# ✅ Delete Address
@router.delete("/delete_address/")
async def delete_address(user_id: str, address_id: str):
    result = await address_collection.update_one(
        {"user_id": user_id},
        {"$pull": {"addresses": {"address_id": address_id}}}  # Remove address from list
    )

    if result.modified_count == 0:
        raise HTTPException(status_code=404, detail="Address not found")

    return {"message": "Address deleted successfully"}
