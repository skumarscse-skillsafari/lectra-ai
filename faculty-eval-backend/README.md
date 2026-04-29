# Faculty Evaluation Backend

AI-powered faculty interview and teaching evaluation system backend.

## Setup

1. **Install Python dependencies:**
```bash
pip install -r requirements.txt
```

**Note:** MediaPipe (for advanced video analysis) requires Python 3.10+ due to JAX dependency. 
- If you have Python 3.9, the system will work with basic OpenCV video analysis
- If you have Python 3.10+, you can optionally install: `pip install -r requirements-optional.txt` for enhanced video features

2. **Install FFmpeg** (required for video processing):
   - Windows: Download from https://ffmpeg.org/download.html and add to PATH
   - Linux: `sudo apt-get install ffmpeg`
   - Mac: `brew install ffmpeg`

3. **Install Whisper model:**
   - The first run will automatically download the Whisper model
   - Or manually: `python -c "import whisper; whisper.load_model('base')"`

4. **Set up MongoDB:**
   - Install MongoDB: https://www.mongodb.com/try/download/community
   - Or use MongoDB Atlas (cloud)
   - Update `.env` file with your MongoDB connection string

5. **Set up Google Gemini API:**
   - Get API key from: https://aistudio.google.com/apikey
   - Update `.env` with your `GEMINI_API_KEY` and `GEMINI_MODEL`
   - Default model: `google/gemini-2.0-flash-exp:free`

6. **Create `.env` file:**
```bash
cp .env.example .env
# Edit .env with your configuration
```

7. **Run the server:**
```bash
uvicorn main:app --reload --port 8000
```

## API Endpoints

- `GET /` - Health check
- `POST /upload` - Upload and evaluate teaching demo
- `GET /evaluations` - Get all evaluations
- `GET /evaluations/{id}` - Get specific evaluation

## Evaluation Dimensions

1. **Communication & Delivery (25%)** - Audio/video analysis
2. **Teaching Quality (25%)** - Content explanation quality
3. **Subject Competency (20%)** - Accuracy and knowledge
4. **Bloom's Taxonomy (15%)** - Cognitive depth
5. **GAPE 4.0 (15%)** - Modern pedagogy standards

## Notes

- System works with audio-only uploads (no penalty)
- Video analysis is optional and enhances the communication score
- All scores are explainable with detailed breakdowns

