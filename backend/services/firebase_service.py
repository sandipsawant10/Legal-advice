"""
Firebase database and storage operations
"""
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime
from firebase_admin import db, storage
from config import is_firebase_initialized
from utils.helpers import is_credential_error

logger = logging.getLogger(__name__)

class FirebaseService:
    """Service class for Firebase operations"""
    
    @staticmethod
    def get_db_ref():
        """Get database reference with error handling"""
        try:
            if not is_firebase_initialized():
                logger.warning("Firebase not initialized, database operations unavailable")
                return None
            return db.reference()
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            return None
    
    @staticmethod
    def get_storage_bucket():
        """Get storage bucket with error handling"""
        try:
            if not is_firebase_initialized():
                logger.warning("Firebase not initialized, storage operations unavailable")
                return None
            return storage.bucket()
        except Exception as e:
            logger.error(f"Storage connection error: {e}")
            return None
    
    @staticmethod
    def store_user_data(user_id: str, user_data: Dict[str, Any]) -> bool:
        """Store user data in Firebase Realtime Database"""
        try:
            db_ref = FirebaseService.get_db_ref()
            if not db_ref:
                return False
            
            user_ref = db_ref.child("users").child(user_id)
            user_ref.set(user_data)
            return True
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase credential error storing user data: {e}")
            else:
                logger.error(f"Error storing user data: {e}")
            return False
    
    @staticmethod
    def get_user_data(user_id: str) -> Optional[Dict[str, Any]]:
        """Get user data from Firebase Realtime Database"""
        try:
            db_ref = FirebaseService.get_db_ref()
            if not db_ref:
                return None
            
            user_ref = db_ref.child("users").child(user_id)
            return user_ref.get()
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase credential error getting user data: {e}")
            else:
                logger.error(f"Error getting user data: {e}")
            return None
    
    @staticmethod
    def store_document(user_id: str, doc_name: str, doc_data: Dict[str, Any]) -> bool:
        """Store document data in Firebase Realtime Database"""
        try:
            db_ref = FirebaseService.get_db_ref()
            if not db_ref:
                return False
            
            doc_ref = db_ref.child("users").child(user_id).child("documents").child(doc_name)
            doc_ref.set(doc_data)
            return True
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase credential error storing document: {e}")
            else:
                logger.error(f"Error storing document: {e}")
            return False
    
    @staticmethod
    def get_document(user_id: str, doc_name: str) -> Optional[Dict[str, Any]]:
        """Get document data from Firebase Realtime Database"""
        try:
            db_ref = FirebaseService.get_db_ref()
            if not db_ref:
                return None
            
            doc_ref = db_ref.child("users").child(user_id).child("documents").child(doc_name)
            return doc_ref.get()
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase credential error getting document: {e}")
            else:
                logger.error(f"Error getting document: {e}")
            return None
    
    @staticmethod
    def get_user_documents(user_id: str) -> List[Dict[str, Any]]:
        """Get all documents for a user"""
        try:
            db_ref = FirebaseService.get_db_ref()
            if not db_ref:
                return []
            
            docs_ref = db_ref.child("users").child(user_id).child("documents")
            docs_data = docs_ref.get() or {}
            
            documents = []
            for doc_name, doc_data in docs_data.items():
                documents.append({
                    "doc_name": doc_data.get("doc_name", doc_name),
                    "sections": doc_data.get("sections", []),
                    "timestamp": doc_data.get("timestamp"),
                    "file_url": doc_data.get("file_url")
                })
            
            # Sort by timestamp (newest first)
            documents.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            return documents
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase credential error getting user documents: {e}")
            else:
                logger.error(f"Error getting user documents: {e}")
            return []
    
    @staticmethod
    def delete_document(user_id: str, doc_name: str) -> bool:
        """Delete document from Firebase"""
        try:
            db_ref = FirebaseService.get_db_ref()
            if not db_ref:
                return False
            
            # Get document data first
            doc_ref = db_ref.child("users").child(user_id).child("documents").child(doc_name)
            doc_data = doc_ref.get()
            
            if not doc_data:
                return False
            
            # Delete from Firebase Storage
            bucket = FirebaseService.get_storage_bucket()
            if bucket and doc_data.get("file_url"):
                try:
                    blob_name = f"documents/{user_id}/{doc_name}.pdf"
                    blob = bucket.blob(blob_name)
                    blob.delete()
                except Exception as e:
                    logger.warning(f"Could not delete file from storage: {e}")
            
            # Delete document data
            doc_ref.delete()
            
            # Delete related queries
            queries_ref = db_ref.child("users").child(user_id).child("queries")
            queries = queries_ref.get() or {}
            for query_id, query_data in queries.items():
                if query_data.get("doc_name") == doc_name:
                    queries_ref.child(query_id).delete()
            
            return True
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase credential error deleting document: {e}")
            else:
                logger.error(f"Error deleting document: {e}")
            return False
    
    @staticmethod
    def upload_file_to_storage(file_path: str, user_id: str, doc_name: str) -> Optional[str]:
        """Upload file to Firebase Storage and return public URL"""
        try:
            bucket = FirebaseService.get_storage_bucket()
            if not bucket:
                return None
            
            blob_name = f"documents/{user_id}/{doc_name}.pdf"
            blob = bucket.blob(blob_name)
            blob.upload_from_filename(file_path)
            
            # Make the blob publicly readable
            blob.make_public()
            return blob.public_url
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase Storage credential error: {e}")
            else:
                logger.error(f"Storage upload error: {e}")
            return None
    
    @staticmethod
    def store_query(user_id: str, query_data: Dict[str, Any]) -> bool:
        """Store query and response in Firebase"""
        try:
            db_ref = FirebaseService.get_db_ref()
            if not db_ref:
                return False
            
            import uuid
            query_id = str(uuid.uuid4())
            query_ref = db_ref.child("users").child(user_id).child("queries").child(query_id)
            query_ref.set(query_data)
            return True
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase credential error storing query: {e}")
            else:
                logger.error(f"Error storing query: {e}")
            return False
    
    @staticmethod
    def get_user_queries(user_id: str, doc_name: str = None, start_date: str = None, limit: int = 50) -> List[Dict[str, Any]]:
        """Get query history for a user"""
        try:
            db_ref = FirebaseService.get_db_ref()
            if not db_ref:
                return []
            
            queries_ref = db_ref.child("users").child(user_id).child("queries")
            queries_data = queries_ref.get() or {}
            
            history = []
            for query_id, query_data in queries_data.items():
                # Filter by doc_name if provided
                if doc_name and query_data.get("doc_name") != doc_name:
                    continue
                
                # Filter by start_date if provided
                if start_date:
                    try:
                        from datetime import datetime
                        query_timestamp = datetime.fromisoformat(query_data.get("timestamp", ""))
                        start_timestamp = datetime.strptime(start_date, "%Y-%m-%d")
                        if query_timestamp < start_timestamp:
                            continue
                    except:
                        continue
                
                history.append(query_data)
            
            # Sort by timestamp (newest first) and apply limit
            history.sort(key=lambda x: x.get("timestamp", ""), reverse=True)
            
            if limit and limit > 0:
                history = history[:limit]
            
            return history
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase credential error getting queries: {e}")
            else:
                logger.error(f"Error getting queries: {e}")
            return []
    
    @staticmethod
    def update_user_profile(user_id: str, profile_data: Dict[str, Any]) -> bool:
        """Update user profile in Firebase"""
        try:
            db_ref = FirebaseService.get_db_ref()
            if not db_ref:
                return False
            
            user_ref = db_ref.child("users").child(user_id)
            user_ref.update(profile_data)
            return True
            
        except Exception as e:
            if is_credential_error(str(e)):
                logger.warning(f"Firebase credential error updating profile: {e}")
            else:
                logger.error(f"Error updating profile: {e}")
            return False
    
    @staticmethod
    def get_current_timestamp() -> str:
        """Get current timestamp in ISO format"""
        return datetime.now().isoformat()