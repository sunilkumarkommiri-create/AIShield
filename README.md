 AIShield

Secure Generative AI Workspace for Businesses

AIShield is a cybersecurity platform designed to help businesses
reduce sensitive data exposure and detect suspicious instructions
when using generative AI.

 Key Features

- User registration and authentication
- Role-based access control
- Sensitive data detection using regular expressions
- Automatic sensitive data redaction
- Rule-based prompt injection detection
- Secure Gemini AI integration
- PDF document security scanning
- Administrator security analytics dashboard
- Database-driven security event history
- Razorpay test payment integration
- Free and Premium subscription plans
- Daily usage limits
- Subscription expiry enforcement

 Architecture

Employee Prompt
    -> LeakShield
    -> PromptGuard
    -> Security Gateway
    -> Gemini AI
    -> Response Security Scan
    -> User

 Technology Stack

Frontend: HTML, CSS, JavaScript

Backend: Python, FastAPI

Database: SQLite, SQLAlchemy

AI Model: Gemini 3.5 Flash-Lite

Document Processing: PyPDF

Authentication: bcrypt and session-based authentication

Authorization: Role-Based Access Control

Payment Gateway: Razorpay

Payment Verification: HMAC-SHA256

 Revenue Model

Free Plan:
- 5 AI requests per day
- 3 PDF scans per day

Premium Plan: INR 499 for 30 days
- 100 AI requests per day
- 30 PDF scans per day

 Installation

1. Clone the repository.

2. Create a Python virtual environment.

```bash
python -m venv .venv
```

3. Activate the environment on Windows.

```powershell
.venv\Scripts\Activate.ps1
```

4. Install dependencies.

```bash
pip install -r requirements.txt
```

5. Create a .env file containing:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
RAZORPAY_KEY_ID=your_test_key_id
RAZORPAY_KEY_SECRET=your_test_key_secret
```

6. Run the application.

```bash
python -m uvicorn main:app --port 8001
```

 Application Pages

- Login: http://127.0.0.1:8001/
- Unified Dashboard: http://127.0.0.1:8001/portal
- Secure Workspace: http://127.0.0.1:8001/workspace
- Admin Dashboard: http://127.0.0.1:8001/admin/dashboard
- Pricing: http://127.0.0.1:8001/pricing
- API Documentation: http://127.0.0.1:8001/docs

 Project Limitations

AIShield is a hackathon MVP.

Security detection is based on supported rules and patterns
and does not guarantee complete prevention of data leakage
or prompt injection.

PDF scanning supports text-based documents and produces
a sanitized text preview.

Razorpay payments operate in Test Mode.

The current prototype is designed for a single-business
environment.

 Team SPIRIT

- Sunil Kumar Kommiri
- Kanampalli Girish Kumar

Institution: Kalasalingam University

Event: NEXITH '26 Hackathon

Venue: Kuppam Engineering College