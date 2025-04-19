from fastapi import APIRouter, HTTPException
import os
from typing import List

router = APIRouter()

STATIC_IMAGE_BASE_PATH = "G:/bca_project/gadgetcart-frontend/public/images"  # Path to your images folder
BASE_URL = "http://localhost:8000/sidebar/images/"  # The base URL to access the images


@router.get("/sidebar_images_path", response_model=List[str])
async def get_filenames(path: str = STATIC_IMAGE_BASE_PATH):
    # Check if the given path exists and is a directory
    if not os.path.isdir(path):
        raise HTTPException(status_code=400, detail="Invalid path")

    # Get a list of filenames in the given directory
    try:
        filenames = os.listdir(path)

        # Filter to return only image files and prepend the base URL to each filename
        image_urls = [BASE_URL + filename for filename in filenames if
                      filename.lower().endswith(('jpg', 'jpeg', 'png', 'gif'))]

        return image_urls
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading directory: {str(e)}")
