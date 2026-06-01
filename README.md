# Renfly Backend

FastAPI backend for mobile number registration and OTP login.

## Folder Structure

```text
app/
  core/              # App settings such as DATABASE_URL.
  routers/           # API endpoints grouped by feature.
  schemas/           # Pydantic request and response validation models.
  services/          # Business logic that should not live inside routes.
  database.py        # SQLAlchemy engine, session, and request dependency.
  main.py            # FastAPI app startup and router registration.
  models.py          # SQLAlchemy database tables.
```

## Auth APIs

Start the server:

```bash
venv/bin/uvicorn app.main:app --reload
```

Register a user:

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"mobile_number":"9876543210"}'
```

Register a user with email:

```bash
curl -X POST http://127.0.0.1:8000/auth/register-email \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com"}'
```

Login an existing user:

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"mobile_number":"9876543210"}'
```

Login an existing user with email:

```bash
curl -X POST http://127.0.0.1:8000/auth/login-email \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com"}'
```

Verify OTP:

```bash
curl -X POST http://127.0.0.1:8000/auth/verify-otp \
  -H "Content-Type: application/json" \
  -d '{"mobile_number":"9876543210","otp_code":"123456"}'
```

Verify email OTP:

```bash
curl -X POST http://127.0.0.1:8000/auth/verify-email-otp \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","otp_code":"123456"}'
```

The API currently returns the OTP in the response because no SMS provider is
connected. In production, send the OTP by SMS and store a hashed OTP instead of
plain text.
