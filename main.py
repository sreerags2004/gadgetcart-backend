from re import search

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from config import STATIC_IMAGE_BASE_PATH, SIDEBAR_IMAGES_PATH
from app.routes import users, products , orders , user_address, images, reviews, search
'''from db_models import sync_all_products'''

app = FastAPI(
    title="My API",
    description="My API description",
    version="1.0.0",
    openapi_url="/api/openapi.json"  # Customize the URL
)
app.mount("/images", StaticFiles(directory=STATIC_IMAGE_BASE_PATH), name="images")
app.mount("/sidebar/images", StaticFiles(directory=SIDEBAR_IMAGES_PATH), name="images")

# Add CORS middleware to allow requests from all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins, or specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Include user-related routes
app.include_router(users.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(user_address.router)
app.include_router(images.router)
app.include_router(reviews.router)
app.include_router(search.router)


# Run the sync_all_products function on startup
@app.on_event("startup")
async def on_startup():
    # Sync products with Elasticsearch
    pass
 #   await sync_all_products()

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
