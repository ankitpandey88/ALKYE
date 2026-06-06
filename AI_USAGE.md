# AI Usage & Implementation Approach

## AI Usage

This project was built from the ground up using **Google Deepmind's Antigravity (Gemini 3.1 Pro)** acting as an autonomous AI coding assistant. 

### How AI was Utilized:
- **Planning & Scaffolding**: The AI read the raw assignment instructions, broke them down into a step-by-step implementation plan, and proposed the directory structure (e.g., separating `models/`, `api/routes/`, and `services/`).
- **Code Generation**: All standard boilerplate code—including FastAPI routers, SQLAlchemy models, Pydantic schemas, and JWT/Bcrypt authentication logic—was generated directly by the AI.
- **Debugging & Resolution**: When an unexpected `passlib/bcrypt` version incompatibility occurred (the 72-byte string bug), the AI autonomously identified the stack trace, pinned `bcrypt==3.2.0`, and applied the fix to `requirements.txt`.
- **Formatting**: The AI utilized tools to run `black` and `ruff` automatically to ensure the code met PEP-8 production standards.

### What was Manually Handled:
- **Environment Configuration**: The human developer securely configured the AWS RDS MySQL connection strings in the `.env` file to prevent exposing credentials.
- **GitHub Auth Scopes**: The human developer created and managed the Fine-Grained Personal Access Tokens required to push the code to the repository.

---

## Technical Approach & Architecture

### 1. Framework & Routing
- **FastAPI**: Chosen for its built-in async support, automatic OpenAPI (Swagger) documentation, and native integration with Pydantic for robust request validation.
- **Router Segregation**: Endpoints are split into logical domains (`auth.py`, `tasks.py`, `dev.py`) rather than keeping everything in `main.py`, making the codebase scalable and maintainable.

### 2. Database & ORM
- **MySQL via SQLAlchemy**: Replaced the default SQLite suggestion with a robust AWS RDS MySQL instance. SQLAlchemy was configured with `create_all()` on application startup to ensure schema alignment without requiring manual migration scripts for this specific assignment.
- **Pydantic Settings**: Centralized configuration management in `config.py` using `pydantic-settings` to safely load environment variables.

### 3. Authentication & 2FA Flow
- **Bcrypt & JWT**: Passwords and 2FA codes are hashed using `passlib` and `bcrypt`. Verification yields a stateless JWT token.
- **Simulated 2FA**: Instead of configuring a real SMTP server, the system writes the "email payload" directly to an `email_logs` table. This allows the `/dev/email-logs/latest` endpoint to perfectly simulate an email inbox for testing purposes while keeping the codebase portable.
- **Challenge Expiry**: The 2FA `LoginChallenge` logic enforces a strict 5-minute expiry window, verifying timestamps at the Python execution level to prevent database timezone mismatch bugs.

### 4. Caching Mechanism
- **In-Memory Cache**: Given the assignment parameters, a lightweight dictionary-based in-memory cache was implemented in `app/services/cache.py`. 
- **Invalidation Strategy**: The `GET /tasks/view-my-tasks` endpoint populates the cache (`hit=false`). Any `POST /tasks/assign` action aggressively invalidates the assigned user's cache, guaranteeing that the next fetch hits the database and maintains data integrity.
