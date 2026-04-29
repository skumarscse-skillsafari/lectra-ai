# Complete Setup Guide - AI Faculty Evaluation System

## Prerequisites

### Backend Requirements
- Python 3.9+
- MongoDB (local or Atlas)
- FFmpeg (for video processing)
- Ollama (optional, for advanced NLP analysis)

### Frontend Requirements
- Node.js 18+
- npm or yarn

## Step-by-Step Setup

### 1. Backend Setup

```bash
cd faculty-eval-backend

# Create virtual environment (if not already created)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install FFmpeg
# Windows: Download from https://ffmpeg.org/download.html and add to PATH
# Linux: sudo apt-get install ffmpeg
# Mac: brew install ffmpeg

# Set up MongoDB
# Option 1: Local MongoDB
# Download from https://www.mongodb.com/try/download/community
# Start MongoDB service

# Option 2: MongoDB Atlas (Cloud)
# Create account at https://www.mongodb.com/cloud/atlas
# Get connection string

# Create .env file
cp .env.example .env
# Edit .env with your MongoDB URI

# Install Whisper model (first run will auto-download)
python -c "import whisper; whisper.load_model('base')"

# Optional: Set up Ollama for advanced NLP
# Install from https://ollama.ai/
ollama pull mistral
# Or: ollama pull llama2

# Run backend server
uvicorn main:app --reload --port 8000
```

### 2. Frontend Setup

```bash
cd faculty-eval-frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

### 3. Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Testing the System

1. **Upload a Test File:**
   - Go to http://localhost:3000/upload
   - Fill in candidate information
   - Upload an audio (.mp3, .wav) or video (.mp4, .webm) file
   - Wait for evaluation to complete

2. **View Results:**
   - After upload, you'll be redirected to the detailed report
   - Or go to Dashboard to see all evaluations

## System Architecture

### Evaluation Pipeline

1. **File Upload** → FastAPI receives audio/video
2. **Audio Extraction** → FFmpeg extracts audio from video (if needed)
3. **Speech-to-Text** → Whisper transcribes audio
4. **Audio Analysis** → Librosa analyzes speech parameters
5. **Video Analysis** → OpenCV/MediaPipe analyzes delivery (if video present)
6. **NLP Analysis** → NLTK + Ollama analyze teaching content
7. **Scoring** → Five dimensions calculated with weights
8. **Storage** → MongoDB stores complete evaluation
9. **Visualization** → Frontend displays Power BI-like charts

### Five Evaluation Dimensions

1. **Communication & Delivery (25%)**
   - Audio: Pronunciation, fluency, pace, volume, tone, filler words
   - Video: Eye contact, expressions, gestures, posture (if available)

2. **Teaching Quality (25%)**
   - Structure, clarity, flow, examples, analogies, questions

3. **Subject Competency (20%)**
   - Accuracy, terminology, completeness, error detection

4. **Bloom's Taxonomy (15%)**
   - Remember, Understand, Apply, Analyze, Evaluate, Create

5. **GAPE 4.0 Pedagogy (15%)**
   - Student-centric, outcome-based, engagement, industry relevance

## Troubleshooting

### Backend Issues

**Whisper not working:**
- Ensure you have internet connection for first download
- Check disk space (models are ~500MB)
- Try: `pip install --upgrade openai-whisper`

**FFmpeg not found:**
- Ensure FFmpeg is in PATH
- Test: `ffmpeg -version`

**MongoDB connection error:**
- Check MongoDB is running
- Verify connection string in .env
- Test: `mongosh` or `mongo`

**Ollama not responding:**
- Ensure Ollama is running: `ollama serve`
- Check model is installed: `ollama list`
- System works without Ollama (uses fallback heuristics)

### Frontend Issues

**Charts not displaying:**
- Ensure recharts is installed: `npm install recharts`
- Check browser console for errors

**API connection error:**
- Verify backend is running on port 8000
- Check CORS settings in main.py
- Test API directly: http://localhost:8000/

## Production Deployment

### Backend
- Use production ASGI server: `gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker`
- Set up environment variables properly
- Use MongoDB Atlas for cloud database
- Configure proper CORS origins

### Frontend
- Build: `npm run build`
- Start: `npm start`
- Or deploy to Vercel/Netlify

## File Structure

```
Ai_Interview_Analyser/
├── faculty-eval-backend/
│   ├── main.py                 # FastAPI app
│   ├── evaluation_engine.py    # Main orchestrator
│   ├── audio_analyzer.py       # Audio analysis
│   ├── video_analyzer.py       # Video analysis
│   ├── nlp_analyzer.py         # NLP analysis
│   ├── database.py             # MongoDB operations
│   ├── requirements.txt        # Python dependencies
│   └── uploads/                # Uploaded files (gitignored)
│
└── faculty-eval-frontend/
    ├── src/app/
    │   ├── page.js              # Home page
    │   ├── upload/page.js       # Upload page
    │   ├── dashboard/page.js    # Admin dashboard
    │   └── report/[id]/page.js  # Detailed report
    └── package.json             # Node dependencies
```

## Notes

- System works with **audio-only** uploads (no penalty)
- Video analysis is **optional** and enhances scores
- All scores are **explainable** with detailed breakdowns
- Evaluation takes 1-3 minutes depending on file size
- Large files may take longer to process

## Support

For issues or questions, check:
- Backend logs: Console output from uvicorn
- Frontend logs: Browser developer console
- MongoDB logs: Check MongoDB service logs

