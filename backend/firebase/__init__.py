#FIREBASE FOR AUTHENTIFICATION
import firebase_admin  
from firebase_admin import firestore, credentials

import os 
# LOADING VARIABLES FROM THE .ENV FILE 
from dotenv import load_dotenv 

load_dotenv()
cred = credentials.Certificate(os.getenv("FIREBASE_SERVICE_ACCOUNT_KEY"))
firebase_admin.initialize_app(cred)

db = firestore.client()