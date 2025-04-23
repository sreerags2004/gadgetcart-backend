import asyncio
from functools import wraps
from elasticsearch import Elasticsearch
from config import INDEX_NAME

# Initialize Elasticsearch instance
es = Elasticsearch("http://localhost:9200")

# Run synchronous functions in a background thread
def run_in_thread(func, *args, **kwargs):
    loop = asyncio.get_event_loop()
    return loop.run_in_executor(None, func, *args, **kwargs)

def es_sync(action: str):
    """
    Decorator to sync Elasticsearch with MongoDB actions.
    :param action: "index", "update", or "delete"
    """
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            response = await func(*args, **kwargs)

            try:
                if action == "index":
                    doc = response.copy()
                    doc_id = doc.pop("id")
                    # Perform the index operation in the background thread
                    await run_in_thread(es.index, INDEX_NAME, doc_id, doc)

                elif action == "update":
                    doc_id = response.get("id")
                    updated_fields = response.copy()
                    updated_fields.pop("id")
                    # Perform the update operation in the background thread
                    await run_in_thread(es.update, INDEX_NAME, doc_id, {"doc": updated_fields})

                elif action == "delete":
                    product_id = kwargs.get("product_id")
                    # Perform the delete operation in the background thread
                    await run_in_thread(es.delete, INDEX_NAME, product_id, {"ignore": [404]})

            except Exception as e:
                print(f"Elasticsearch sync error ({action}):", e)

            return response

        return wrapper
    return decorator
