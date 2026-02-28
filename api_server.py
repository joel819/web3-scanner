from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import json
import os

app = FastAPI()

# Enable CORS for local development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

PROJECTS_FILE = os.path.join(os.path.dirname(__file__), "data", "projects.json")

@app.get("/api/projects")
async def get_projects():
    if not os.path.exists(PROJECTS_FILE):
        return []
    with open(PROJECTS_FILE, "r") as f:
        return json.load(f)

@app.get("/api/stats")
async def get_stats():
    if not os.path.exists(PROJECTS_FILE):
        return {"total": 0, "promising": 0, "github": 0, "funding": 0, "hackathons": 0, "social_signals": 0}
    with open(PROJECTS_FILE, "r") as f:
        projects = json.load(f)

        # "Early Adopters" = projects showing strong traction signals:
        # - High overall score (top tier of our scoring range)
        # - OR high GitHub stars/forks (community traction)
        # - OR mentioned across multiple sources (buzz)
        def is_early_adopter(p):
            score = p.get("score", 0)
            extra = p.get("extra", {})
            stars = extra.get("stars", 0) or 0
            forks = extra.get("forks", 0) or 0
            buzz = p.get("score_breakdown", {}).get("buzz", 0)

            # Strong score (top quartile of our 0-100 scale)
            if score >= 55:
                return True
            # GitHub traction: real community adoption
            if stars >= 10 or forks >= 5:
                return True
            # Cross-source buzz: mentioned in multiple places
            if buzz >= 60:
                return True
            return False

        return {
            "total": len(projects),
            "promising": len([p for p in projects if is_early_adopter(p)]),
            "github": len([p for p in projects if p.get("category") == "github"]),
            "funding": len([p for p in projects if p.get("category") == "funding"]),
            "hackathons": len([p for p in projects if p.get("category") == "hackathon"]),
            "social_signals": len([p for p in projects if p.get("category") == "social_signal"]),
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
