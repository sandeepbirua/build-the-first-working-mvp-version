def postman_collection(name: str, endpoints: list[str]) -> dict:
    return {
        "info": {"name": name, "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"},
        "item": [{"name": endpoint, "request": {"method": "GET", "url": endpoint}} for endpoint in endpoints],
    }
