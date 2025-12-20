from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from backend.api import auth, chat, planning, suggestions

app = FastAPI(title="Party Planner API", version="0.1.0")

# Create generated_images directory if it doesn't exist
images_dir = Path("backend/generated_images")
images_dir.mkdir(exist_ok=True)

# Mount static files for generated images
app.mount("/images", StaticFiles(directory=str(images_dir)), name="images")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(chat.router, prefix="/api/chat", tags=["chat"])
app.include_router(planning.router, prefix="/api/planning", tags=["planning"])
app.include_router(suggestions.router, prefix="/api/suggestions", tags=["suggestions"])

# Dynamic Import for Config Router to avoid circular deps if any, but standard import is fine
from backend.api import config, social, images, rooms, party_plans, explore, agents, settings
app.include_router(config.router, prefix="/api/config", tags=["config"])
app.include_router(social.router, prefix="/api/planning", tags=["social"])
app.include_router(images.router, prefix="/api/images", tags=["images"])
app.include_router(rooms.router, prefix="/api/planning", tags=["rooms"])
app.include_router(party_plans.router, prefix="/api/party-plans", tags=["party-plans"])
app.include_router(explore.router, prefix="/api/explore", tags=["explore"])
app.include_router(agents.router, prefix="/api/agents", tags=["agents"])
app.include_router(settings.router, prefix="/api/settings", tags=["settings"])

@app.get("/")
def read_root():
    return {"message": "Welcome to Party Planner API"}
