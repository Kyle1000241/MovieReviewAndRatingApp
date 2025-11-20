from fastapi import APIRouter
from movie.database import validate_user, add_user, get_connection, remove_user

router = APIRouter()

@router.post("/login")
def login(username: str, password: str):
    if validate_user(username, password):
        return {"status": "success", "username": username}
    return {"status": "failed", "message": "Invalid credentials"}

@router.post("/register")
def register(username: str, password: str):
    try:
        add_user(username, password)
        return {"status": "success"}
    except Exception as e:
        return {"status": "failed", "message": str(e)}

@router.get("/all")
def get_all_users():
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, username FROM users")
        rows = cursor.fetchall()
        conn.close()
        return {"users": [{"id": r[0], "username": r[1]} for r in rows]}
    except Exception as e:
        return {"users": [], "message": str(e)}

@router.delete("/remove/{user_id}")
def remove_user_endpoint(user_id: int):
    try:
        remove_user(user_id)
        return {"status": "success", "message": "User removed"}
    except Exception as e:
        return {"status": "error", "message": str(e)}
