# Faculty Evaluation Frontend

Next.js frontend for the AI-powered faculty evaluation system.

## Setup

1. **Install dependencies:**
```bash
npm install
```

2. **Run development server:**
```bash
npm run dev
```

3. **Open browser:**
   - Navigate to http://localhost:3000

## Features

- **Upload Page** (`/upload`) - Upload teaching demos with progress tracking
- **Dashboard** (`/dashboard`) - View all evaluations in a table
- **Report Page** (`/report/[id]`) - Detailed evaluation report with Power BI-like charts

## Pages

- `/` - Home page
- `/upload` - Upload teaching demo
- `/dashboard` - Admin dashboard
- `/report/[id]` - Detailed evaluation report

## Charts

Uses Recharts library for:
- Bar charts (pillar scores)
- Pie charts (Bloom's taxonomy distribution)
- Radar charts (performance overview)
- Progress bars (score visualization)

## Backend API

Make sure the backend is running on `http://127.0.0.1:8000`
