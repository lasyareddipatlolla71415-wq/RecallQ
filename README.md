
# RecallQ

### AI Customer Support That Remembers

Never start from zero.

RecallQ is an intelligent customer support platform that learns
from previous customer interactions using Hindsight persistent
memory and Groq-powered AI.

Unlike traditional chatbots, RecallQ remembers successful
solutions, learns from unsuccessful troubleshooting experiences,
and automatically escalates unresolved issues into support tickets.

## Problem Statement

Traditional customer support systems often require customers
to repeatedly explain their problems. Chatbots lack persistent
memory and frequently recommend solutions that have already failed.

RecallQ addresses this problem by combining personalized AI
support, persistent memory, feedback-based learning, and
automatic ticket escalation.

## Key Features

- AI-powered customer support assistant
- Hindsight persistent memory
- Individual customer memory banks
- Feedback-based learning
- Successful solution recall
- Learning from unsuccessful solutions
- Memory ON/OFF comparison
- Automatic ticket escalation
- Manual support ticket creation
- Customer conversation history
- Learning history
- Admin analytics dashboard
- Ticket status and priority management
- JWT-based authentication
- Argon2 password hashing
- Cinematic 3D user interface

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| 3D Visualization | Three.js, React Three Fiber |
| Animation | Framer Motion |
| Backend | Python, FastAPI |
| Database | SQLite |
| AI Model | Groq - GPT OSS 120B |
| Persistent Memory | Hindsight |
| Authentication | JWT, Argon2 |
| Development Assistant | Band AI Desktop |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    A[Customer] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[JWT Authentication]
    C --> E[SQLite Database]
    C --> F[Hindsight Memory]
    F --> G[Groq AI]
    C --> G
    G --> H[Personalized Response]
    H --> I[Customer Feedback]
    I --> J{Issue Resolved?}
    J -->|Yes| K[Retain Successful Experience]
    J -->|No| L[Retain Failed Experience]
    K --> F
    L --> F
    J -->|No| M[Automatic Support Ticket]
    M --> E
    E --> N[Admin Dashboard]
    N --> O[Update Ticket Status]
    O --> B
```

## How Hindsight Is Used

Hindsight is the core memory layer of RecallQ.

### Retain

Customer feedback and actual troubleshooting outcomes
are stored as persistent experiences.

### Recall

When a customer reports an issue, relevant experiences
are retrieved from their individual memory bank.

### Learn

The AI uses previously successful solutions and avoids
unnecessarily repeating unsuccessful troubleshooting steps.

This enables experience-based improvement without
retraining the underlying language model.

## Memory ON vs OFF

| Without Memory | With Hindsight Memory |
|---|---|
| Generic responses | Personalized responses |
| No previous experience | Recalls customer history |
| May repeat failed solutions | Considers previous failures |
| Starts from scratch | Builds on previous interactions |

## Automatic Ticket Escalation

When a customer submits Not resolved feedback, RecallQ:

1. Records the unsuccessful experience.
2. Attempts to retain the experience in Hindsight.
3. Automatically creates a support ticket.
4. Includes the original issue, AI response and customer feedback.
5. Makes the ticket available in the admin dashboard.

A database uniqueness constraint prevents duplicate
automatic tickets for the same chat.

## Project Structure

```text
RecallQ/
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── auth.py
│   ├── memory.py
│   ├── ai_service.py
│   ├── chat_routes.py
│   ├── feedback_routes.py
│   ├── ticket_routes.py
│   ├── admin_routes.py
│   ├── memory_setup.py
│   ├── escalation_setup.py
│   ├── create_admin.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   ├── package.json
│   └── index.html
├── .gitignore
└── README.md
```

## Installation and Setup

### Prerequisites

- Python
- Node.js and npm
- Git
- Groq API key
- Hindsight API key

### Backend Setup - Windows PowerShell

```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Update the .env file with your own API credentials.

Generate a JWT secret using:

```powershell
python -c "import secrets; print(secrets.token_hex(32))"
```

Set the generated value as JWT_SECRET_KEY in .env.

Initialize the database:

```powershell
python database.py
python memory_setup.py
python escalation_setup.py
python create_admin.py
```

Start the backend:

```powershell
python -m uvicorn main:app --reload
```

Backend: http://127.0.0.1:8000

API Documentation: http://127.0.0.1:8000/docs

### Frontend Setup

Open a separate terminal from the project root.

```powershell
cd frontend
npm install
npm run dev -- --port 5173 --strictPort
```

Frontend: http://localhost:5173

## Demonstration Scenario

1. Register a customer account.
2. Report a recurring Wi-Fi disconnection issue.
3. Submit feedback confirming that a firmware update worked.
4. Ask the same question again with memory enabled.
5. Observe the previously successful solution being recalled.
6. Disable memory and compare the response.
7. Report a new issue and submit Not resolved feedback.
8. Observe automatic support ticket creation.
9. Log in as an administrator.
10. Update the ticket status and priority.
11. Verify the updated status from the customer account.

The demonstration uses synthetic customer support experiences.

## Band AI Desktop Usage

Band AI Desktop was used during development to review
the initial learning chatbot implementation and identify
improvements in authentication, memory isolation,
security and backend architecture.

## Security

- Password hashing using Argon2
- JWT-based authentication
- Role-based admin authorization
- Individual customer memory banks
- Server-controlled memory bank identifiers
- Customer-specific chat and ticket access
- Environment-based API credential management
- Parameterized SQL queries

## Current Limitations

- SQLite is used for the prototype.
- AI-generated troubleshooting advice requires verification.
- Memory quality depends on accurate customer feedback.
- Automatic ticket priority defaults to Medium.
- Production security and scalability testing remain necessary.

## Future Enhancements

- AI-powered ticket priority classification
- Customer sentiment analysis
- Multilingual customer support
- Real-time notifications
- Human support agent communication
- Enterprise knowledge base integration
- Advanced customer support analytics

## Real-World Applications

- IT help desks
- E-commerce customer support
- SaaS support platforms
- Telecom customer service
- Enterprise technical support

## Acknowledgements

- Hindsight by Vectorize
- Groq
- Band AI Desktop
- Open-source developer community

## Vision

To transform customer support from repetitive conversations
into intelligent, personalized and continuously improving
customer experiences.

RecallQ - Built to Remember.
