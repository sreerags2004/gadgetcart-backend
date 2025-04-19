import os
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, status
from db_models.products import ProductCreate, Product, add_product_to_db, get_products_from_db, \
    get_product_by_id_from_db, get_products_by_seller_id_from_db, update_product_in_db, delete_product_from_db, \
    ProductDetails

from pymongo.errors import DuplicateKeyError

from typing import List, Optional
import uuid

router = APIRouter()

UPLOAD_DIRECTORY = r"G:\bca_project\images"  # Directory to save uploaded images
os.makedirs(UPLOAD_DIRECTORY, exist_ok=True)


# Add product route
@router.post("/products/", response_model=Product)
async def add_product(
        name: str = Form(...),
        description: str = Form(...),
        category: str = Form(...),
        price: float = Form(...),
        stock: str = Form(...),
        seller_id: str = Form(...),
        image: UploadFile = File(...),
):
    try:
        # Save the uploaded image file
        file_path = os.path.join(UPLOAD_DIRECTORY, f"{str(uuid.uuid4())}{os.path.splitext(image.filename)[-1]}")
        with open(file_path, "wb") as f:
            f.write(await image.read())

        product_data = ProductCreate(
            name=name,
            description=description,
            category=category,
            price=price,
            stock=stock,
            seller_id=seller_id,
            image_path=file_path
        )
        product_id = await add_product_to_db(product_data)
        return {**product_data.dict(), "id": product_id}

    except DuplicateKeyError as er:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Product name : {name} already exists. Add model name or give another name"
        )


# Get all products
@router.get("/products/", response_model=List[Product])
async def list_products():
    return await get_products_from_db()


# Get product by ID
@router.get("/products/{product_id}", response_model=ProductDetails)
async def get_product(product_id: str):
    product = await get_product_by_id_from_db(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.put("/products/{product_id}")
async def update_product(
        product_id: str,
        name: Optional[str] = Form(None),
        category: Optional[str] = Form(None),
        description: Optional[str] = Form(None),
        price: Optional[float] = Form(None),
        stock: Optional[str] = Form(None),
        image: Optional[UploadFile] = File(None),
):
    # Initialize the fields that will be updated
    updated_fields = {}

    # Check if each field is provided and add to the update dictionary
    if name:
        updated_fields["name"] = name
    if description:
        updated_fields["description"] = description
    if price:
        updated_fields["price"] = price
    if category:
        updated_fields["category"]=category
    if stock:
        updated_fields["stock"] = stock
    if image:
        file_path = os.path.join(UPLOAD_DIRECTORY, image.filename)
        with open(file_path, "wb") as f:
            f.write(await image.read())
        updated_fields["image_path"] = file_path

    if not updated_fields:
        raise HTTPException(status_code=400, detail="No fields provided for update.")

    # Perform the update in the database
    updated = await update_product_in_db(product_id, updated_fields)
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")

    # Return the updated product data along with the ID
    return {**updated_fields, "id": product_id}



# Delete product
@router.delete("/products/{product_id}")
async def delete_product(product_id: str):
    deleted_count = await delete_product_from_db(product_id)
    if not deleted_count:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"detail": "Product deleted successfully"}




@router.get("/sellerproducts/{seller_id}", response_model=List[Product])
async def get_seller_products(seller_id: str):
    products = await get_products_by_seller_id_from_db(seller_id)
    if not products:
        raise HTTPException(status_code=404, detail="No products found for this seller.")
    return products




# ✏️ Update a product (Seller can update their own products)
@router.put("/products/{product_id}")
async def update_product(
        product_id: str,
        name: Optional[str] = Form(None),
        category: Optional[str] = Form(None),
        description: Optional[str] = Form(None),
        price: Optional[float] = Form(None),
        stock: Optional[str] = Form(None),
        image: Optional[UploadFile] = File(None),
):
    updated_fields = {}

    if name:
        updated_fields["name"] = name
    if category:
        updated_fields["category"] = category
    if description:
        updated_fields["description"] = description
    if price:
        updated_fields["price"] = price
    if stock:
        updated_fields["stock"] = stock
    if image:
        file_path = os.path.join(UPLOAD_DIRECTORY, f"{uuid.uuid4()}{os.path.splitext(image.filename)[-1]}")
        with open(file_path, "wb") as f:
            f.write(await image.read())
        updated_fields["image_path"] = file_path

    if not updated_fields:
        raise HTTPException(status_code=400, detail="No fields provided for update.")

    updated = await update_product_in_db(product_id, updated_fields)
    if not updated:
        raise HTTPException(status_code=404, detail="Product not found")

    return {**updated_fields, "id": product_id}





@router.delete("/products/{product_id}")
async def delete_product(product_id: str):
    deleted_count = await delete_product_from_db(product_id)
    if not deleted_count:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"detail": "Product deleted successfully"}