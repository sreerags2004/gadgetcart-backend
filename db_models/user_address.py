from pydantic import BaseModel, Field
import uuid

class AddressBase(BaseModel):
    street: str = Field(..., min_length=3, max_length=100)
    house_number: str = Field(..., min_length=1, max_length=20)
    place: str = Field(..., min_length=2, max_length=50)
    pincode: str = Field(..., pattern=r"^\d{6}$", description="6-digit pincode required")
    phone_number: str = Field(..., pattern=r"^\d{10}$", description="10-digit phone number required")

class Address(AddressBase):
    address_id: str = Field(default_factory=lambda: str(uuid.uuid4()))  # ✅ Auto-generate UUID

class AddressCreate(AddressBase):
    """✅ Used for input so users don’t need to send `address_id`"""
    pass
