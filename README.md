 AIShield 360

 Secure Generative AI Workspace for Businesses

AIShield 360 is an AI-powered cybersecurity platform designed to help businesses use generative AI while reducing confidential data exposure and enforcing security policies.

 Problem Statement

Employees may accidentally share API keys, passwords, customer information, and confidential company documents with external AI platforms. AI applications may also face malicious instructions and unauthorized data requests.

 Proposed Solution

AIShield 360 provides a centralized secure AI workspace with sensitive data detection, automatic redaction, prompt security, and administrative monitoring.

 Core Features

- Secure user registration and login
- LeakShield: Sensitive data detection and redaction
- PromptGuard: Suspicious prompt and policy violation detection
- Gemini-powered secure AI chatbot
- Confidential document scanning
- Security incident monitoring
- Admin analytics dashboard
- Subscription plans and Razorpay payment integration

 Technology Stack

- Frontend: HTML, CSS, JavaScript
- Backend: Python, FastAPI
- Database: SQLite, SQLAlchemy
- Generative AI: Google Gemini
- Security: Regex, Bcrypt, session authentication
- Payment Gateway: Razorpay

 Revenue Model

| Plan | Price |
|---|---|
| Free | INR 0 |
| Pro | INR 199/month |
| Business | INR 399/employee/month |
| Enterprise | Custom pricing |

Proposed pricing is illustrative.

 Installation

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies using pip install -r requirements.txt.
4. Run python -m uvicorn main:app --reload --port 8001.
5. Open http://127.0.0.1:8001/docs.

 Development Status

- [x] Project setup
- [x] Database integration
- [x] Authentication endpoints implemented
- [ ] Authentication testing
- [ ] Frontend development
- [ ] LeakShield engine
- [ ] PromptGuard engine
- [ ] Gemini integration
- [ ] Document scanner
- [ ] Admin dashboard
- [ ] Razorpay integration

 Team SPIRIT

- Sunil Kumar Kommiri
- Kanampalli Girish Kumar

Institution: Kalasalingam University

Event: NEXITH '26 Hackathon, Kuppam Engineering College

 Project Scope

This is a hackathon MVP under active development. Protection is limited to supported interactions within the AIShield workspace and does not guarantee complete prevention of data leakage or prompt injection.