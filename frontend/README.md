# RecallQ — AI Customer Support That Remembers

**Never start from zero.**

RecallQ is a memory-powered AI customer support platform that remembers customer experiences, previous troubleshooting attempts, technical environments, support tickets, and human-agent resolutions.

Powered by Hindsight and Groq, RecallQ delivers personalized customer support through persistent memory and feedback-driven learning.

## Problem Statement

Traditional customer support systems frequently require customers to repeat their problems, device details, and previous troubleshooting attempts.

This leads to:

- Repeated unsuccessful troubleshooting
- Increased customer frustration
- Longer support interactions
- Loss of valuable customer history
- Inefficient ticket management

## Our Solution

RecallQ combines AI-powered assistance with persistent customer-specific memory to provide contextual and personalized technical support.

The system learns from customer-reported outcomes and human-agent resolutions, allowing future conversations to benefit from previous experiences.

## Key Features

- AI-powered customer support chatbot
- Persistent memory using Hindsight
- Customer-specific memory isolation
- Memory ON/OFF comparison
- Feedback-driven learning
- Customer sentiment and frustration estimation
- Automatic support ticket escalation
- Intelligent ticket priority recommendations
- Customer environment recognition
- Conversation and ticket history retrieval
- Human-agent resolution learning
- Memory timeline
- Role-based customer and admin dashboards
- JWT authentication and password hashing
- Cinematic 3D landing page

## Core Innovations

### 1. Explainable Memory Intelligence

RecallQ displays AI-selected supporting evidence from:

- Hindsight memories
- Previous conversations
- Customer environment records
- Support ticket history

These references help customers understand the historical information supporting an answer. They are not independently verified explanations of model reasoning.

### 2. Learning Evolution Dashboard

The dashboard visualizes:

- Successful solutions
- Unsuccessful troubleshooting experiences
- Learned environment details
- Human-agent resolutions
- Memory synchronization status
- Cumulative learning records
- Memory retrieval rates

These metrics represent stored learning records rather than model retraining or measured improvements in model accuracy.

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| Database | SQLite |
| Persistent Memory | Hindsight |
| AI Inference | Groq |
| Authentication | JWT, Argon2 |
| 3D Visualization | Three.js, React Three Fiber |
| Animation | Framer Motion |
| Analytics | Recharts |
| Development Assistance | Band AI Desktop |
| Version Control | Git and GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Customer] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[Authentication]
    C --> E[SQLite Database]
    C --> F[Hindsight Memory]
    C --> G[Groq AI]
    G --> C
    F --> C
    C --> B
    B --> H[AI Response and Evidence]
    H --> I[Customer Feedback]
    I --> C
    C --> J[Automatic Ticket Escalation]
    J --> K[Admin Dashboard]
    K --> L[Human-Agent Resolution]
    L --> C
```

## How RecallQ Learns

1. The customer reports a technical issue.
2. RecallQ retrieves relevant customer-specific memories.
3. Groq generates a contextual support response.
4. The customer reports whether the solution worked.
5. Hindsight retains the reported outcome.
6. Unresolved issues can automatically generate support tickets.
7. Human-agent resolutions are retained for future retrieval.
8. Future interactions use relevant historical experiences.

## Memory ON vs Memory OFF

| Memory ON | Memory OFF |
|---|---|
| Retrieves previous experiences | Uses the current message only |
| Remembers successful solutions | Provides general troubleshooting |
| Can identify existing tickets | Does not retrieve ticket history |
| Displays supporting evidence | No historical evidence retrieval |
| Uses relevant customer context | No saved environment retrieval |

Memory OFF disables historical context retrieval for the response. It is not a global data retention opt-out.

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Git
- Groq API key
- Hindsight API key

### Clone the Repository

```bash
git clone https://github.com/lasyareddipatlolla71415-wq/RecallQ.git
cd RecallQ
```

### Backend Setup

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file using `.env.example` as a reference.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_API_URL=https://api.hindsight.ai
HINDSIGHT_BANK_ID=RecallQ
JWT_SECRET_KEY=your_generated_secret
```

Generate a secure JWT secret:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

### Initialize the Database

```powershell
python database.py
python memory_setup.py
python escalation_setup.py
python sentiment_setup.py
python environment_setup.py
python resolution_setup.py
python escalation_memory_setup.py
```

### Create an Admin Account

```powershell
python create_admin.py
```

### Start the Backend

```powershell
python -m uvicorn main:app --reload
```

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

## Demo Scenario

A customer previously experienced frequent Wi-Fi disconnections.

Restarting the router did not resolve the issue, but updating its firmware initially worked.

During a future conversation, RecallQ retrieves the previous experience and relevant support ticket information.

If the problem remains unresolved, RecallQ can escalate the issue to human support and retain the eventual resolution.

## Use of Hindsight

Hindsight provides the persistent memory layer for RecallQ.

It retains and retrieves customer-specific information, including:

- Successful troubleshooting outcomes
- Unsuccessful troubleshooting experiences
- Technical environment details
- Support ticket information
- Human-agent resolutions

Customer memory banks are assigned through the backend to support isolation between customers.

## Use of Band AI Desktop

Band AI Desktop was used during development for AI-assisted code review and architectural improvement.

The review helped identify improvements related to:

- Customer memory isolation
- Authentication
- Secure configuration
- Structured feedback
- Memory reliability
- Backend architecture

## Security and Privacy

- Password hashing using Argon2
- JWT-based authentication
- Role-based access control
- Customer-specific memory banks
- Server-side API credentials
- Environment variable configuration
- Sensitive local files excluded from Git

## Current Limitations

- AI-generated recommendations and sentiment estimates may be inaccurate.
- Memory retrieval depends on relevance and external API availability.
- Memory synchronization can fail and may require retrying.
- SQLite is intended for the current prototype.
- Production deployment requires additional security, privacy, scalability, and reliability testing.

## Future Enhancements

- Multilingual customer support
- Voice-enabled assistance
- Enterprise helpdesk integrations
- Automated memory synchronization retries
- Advanced support analytics
- Customer-controlled memory management
- Production-scale database infrastructure

## Project Vision

RecallQ aims to transform customer support from isolated conversations into a continuous, memory-powered support experience.

**RecallQ — Support that remembers.**