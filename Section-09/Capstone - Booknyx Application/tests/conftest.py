import pytest
from app import create_app, db

@pytest.fixture()
def client(tmp_path):
    database = tmp_path / "test.db"
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{database}",
        "SECRET_KEY": "test",
        "LOAD_SAMPLE_DATA": True,
    })
    with app.test_client() as client:
        yield client
    with app.app_context():
        db.drop_all()
