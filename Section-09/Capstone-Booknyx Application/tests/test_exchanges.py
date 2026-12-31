from app import Book, ExchangeRequest, db

def test_request_and_accept(client):
    response = client.post("/request/1", data={"requester": "Sam"}, follow_redirects=True)
    assert b"Exchange request sent" in response.data
    response = client.get("/requests")
    assert b"Sam" in response.data
    response = client.post("/requests/1/accept", follow_redirects=True)
    assert b"Request accepted" in response.data

def test_owner_cannot_request_own_book(client):
    response = client.post("/request/1", data={"requester": "Maya"}, follow_redirects=True)
    assert b"cannot request your own book" in response.data
