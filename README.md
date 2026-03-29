# Sync

Sync analyzes your Google Maps history to understand your habits and recommends places in a new city that match your lifestyle. Things like cafes, restaurants, gyms, groceries, and more.

Built as a group project for CS 222 at UIUC.

## Features

- **Google OAuth sign-in** via Firebase Authentication
- **Takeout upload** — upload your Google Maps export (.zip) to build a preference profile
- **AI-powered recommendations** — Gemini analyzes your history and suggests places in any city
- **Save favorites** — heart places and view them later

## Tech Stack

| Layer | Tools |
|-------|-------|
| Frontend | React, TypeScript, React Router |
| Backend | Flask, Python |
| Auth & Database | Firebase Auth, Firestore |
| APIs | Google Maps (Places, Distance Matrix, Geocoding) |
| AI | Google Gemini (`google-generativeai`) |
| Caching | Flask-Caching + Redis |

## Getting Started

### Prerequisites

- Python 3.9+
- Node.js 18+
- A Firebase project with Auth and Firestore enabled
- API keys for Google Maps and Gemini


### 1. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # then fill in your API keys
```

You also need a `serviceAccountKey.json` from Firebase Console (Project Settings > Service Accounts > Generate New Private Key). Place it in `backend/`.

Start the server:

```bash
python -m backend.app
```

The API runs on `http://localhost:5000`.

### 2. Frontend

```bash
cd frontend/my-app
npm install
cp .env.example .env            # then fill in your Firebase config
npm start
```

The app runs on `http://localhost:3000`.

### 3. Usage

1. Sign up or log in with Google
2. Upload your Google Takeout `.zip` (download from [takeout.google.com](https://takeout.google.com) — select Maps data)
3. Enter a city name to get personalized recommendations
4. Save the places you like

## Team

- **Samy Bouzamondo** — Backend
- **Shria Halkoda** — Backend
- **Xinghan Chen** — Frontend
- **Nian Lyu** — Frontend
