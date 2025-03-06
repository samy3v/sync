# IMPORT THE NECESSARY LIBRARIES
from flask import Flask, request, jsonify

#ALLOWS FRONTEND/BACKEND COMMUNICATION
from flask_cors import CORS 

#FIREBASE FOR AUTHENTIFICATION
import firebase_admin  
from firebase_admin import auth, credentials

import os 
# LOADING VARIABLES FROM THE .ENV FILE 
from dotenv import load_dotenv 

load_dotenv()

app = Flask(__name__)
CORS(app)

cred = credentials.Certificate(os.getenv("FIREBASE_SERVICE_ACCOUNT_KEY"))
firebase_admin.initialize_app(cred)

# CREATING USER
def create_user(email, password):
    user = auth.create_user(email=email, password=password)
    return user

@app.route('/signup', methods=['POST'])
def signup():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    user = create_user(email, password)
    #201 STATUS MEANS CREATED 
    return jsonify({"uid": user.uid, "email": user.email}), 201


# This login checks whether or not the user exists, password verification must be done in the frontend
@app.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')
    user = auth.get_user_by_email(email)
    return jsonify({"uid": user.uid, "email": user.email}), 200

if __name__ == '__main__':
    app.run(debug=True)