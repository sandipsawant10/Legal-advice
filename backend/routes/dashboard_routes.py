"""
Dashboard data aggregation routes
"""
import logging
from fastapi import APIRouter, HTTPException, Depends
from typing import Dict, Any, List
from auth import verify_token
from services.firebase_service import FirebaseService
from utils.helpers import format_response

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/dashboard/stats")
async def get_dashboard_stats(user_id: str = Depends(verify_token)):
    """Get aggregated dashboard statistics for a user"""
    try:
        logger.info(f"🔍 DASHBOARD STATS - Getting dashboard stats for user: {user_id}")
        
        # Get user documents
        documents = FirebaseService.get_user_documents(user_id)
        logger.info(f"🔍 DASHBOARD STATS - Found {len(documents)} documents for user {user_id}")
        
        # Get user queries
        queries = FirebaseService.get_user_queries(user_id, limit=50)
        logger.info(f"🔍 DASHBOARD STATS - Found {len(queries)} queries for user {user_id}")
        
        # Calculate statistics
        total_documents = len(documents)
        total_queries = len(queries)
        
        # Get recent activity from queries (last 5)
        recent_activity = []
        for query in queries[:5]:
            # Format timestamp properly
            timestamp = query.get('timestamp', '')
            formatted_time = 'Recently'
            
            if timestamp:
                try:
                    # Handle ISO format timestamp
                    from datetime import datetime
                    if isinstance(timestamp, str):
                        dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    else:
                        # Handle Firebase timestamp object
                        dt = datetime.fromtimestamp(timestamp.get('seconds', 0)) if hasattr(timestamp, 'get') else datetime.now()
                    formatted_time = dt.strftime('%Y-%m-%d')
                except Exception as e:
                    logger.warning(f"Could not format timestamp {timestamp}: {e}")
                    formatted_time = 'Recently'
            
            activity = {
                "type": "query",
                "text": f"Asked: \"{query.get('query', '')[:50]}{'...' if len(query.get('query', '')) > 50 else ''}\"",
                "time": formatted_time,
                "doc_name": query.get('doc_name', 'Unknown'),
                "query_id": query.get('query_id')
            }
            recent_activity.append(activity)
        
        # Calculate accuracy rate based on successful responses
        successful_queries = 0
        for query in queries:
            response = query.get('response', {})
            if response and response.get('decision') and response.get('decision') != 'unknown':
                successful_queries += 1
        
        accuracy_rate = round((successful_queries / total_queries) * 100) if total_queries > 0 else 0
        
        dashboard_data = {
            "totalDocuments": total_documents,
            "totalQueries": total_queries,
            "recentActivity": recent_activity,
            "accuracyRate": accuracy_rate,
            "documents": documents[:5],  # Latest 5 documents for quick access
            "queries": queries[:10]      # Latest 10 queries for dashboard preview
        }
        
        logger.info(f"Dashboard stats calculated: {total_documents} docs, {total_queries} queries, {accuracy_rate}% accuracy")
        
        return format_response(
            success=True,
            message="Dashboard statistics retrieved successfully",
            user_id=user_id,
            data=dashboard_data
        )
        
    except Exception as e:
        logger.error(f"Dashboard stats error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve dashboard statistics: {str(e)}")
