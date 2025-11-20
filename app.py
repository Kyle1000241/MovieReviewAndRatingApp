import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Movie Review App", layout="wide")

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "username" not in st.session_state:
    st.session_state.username = ""
if "action_lock" not in st.session_state:
    st.session_state.action_lock = {}

def run_once(lock_id: str):
    if st.session_state.action_lock.get(lock_id, False):
        return False
    st.session_state.action_lock[lock_id] = True
    return True

def fetch_movies():
    try:
        res = requests.get(f"{API_URL}/movies")
        return res.json().get("movies", []) if res.ok else []
    except:
        return []

def fetch_reviews(movie_id):
    try:
        res = requests.get(f"{API_URL}/reviews/{movie_id}")
        return res.json().get("reviews", []) if res.ok else []
    except:
        return []

def fetch_all_users():
    try:
        res = requests.get(f"{API_URL}/users/all")
        return res.json().get("users", []) if res.ok else []
    except:
        return []

def fetch_all_movies():
    try:
        res = requests.get(f"{API_URL}/movies/all")
        return res.json().get("movies", []) if res.ok else []
    except:
        return []

def fetch_all_reviews():
    try:
        res = requests.get(f"{API_URL}/reviews/all")
        return res.json().get("reviews", []) if res.ok else []
    except:
        return []

def compute_avg_rating(movie_id):
    reviews = fetch_reviews(movie_id)
    if reviews:
        return sum(r["rating"] for r in reviews) / len(reviews)
    return None

with st.sidebar:
    st.title("Dashboard")

    if st.session_state.logged_in:
        if st.button("🚪 Logout"):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.action_lock = {}
            st.success("You have been logged out.")
            st.stop()

    search_query = st.text_input("Search", key="search_global")
    min_year, max_year = st.slider("Filter by year", 1900, 2100, (1900, 2100))

    st.subheader("Users")
    users = fetch_all_users()
    filtered_users = [u for u in users if search_query.lower() in u["username"].lower()]
    if filtered_users:
        for u in filtered_users:
            st.write(f"👤 {u['username']}")
            with st.form(f"remove_user_{u['id']}"):
                remove_btn = st.form_submit_button("Remove User")
                if remove_btn:
                    try:
                        res = requests.delete(f"{API_URL}/users/remove/{u['id']}")
                        if res.ok and res.json().get("status") == "success":
                            st.success("User removed!")
                            users = fetch_all_users()
                        else:
                            st.error("Failed to remove user")
                    except Exception as e:
                        st.error(f"Error removing user: {e}")
    else:
        st.write("No users found.")

    st.subheader("Movies")
    movies_all = fetch_all_movies()
    sidebar_movies = []

    for m in movies_all:
        avg = compute_avg_rating(m["id"])
        if search_query.lower() in m["title"].lower() and min_year <= m["year"] <= max_year:
            sidebar_movies.append((m, avg))

    for m, avg in sidebar_movies:
        avg_text = f" — ⭐ {avg:.2f}" if avg is not None else ""
        st.write(f"- {m['title']} ({m['year']}){avg_text}")

    st.subheader("Reviews")
    all_reviews = fetch_all_reviews()
    sidebar_reviews = [
        r for r in all_reviews
        if search_query.lower() in r["username"].lower() or search_query.lower() in str(r["movie_id"])
    ]
    for r in sidebar_reviews:
        st.write(f"{r['username']} → Movie #{r['movie_id']}: {r['rating']}⭐ — {r['comment']}")


st.title("Movie Review App")

if not st.session_state.logged_in:
    username_input = st.text_input("Username")
    password_input = st.text_input("Password", type="password")
    with st.form("login_register_form"):
        login_btn = st.form_submit_button("Login")
        register_btn = st.form_submit_button("Register")

        if login_btn and run_once("login"):
            r = requests.post(f"{API_URL}/users/login", params={"username": username_input,"password": password_input})
            if r.ok and r.json().get("status") == "success":
                st.session_state.logged_in = True
                st.session_state.username = username_input
                st.success("Logged in!")
            else:
                st.error("Invalid credentials")

        if register_btn and run_once("register"):
            r = requests.post(f"{API_URL}/users/register", params={"username": username_input,"password": password_input})
            if r.ok and r.json().get("status") == "success":
                st.success("Registered, now log in.")
            else:
                st.error("Registration failed")
    st.stop()

