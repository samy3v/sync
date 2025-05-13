# Sync

Sync revolutionizes the college moving experience by analyzing your Google Maps search history to understand your lifestyle preferences and provide tailored suggestions for ideal locations in your new hometown. Sync does the heavy lifting for you and eliminates the need for weeks of research, effortlessly matching you with perfect spots for groceries, workouts, cultural experiences, and coffee breaks that align with your established habits and interests!
## Summary

College life comes with enough challenges—finding your new favorite coffee shop shouldn’t be one of them. Sync taps into your past Google Maps searches to:

- Surface recommendations in your new city that match your habits  
- Save you hours (even days) of manual location hunting
- Record your favorite Cafe, Restaurants, and Groceries with one click
## Key Features
- **Google OAuth2 Sign‑In**  
- **AI‑Driven Preference Profiling** based on Maps history   
- **Location Recommendations** for groceries, gyms, cafés, and more  
- **Favorites** ♥ save favorite locations
  
## Technical Architecture
- **Frontend**: React, TypeScript, React Router  
- **Backend**: Flask, Python 
- **Auth/Data**: Firebase Auth & Firestore  
- **APIs**: Google Maps JavaScript, Places, Distance Matrix, Geocoding  
- **AI**: Google Gemini via `google-generativeai`
<p align="center">
  <img src="https://github.com/user-attachments/assets/91993950-31f9-455e-ae0e-8277aa29c7de" alt="System Architecture Diagram" width="600"/>
</p>


## Installation

### 1. Clone the repo

```bash
git clone https://github.com/CS222-UIUC/sync.git
cd sync
```
### 2. Backend setup
```bash

```
### 3. Frontend setup
```bash
cd frontend
npm install           # install React app deps
npm install firebase  # install the Firebase JS SDK
```
### 4. Upload your Google Map history
```bash

```
# Authors & Roles
Backend Team:
- Samy Bouzamondo (samyb2)
- Shria Halkoda (shalk2)

Frontend Team:
- Xinghan Chen (xc63)
- Nian Lyu (nianlyu2)
