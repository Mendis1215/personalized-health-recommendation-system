"""
MongoDB Database Layer for HealthGuard AI.
Handles connection management, patient profile indexing, assessment persistence,
and historical trend querying with graceful offline fallbacks.
"""

import os
from typing import Dict, List, Any, Optional
from datetime import datetime
import pymongo
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "health_recommendation_db")


class MongoDatabase:
    """
    MongoDB Connection and Data Access Layer for HealthGuard AI.
    """

    def __init__(self, uri: Optional[str] = None, db_name: Optional[str] = None):
        self.uri = uri or MONGO_URI
        self.db_name = db_name or MONGO_DB_NAME
        self.client: Optional[pymongo.MongoClient] = None
        self.db = None
        self._is_connected = False
        self._connection_error: Optional[str] = None

        self.connect()

    def connect(self) -> bool:
        """Attempt connection to MongoDB with a short timeout."""
        try:
            # 5 second timeout for reliable Atlas SRV/TLS connection without hanging
            self.client = pymongo.MongoClient(
                self.uri,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000
            )
            # Trigger quick server info call to verify connection
            self.client.admin.command("ping")
            self.db = self.client[self.db_name]
            self._is_connected = True
            self._connection_error = None
            self._setup_indexes()
            return True
        except (ConnectionFailure, ServerSelectionTimeoutError, Exception) as err:
            self._is_connected = False
            self._connection_error = str(err)
            return False

    def is_available(self) -> bool:
        """Check if MongoDB is actively reachable."""
        if not self._is_connected or self.client is None:
            # Try reconnecting once
            return self.connect()
        try:
            self.client.admin.command("ping")
            return True
        except Exception:
            self._is_connected = False
            return False

    def get_status(self) -> Dict[str, Any]:
        """Return connectivity metadata for the /health endpoint."""
        available = self.is_available()
        return {
            "connected": available,
            "database": self.db_name,
            "error": None if available else self._connection_error
        }

    def _setup_indexes(self):
        """Set up indexes for fast lookups on patients and timestamps."""
        if self.db is None:
            return
        try:
            # Patients collection
            self.db.patients.create_index("patient_id", unique=True)
            self.db.patients.create_index("email", sparse=True)
            # Assessments collection
            self.db.assessments.create_index("assessment_id", unique=True)
            self.db.assessments.create_index([("patient_id", pymongo.ASCENDING), ("created_at", pymongo.DESCENDING)])
            self.db.assessments.create_index("created_at")
        except Exception:
            pass

    def save_assessment(
        self,
        patient_data: Dict[str, Any],
        predictions: Dict[str, Any],
        recommendations: Dict[str, Any],
        patient_id: Optional[str] = None,
        patient_name: Optional[str] = None,
        patient_email: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Save a real patient's health assessment to MongoDB.

        Returns
        -------
        dict
            Dict containing inserted assessment_id, patient_id, and status.
        """
        if not self.is_available():
            return {
                "saved": False,
                "reason": "Database is currently offline or unreachable."
            }

        now = datetime.utcnow()
        pid = patient_id or f"P-{int(now.timestamp())}"
        aid = f"ASM-{int(now.timestamp() * 1000)}"

        # 1. Update or create patient record
        patient_doc = {
            "patient_id": pid,
            "name": patient_name or f"Patient {pid}",
            "email": patient_email or "",
            "age": patient_data.get("Age"),
            "gender": patient_data.get("gender"),
            "last_assessed_at": now
        }
        self.db.patients.update_one(
            {"patient_id": pid},
            {"$set": patient_doc, "$setOnInsert": {"created_at": now}},
            upsert=True
        )

        # 2. Insert assessment record
        assessment_doc = {
            "assessment_id": aid,
            "patient_id": pid,
            "created_at": now,
            "raw_biomarkers": patient_data,
            "predictions": predictions,
            "recommendations": recommendations,
            "wellness_score": recommendations.get("wellness_score", 0.0),
            "overall_status": recommendations.get("overall_status", "Optimal")
        }
        self.db.assessments.insert_one(assessment_doc)

        return {
            "saved": True,
            "patient_id": pid,
            "assessment_id": aid,
            "created_at": now.isoformat()
        }

    def _enrich_assessments(self, docs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Format timestamps and attach patient profile metadata (name, email)."""
        if not docs or self.db is None:
            return docs

        patient_ids = list({d.get("patient_id") for d in docs if d.get("patient_id")})
        patient_map: Dict[str, Dict[str, Any]] = {}
        if patient_ids:
            for p in self.db.patients.find({"patient_id": {"$in": patient_ids}}, {"_id": 0}):
                patient_map[p["patient_id"]] = p

        for doc in docs:
            if isinstance(doc.get("created_at"), datetime):
                doc["created_at"] = doc["created_at"].isoformat()
            p_info = patient_map.get(doc.get("patient_id"), {})
            doc.setdefault("patient_name", p_info.get("name", ""))
            doc.setdefault("patient_email", p_info.get("email", ""))
        return docs

    def get_assessment_by_id(self, assessment_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve a single saved assessment document by its assessment_id."""
        if not self.is_available():
            return None

        doc = self.db.assessments.find_one({"assessment_id": assessment_id}, {"_id": 0})
        if not doc:
            return None

        return self._enrich_assessments([doc])[0]

    def get_patient_history(self, patient_id: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Retrieve historical assessment records for a given patient."""
        if not self.is_available():
            return []

        cursor = self.db.assessments.find(
            {"patient_id": patient_id},
            {"_id": 0}
        ).sort("created_at", pymongo.DESCENDING).limit(limit)

        return self._enrich_assessments(list(cursor))

    def get_recent_assessments(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Retrieve recent assessments across all patients for the dashboard."""
        if not self.is_available():
            return []

        cursor = self.db.assessments.find(
            {},
            {"_id": 0}
        ).sort("created_at", pymongo.DESCENDING).limit(limit)

        return self._enrich_assessments(list(cursor))


# Cached global instance
db_instance = MongoDatabase()
