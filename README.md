# Party Planner AI

## Setup Instructions

### Backend (FastAPI)
1. Navigate to `backend` directory.
2. Create a virtual environment: `python3 -m venv venv`
3. Activate it: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Run the server: `uvicorn backend.main:app --reload`

### Frontend (Next.js)
1. Navigate to `frontend` directory.
2. Install dependencies: `npm install`
3. Run the dev server: `npm run dev`

## Notes
- You will need to set up environment variables (e.g., `AI_API_KEY`) for the AI features to work.
