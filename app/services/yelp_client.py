import httpx
from typing import Any, Dict, List, Optional


class YelpClient:
    BASE_URL = "https://api.yelp.com/v3"

    def __init__(self, api_key: str):
        self.api_key = api_key

    async def search_businesses(
        self,
        term: str,
        location: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """
        Search Yelp businesses.
        Either provide location OR latitude/longitude.
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "accept": "application/json",
        }

        params: Dict[str, Any] = {
            "term": term,
            "limit": limit,
            "sort_by": "best_match",
        }

        if latitude is not None and longitude is not None:
            params["latitude"] = latitude
            params["longitude"] = longitude
        elif location:
            params["location"] = location
        else:
            raise ValueError("Either location or latitude/longitude must be provided.")

        async with httpx.AsyncClient(timeout=20.0) as client:
            response = await client.get(
                f"{self.BASE_URL}/businesses/search",
                headers=headers,
                params=params,
            )
            response.raise_for_status()
            data = response.json()

        businesses = data.get("businesses", [])
        normalized = []

        for biz in businesses:
            normalized.append(
                {
                    "id": biz.get("id"),
                    "name": biz.get("name"),
                    "rating": biz.get("rating"),
                    "review_count": biz.get("review_count"),
                    "price": biz.get("price"),
                    "phone": biz.get("display_phone"),
                    "url": biz.get("url"),
                    "categories": [c.get("title") for c in biz.get("categories", [])],
                    "address": ", ".join(biz.get("location", {}).get("display_address", [])),
                    "coordinates": biz.get("coordinates", {}),
                }
            )

        return normalized