st.subheader(f"Logged in as **{st.session_state.username}**")

with st.expander("Add New Movie"):
    with st.form("add_movie_form"):
        title = st.text_input("Movie Title")
        year = st.number_input("Year", min_value=1900, max_value=2100)
        add_btn = st.form_submit_button("Add Movie")
        if add_btn and run_once("add_movie"):
            r = requests.post(f"{API_URL}/movies/add", params={"title": title,"year": year})
            if r.ok and r.json().get("status") == "success":
                st.success("Movie added!")
                movies_all = fetch_all_movies()
            else:
                st.error("Failed to add movie")

movies = [m for m in fetch_movies() if search_query.lower() in m["title"].lower() and min_year <= m["year"] <= max_year]

for movie in movies:
    st.write("---")
    st.markdown(f"### 🎬 {movie['title']} ({movie['year']})")

    reviews = fetch_reviews(movie["id"])
    if reviews:
        avg_rating = sum(r["rating"] for r in reviews) / len(reviews)
        st.markdown(f"**Average Rating:** ⭐ {avg_rating:.2f} ({len(reviews)} reviews)")
    else:
        st.markdown("**Average Rating:** No reviews yet")

    with st.form(f"remove_movie_{movie['id']}"):
        remove_btn = st.form_submit_button("Remove Movie")
        if remove_btn and run_once(f"movie_remove_{movie['id']}"):
            r = requests.delete(f"{API_URL}/movies/remove/{movie['id']}")
            if r.ok:
                st.success("Movie removed!")
                movies = fetch_movies()

    with st.form(f"edit_movie_{movie['id']}"):
        new_title = st.text_input("Edit Title", value=movie["title"])
        new_year = st.number_input("Edit Year", min_value=1900, max_value=2100, value=movie["year"])
        edit_btn = st.form_submit_button("Save Changes")
        if edit_btn:
            r = requests.put(f"{API_URL}/movies/edit/{movie['id']}", params={"title": new_title,"year": new_year})
            if r.ok and r.json().get("status") == "success":
                st.success("Movie updated!")
                movies = fetch_movies()

    for r in reviews:
        st.write(f"⭐ **{r['rating']}** – {r['username']} : {r['comment']}")
        with st.form(f"remove_review_{r['id']}"):
            rm_btn = st.form_submit_button("Remove Review")
            if rm_btn:
                x = requests.delete(f"{API_URL}/reviews/remove/{r['id']}")
                if x.ok and x.json().get("status") == "success":
                    st.success("Review removed!")
                    reviews = fetch_reviews(movie["id"])

        with st.form(f"edit_review_{r['id']}"):
            r_rating = st.number_input("Edit Rating", min_value=1, max_value=5, value=r["rating"])
            r_comment = st.text_input("Edit Comment", value=r["comment"])
            edit_r_btn = st.form_submit_button("Save Review")
            if edit_r_btn:
                x = requests.put(f"{API_URL}/reviews/edit/{r['id']}", params={"rating": r_rating,"comment": r_comment})
                if x.ok and x.json().get("status") == "success":
                    st.success("Review updated!")
                    reviews = fetch_reviews(movie["id"])

    with st.expander(f"Add Review for {movie['title']}"):
        form_key = f"add_review_{movie['id']}"
        rating_key = f"rating_{movie['id']}"
        comment_key = f"comment_{movie['id']}"

        with st.form(form_key):
            rating = st.number_input(
                "Rating",
                min_value=1,
                max_value=5,
                value=1,
                key=rating_key
            )
            comment = st.text_input(
                "Comment",
                value="",
                key=comment_key
            )
            submit_r = st.form_submit_button("Submit Review")

            if submit_r:
                if not st.session_state.action_lock.get(form_key, False):
                    st.session_state.action_lock[form_key] = True

                    x = requests.post(
                        f"{API_URL}/reviews/add",
                        params={
                            "movie_id": movie["id"],
                            "username": st.session_state.username,
                            "rating": rating,
                            "comment": comment
                        }
                    )
                    if x.ok and x.json().get("status") == "success":
                        st.success("Review added!")
                        reviews = fetch_reviews(movie["id"])
                    st.session_state.action_lock[form_key] = False
