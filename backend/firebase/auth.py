from firebase_admin import auth

def create_user(email: str, password: str):
    user = auth.create_user(email=email, password=password)
    return {"uid": user.uid, "email": user.email}

def get_user_by_email(email: str):

    user = auth.get_user_by_email(email)
    return {"uid": user.uid, "email": user.email}