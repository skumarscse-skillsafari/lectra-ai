from pymongo import MongoClient
from datetime import datetime
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
DB_NAME = os.getenv("DB_NAME", "faculty_evaluation")

# Handle MongoDB Atlas connection string (add database name if not in URI)
try:
    client = MongoClient(MONGO_URI)
    # Test connection
    client.admin.command('ping')
    db = client[DB_NAME]
    evaluations_collection = db["evaluations"]
    print(f"[OK] Connected to MongoDB: {DB_NAME}")
except Exception as e:
    print(f"[WARNING] MongoDB connection error: {e}")
    print("[WARNING] Using default local MongoDB connection")
    client = MongoClient("mongodb://localhost:27017/")
    db = client[DB_NAME]
    evaluations_collection = db["evaluations"]

def save_evaluation(evaluation_data: dict) -> str:
    """Save evaluation result to MongoDB"""
    evaluation_data["created_at"] = datetime.utcnow()
    result = evaluations_collection.insert_one(evaluation_data)
    return str(result.inserted_id)

def get_evaluation(evaluation_id: str) -> Optional[dict]:
    """Get evaluation by ID"""
    from bson import ObjectId
    try:
        evaluation = evaluations_collection.find_one({"_id": ObjectId(evaluation_id)})
        if evaluation:
            evaluation["_id"] = str(evaluation["_id"])
        return evaluation
    except:
        return None

def get_all_evaluations() -> list:
    """Get all evaluations"""
    evaluations = list(evaluations_collection.find().sort("created_at", -1))
    for eval in evaluations:
        eval["_id"] = str(eval["_id"])
    return evaluations

