from . import db

def save_user_profile(uid: str, profile_data: dict) -> None:
    db.collection("users").document(uid).set(profile_data)

def get_user_profile(uid: str) -> dict:
    """Retrieves a user profile from Firestore."""
    doc = db.collection("users").document(uid).get()
    if doc.exists:
        return doc.to_dict()
    else:
        return None
