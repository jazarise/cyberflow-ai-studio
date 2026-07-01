from typing import List, Any, Dict

class Paginator:
    """Standardized pagination formatting for API responses."""
    
    @staticmethod
    def paginate(items: List[Any], offset: int, limit: int) -> Dict[str, Any]:
        total = len(items)
        sliced_items = items[offset:offset+limit]
        
        return {
            "data": sliced_items,
            "meta": {
                "total": total,
                "offset": offset,
                "limit": limit,
                "has_more": offset + limit < total
            }
        }
