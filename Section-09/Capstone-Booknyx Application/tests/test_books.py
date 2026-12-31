from app import Book

def test_home_shows_sample_books(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"Atomic Habits" in response.data
    assert b"The Alchemist" in response.data

def test_search_by_title(client):
    response = client.get("/?q=Clean")
    assert b"Clean Code" in response.data
    assert b"Atomic Habits" not in response.data

def test_add_book(client):
    response = client.post("/add", data={
        "title": "The Hobbit", "author": "J.R.R. Tolkien",
        "category": "Fiction", "condition": "Good", "owner": "Riya"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"The Hobbit" in response.data
