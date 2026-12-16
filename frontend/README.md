# RecallIQ — AI Customer Support That Remembers

**Never start from zero.**

RecallIQ is a memory-powered AI customer support platform that learns from previous customer interactions, successful solutions, failed troubleshooting attempts, technical environments, support tickets, and human-agent resolutions.

Built using Hindsight and Groq, RecallIQ transforms isolated support conversations into a continuous, personalized customer support experience.

## Live Project

| Resource | Link |
|---|---|
| Live Website | [Launch RecallIQ](https://recall-q-eta.vercel.app/) |
| Backend API | [RecallIQ API](https://RecallIQ-backend.onrender.com/) |
| API Documentation | [Swagger Documentation](https://RecallIQ-backend.onrender.com/docs) |
| GitHub Repository | [Source Code](https://github.com/lasyareddipatlolla71415-wq/RecallIQ) |

## Hackathon Theme

**AI Agents That Learn Using Hindsight**

- Domain: Operations and Customer Support
- Problem Statement: Customer Support Agent
- Mandatory Technologies: Hindsight and Band AI Desktop
- Project Type: Full-stack, memory-powered AI application

## Problem Statement

Traditional customer support systems frequently require customers to repeat their problems, device details, and previous troubleshooting attempts.

This results in:

- Repeated unsuccessful troubleshooting
- Increased customer frustration
- Longer support interactions
- Loss of valuable customer history
- Inefficient ticket management
- Limited continuity between AI and human support agents

## Our Solution

RecallIQ combines AI-powered assistance with persistent customer-specific memory to provide contextual and personalized technical support.

Instead of treating every conversation as a new interaction, RecallIQ retrieves relevant historical experiences and uses them to inform its recommendations.

The system learns from customer-reported outcomes and human-agent resolutions without requiring model retraining.

## Key Features

### Customer Workspace

- AI-powered customer support chatbot
- Persistent customer-specific memory
- Memory ON/OFF comparison
- Feedback-driven learning
- Successful and unsuccessful solution recall
- Customer environment recognition
- Conversation history
- Support ticket management
- Customer memory timeline
- Supporting memory evidence

### Intelligent Support

- AI-based sentiment estimation
- Customer frustration estimation
- Ticket priority recommendations
- Automatic escalation of unresolved issues
- Context-aware troubleshooting
- Human-agent resolution learning

### Admin Workspace

- Customer and conversation statistics
- Support ticket management
- Ticket status and priority updates
- Human-agent resolution recording
- Sentiment and frustration analytics
- Memory usage statistics
- Learning Evolution Dashboard

### Security and User Experience

- JWT-based authentication
- Argon2 password hashing
- Role-based access control
- Customer-specific memory banks
- Responsive user interface
- Cinematic 3D landing page

## Core Innovations

### 1. Explainable Memory Intelligence

RecallIQ makes retrieved historical context visible by displaying AI-selected supporting evidence from:

- Hindsight memories
- Previous customer conversations
- Customer environment records
- Support ticket history

This allows customers and support agents to inspect the historical information associated with an AI-generated recommendation.

Unlike conventional chatbots that only display an answer, RecallIQ exposes relevant supporting records.

These references are AI-selected evidence, not independently verified explanations of internal model reasoning.

### 2. Learning Evolution Dashboard

RecallIQ visualizes how customer support knowledge accumulates over time.

The dashboard includes:

- Successful troubleshooting outcomes
- Unsuccessful troubleshooting experiences
- Learned customer environment details
- Human-agent resolutions
- Memory synchronization status
- Cumulative learning records
- Memory retrieval rates

These metrics represent stored learning records rather than model retraining or independently measured improvements in model accuracy.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| Database | SQLite |
| Persistent Memory | Hindsight Cloud |
| AI Inference | Groq |
| LLM | openai/gpt-oss-120b |
| Authentication | JWT, Argon2 |
| 3D Visualization | Three.js, React Three Fiber |
| Animation | Framer Motion |
| Analytics | Recharts |
| Frontend Hosting | Vercel |
| Backend Hosting | Render |
| Development Assistance | Band AI Desktop |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Customer] --> B[React Frontend]
    K[Human Support Agent] --> B
    B --> C[FastAPI Backend]
    C --> D[JWT Authentication]
    C <--> E[SQLite Database]
    C <--> F[Hindsight Memory]
    C <--> G[Groq LLM]
    C --> H[Contextual AI Response]
    H --> I[Supporting Memory Evidence]
    I --> B
    B --> J[Customer Feedback]
    J --> C
    C --> L[Automatic Ticket Escalation]
    L --> M[Admin Dashboard]
    M --> N[Human-Agent Resolution]
    N --> C
    E --> O[Learning Analytics]
    O --> M
```

## How RecallIQ Learns

1. A customer reports a technical issue.
2. RecallIQ identifies the authenticated customer.
3. Relevant customer-specific memories are retrieved from Hindsight.
4. Available conversation, environment, and ticket context is collected.
5. Groq generates a contextual support response.
6. The customer reports whether the suggested solution worked.
7. Hindsight retains the reported outcome.
8. Unresolved issues can automatically generate support tickets.
9. Human agents can record resolutions.
10. Future interactions retrieve relevant historical experiences.

This creates a continuous feedback-driven memory loop.

## Hindsight Integration

Hindsight is the central persistent memory layer of RecallIQ.

### Retain

RecallIQ stores customer-specific experiences, including:

- Successful solutions
- Failed troubleshooting attempts
- Customer-reported outcomes
- Hardware and software environment details
- Support ticket information
- Human-agent resolutions

### Recall

During future interactions, RecallIQ retrieves relevant memories associated with the authenticated customer.

Retrieved information is provided as historical context to the language model.

### Customer Memory Isolation

Each customer is assigned a unique memory bank identifier through the backend.

Memory retrieval and retention are associated with the authenticated customer's account rather than a customer identifier supplied directly through the chat interface.

### Feedback-Driven Improvement

RecallIQ uses reported outcomes to inform future recommendations.

A previously successful solution can be prioritized, while previously unsuccessful troubleshooting can be avoided when relevant.

## Memory ON vs Memory OFF

| Memory ON | Memory OFF |
|---|---|
| Retrieves historical experiences | Uses the current message only |
| Can recall successful solutions | Provides general troubleshooting |
| Can recognize previous failed attempts | May repeat previous troubleshooting |
| Retrieves relevant support tickets | No historical ticket retrieval |
| Uses saved environment information | No saved environment retrieval |
| Displays supporting evidence | Historical evidence retrieval disabled |

Memory OFF disables historical context retrieval for that response. It is not a global data retention opt-out.

## Example Demonstration

### Interaction 1 — Initial Customer Issue

A customer reports:

> I am using a Dell Inspiron laptop with Windows 11. My Wi-Fi keeps disconnecting. Restarting the router did not help.

RecallIQ provides troubleshooting recommendations.

### Interaction 2 — Customer Feedback

The customer reports the following simulated outcome:

> Updating the wireless adapter driver resolved my Wi-Fi issue. Restarting the router did not help.

RecallIQ retains this experience using Hindsight.

### Interaction 3 — Returning Customer

The customer asks:

> My Wi-Fi keeps disconnecting again. What solution worked for me last time?

With memory enabled, RecallIQ can retrieve the previous successful driver update and the unsuccessful router restart.

With memory disabled, RecallIQ cannot retrieve the previous solution and provides general troubleshooting recommendations.

### Interaction 4 — Human Support

If the issue remains unresolved, RecallIQ can create a support ticket.

An administrator can update the ticket, record a resolution, and synchronize the resolution with Hindsight for future retrieval.

All demonstration outcomes use fictional or simulated customer data.

## Business Impact

RecallIQ is designed to address repetitive support workflows in:

- IT helpdesks
- SaaS customer support
- Telecommunications support
- Enterprise technical support
- Electronics and device support

Potential benefits include:

- Reduced repetitive troubleshooting
- Improved customer support continuity
- Faster access to previous resolutions
- Better handoffs between AI and human agents
- Reduced customer effort
- Improved visibility into support knowledge

These are intended business benefits, not measured production outcomes.

## Installation and Setup

### Prerequisites

- Python 3.14
- Node.js 22 and npm
- Git
- Groq API key
- Hindsight API key

### Clone the Repository

```bash
git clone https://github.com/lasyareddipatlolla71415-wq/RecallIQ.git
cd RecallIQ
```

### Backend Setup — Windows PowerShell

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Environment Configuration

Create a `.env` file inside the backend directory using `.env.example` as a reference.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_API_URL=https://api.hindsight.ai
HINDSIGHT_BANK_ID=RecallIQ
JWT_SECRET_KEY=your_generated_secret
```

Generate a secure JWT secret:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Never commit actual API keys, passwords, password hashes, or JWT secrets.

### Initialize the Database

```powershell
python init_db.py
```

The consolidated initialization script prepares the required database tables, customer memory identifiers, escalation fields, sentiment fields, environment records, and human-agent resolution fields.

Database initialization also runs during backend startup.

### Create a Local Admin Account

```powershell
python create_admin.py
```

Enter and confirm a strong password containing at least 12 characters.

### Start the Backend

```powershell
python -m uvicorn main:app --reload
```

Backend URL:

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

### Frontend Setup

Open another terminal from the project root.

```powershell
cd frontend
npm install
npm run dev -- --port 5173 --strictPort
```

Open:

http://localhost:5173

### Production Frontend Build

```powershell
npm run build
```

## Cloud Deployment

RecallIQ uses a split frontend and backend deployment architecture.

### Backend — Render

- Root directory: `backend`
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

Configure the required backend environment variables securely through Render.

Additional deployment configuration:

```env
FRONTEND_URL=https://recall-q-eta.vercel.app
DATABASE_PATH=/tmp/RecallIQ.db
PYTHON_VERSION=3.14.0
```

### Frontend — Vercel

- Framework: Vite
- Root directory: `frontend`
- Build command: `npm run build`
- Output directory: `dist`

Frontend environment variable:

```env
VITE_API_URL=https://RecallIQ-backend.onrender.com
```

Backend API credentials must never be included in frontend environment variables.

### Cloud Admin Bootstrap

The backend supports optional administrator creation during startup using server-side environment variables:

```env
ADMIN_EMAIL=your_admin_email
ADMIN_PASSWORD_HASH=your_argon2id_password_hash
```

The bootstrap mechanism creates an administrator if configured and absent. It does not automatically promote existing customer accounts.

Administrator credentials and password hashes must remain private.

## API Modules

| Module | Purpose |
|---|---|
| Authentication | Registration, login, user identity |
| Chat | AI responses and conversation history |
| Feedback | Customer outcomes and memory learning |
| Tickets | Support ticket creation and retrieval |
| Admin | Administration and ticket resolution |
| Memory | Memory timeline and learning statistics |
| Analytics | Sentiment and learning visualization |

Interactive API documentation is available through FastAPI Swagger UI.

## Use of Band AI Desktop

Band AI Desktop was used during development for AI-assisted code review and architectural improvement.

The review identified improvement opportunities related to:

- Customer memory isolation
- Authentication and authorization
- Secure configuration management
- Structured customer feedback
- Memory reliability
- Backend architecture

These findings informed subsequent improvements to the RecallIQ implementation.

## Security and Privacy

RecallIQ incorporates:

- Argon2 password hashing
- JWT-based authentication
- Role-based access control
- Customer-specific memory banks
- Server-side API credentials
- Environment variable configuration
- Restricted frontend origins through CORS
- Sensitive local files excluded from Git
- Optional server-side administrator bootstrap

The current implementation is a hackathon prototype and requires additional security validation before production use.

## Testing and Validation

Development and demonstration testing covered:

- Customer registration and authentication
- Groq-powered AI responses
- Hindsight memory retention
- Historical memory recall
- Sample customer memory isolation
- Memory ON/OFF comparison
- Customer feedback learning
- Automatic support ticket escalation
- Supporting memory evidence
- Customer and admin dashboard access
- Frontend and backend cloud deployment

Testing includes local development checks and live demonstration checks. It does not constitute a comprehensive production security or performance audit.

## Current Limitations

- AI-generated recommendations and sentiment estimates may be inaccurate.
- Memory retrieval depends on relevance and external API availability.
- Memory synchronization can fail and may require retrying.
- The free Render deployment uses temporary SQLite storage.
- Customer accounts, tickets, and local memory-bank mappings may be lost after instance replacement or redeployment.
- Hindsight Cloud memories may remain even when local database mappings are lost.
- Future database resets require improved session invalidation and identity binding.
- The free backend may experience cold-start delays.
- Production deployment requires additional privacy, security, scalability, and reliability testing.

Use fictional demonstration data rather than sensitive customer information.

## Future Enhancements

- Persistent PostgreSQL database
- Improved session and identity management
- Multilingual customer support
- Voice-enabled assistance
- Enterprise helpdesk integrations
- Automated memory synchronization retries
- Advanced support analytics
- Customer-controlled memory management
- Production monitoring and rate limiting
- Enterprise-scale deployment

## Project Vision

RecallIQ aims to transform customer support from isolated conversations into a continuous, intelligent, memory-powered support experience.

By remembering what worked, recognizing what failed, and preserving relevant customer context, RecallIQ demonstrates how persistent memory can make AI-powered support more useful over time.

## Acknowledgements

- Hindsight by Vectorize — Persistent AI memory
- Groq — AI inference
- Band AI Desktop — AI-assisted development and code review
- Vercel — Frontend hosting
- Render — Backend hosting

## Project Tagline

**RecallIQ — AI Customer Support That Remembers.**

**Never start from zero.**