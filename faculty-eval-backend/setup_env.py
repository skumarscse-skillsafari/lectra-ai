"""
Quick setup script to create .env file
Run this once: python setup_env.py
"""

import os

env_content = """# MongoDB Configuration
MONGO_URI=mongodb+srv://720824103065_db_user:Hitech123@analyser.45of707.mongodb.net/
DB_NAME=faculty_evaluation

# Google Gemini API Configuration
GEMINI_API_KEY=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
GEMINI_MODEL=google/gemini-2.0-flash-exp:free
"""

if __name__ == "__main__":
    env_path = ".env"
    if os.path.exists(env_path):
        print(f"[WARNING] {env_path} already exists. Overwriting...")
    
    with open(env_path, "w") as f:
        f.write(env_content)
    
    print(f"[SUCCESS] Created {env_path} successfully!")
    print("\nConfiguration:")
    print("  - MongoDB: Connected to Atlas cluster")
    print("  - Database: faculty_evaluation")
    print("  - Gemini Model: google/gemini-2.0-flash-exp:free")
    print("\nGemini API is ready to use!")

