# Party Planner AI - Comprehensive Project Documentation

## 1. Project Vision & Goals
**Party Planner AI** is an intelligent platform designed to automate the party planning process using a sophisticated multi-agent AI system. 

### Core Objectives
- **End-to-End Planning**: From a simple text prompt (e.g., "Superhero party for 10 year old"), generate a complete event plan including themes, decor, food, and venues.
- **AI-Driven Creativity**: Leverage Large Language Models (LLMs) to generate unique themes and Image Generation models to visualize the setup.
- **Platform Agnostic Design**: Built with an API-first approach to support future Web and Mobile (iOS/Android) interfaces.
- **Social Features**: Enable users to save, share, rate, and like party plans (Community-driven connection).

---

## 2. Technical Architecture

### Tech Stack
- **Backend**: FastAPI (Python) - High-performance async API.
- **Database**: PostgreSQL (via SQLAlchemy) - Robust relational data storage.
- **Frontend**: React + Vite (TypeScript) - Modern, responsive web interface.
- **Agent Dashboard**: Independent React app for real-time pipeline monitoring.
- **AI Integration**: Modular interface for LLM providers (e.g., Gemini, OpenAI).

### Data Models
- **Users**: Authentication and profile management.
- **PartyPlans**: Central entity linking themes, budgets, and generated content.
- **AgentExecutions**: Tracks the state and progress of the AI pipeline.
- **Resources**: Dedicated tables for Venues, Entertainment, Food, and Products.

---

## 3. The Multi-Agent Pipeline
The core logic resides in a **Sequential Multi-Agent System** managed by an `AgentOrchestrator`. Each agent specializes in a specific domain.

### Agent 1: Chat & Planning (`ChatPlanningAgent`)
- **Role**: The Strategist.
- **Input**: Raw user text (e.g., "I want a dinosaur party").
- **Output**: Structured Context (Theme: "Jurassic Park", Budget: $500, Guests: 20).
- **Goal**: Understands intent and "anchors" the plan.

### Agent 2: Product Search (`ProductSearchAgent`)
- **Role**: The Personal Shopper.
- **Input**: Theme & Budget.
- **Output**: List of specific products (Decorations, Tableware, Favors) with prices and retailer links.
- **Goal**: Finds actionable items to buy from major retailers (Amazon, Party City, etc.).

### Agent 3: Venue & Logistics (`VenueFoodAgent`)
- **Role**: The Event Coordinator.
- **Input**: Location, Guest Count, Budget.
- **Output**: curated list of Venues, Catering options, and Entertainment (DJs, Magicians).
- **Goal**: Solves the "where" and "what to eat" problems.

### Agent 4: Visual Generation (`VisualGenerationAgent`)
- **Role**: The Designer.
- **Input**: Selected Theme + Products list.
- **Output**: AI-generated preview images of the party setup.
- **Goal**: visualizes the final look before purchasing.

### Agent 5: Final Planning (`FinalPlanningAgent`)
- **Role**: The Project Manager.
- **Input**: Data from all previous agents.
- **Output**: A cohesive `FinalPlan` object with:
  - Budget Breakdown (Allocated vs Actual).
  - Timeline (To-do list leading up to event).
  - Executive Summary.
- **Goal**: Delivers the final deliverable to the user.

---

## 4. Development Sprints & Progress

### Sprint 1: Foundation (Completed)
- **Focus**: Core Agent Framework.
- **Delivered**: `BaseAgent` class, `AgentOrchestrator`, and simple "Happy Path" execution.

### Sprint 2: Database & Persistence (Completed)
- **Focus**: Data Integrity.
- **Delivered**: SQL Schema for all resources. Agents now save structured data (Venue options, Product lists) directly to the DB, enabling the "Explore" feature.

### Sprint 3: Reliability & Monitoring (Current)
- **Focus**: Visibility.
- **Delivered**: 
  - **Agent Dashboard**: A real-time monitor running on port 5173+.
  - **Verification Script**: `verify_agents.py` for headless testing.
  - **Bug Fixes**: Resolved race conditions in status tracking.

### Future Sprints (Planned)
- **User Accounts**: Login/Registration via social providers.
- **Mobile App**: Native iOS/Android versions using the same API.
- **Promotions**: Integration with vendor coupons and deals.

---

## 5. How to Run & Verify

### 1. Start Support Services
Ensure PostgreSQL is running and environment variables are set.

### 2. Run Backend
```bash
cd backend
source venv/bin/activate
uvicorn backend.main:app --reload
# API available at http://localhost:8000
```

### 3. Run Frontend (Main App)
```bash
cd frontend
npm run dev
# Web App available at http://localhost:5173
```

### 4. Run Agent Dashboard (Monitoring)
```bash
cd agent-dashboard
npm run dev
# Dashboard available at http://localhost:5174 (or next available port)
```

---

## 6. Project Structure
```
Party-planner/
├── backend/
│   ├── agents/         # AI Agent logic (Chat, Product, Visual, etc.)
│   ├── api/            # FastAPI routers
│   ├── db_models.py    # SQLAlchemy definitions
│   └── main.py         # App entry point
├── frontend/           # Main User Interface (Next.js/React)
├── agent-dashboard/    # Standalone Monitoring Tool (Vite/React)
├── agent-goals.txt     # detailed Agent specs
└── README.md           # Quick start guide
```
