from fastapi import APIRouter, Query
from elasticsearch import Elasticsearch
from config import INDEX_NAME

router = APIRouter()
#es = Elasticsearch("http://localhost:9200")  # Assuming local Elastic

'''@router.get("/search")
async def search_products(q: str = Query(..., min_length=1)):
    result = es.search(
        index=INDEX_NAME,
        body={
            "query": {
                "bool": {
                    "should": [
                        {"match_phrase_prefix": {"name": q}},
                        {"match_phrase_prefix": {"description": q}}
                    ]
                }
            }
        }
    )
    return [hit['_source'] for hit in result['hits']['hits']]'''

from fastapi import APIRouter, Query, HTTPException
from db_models import product_collection  # MongoDB collection
from pymongo import TEXT
import re



@router.get("/search/")
async def search_products(q: str = Query(..., min_length=1)):
    try:
        # Build case-insensitive regex query
        regex_query = {"$regex": re.escape(q), "$options": "i"}

        cursor = product_collection.find({
            "$or": [
                {"name": regex_query},
                {"description": regex_query},
                {"category": regex_query}
            ]
        })

        products = []
        async for product in cursor:
            product["id"] = str(product.pop("_id"))  # Convert ObjectId to string
            products.append(product)

        return products

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))



