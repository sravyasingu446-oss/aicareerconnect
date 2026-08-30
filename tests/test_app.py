"""
Tests (tests/test_app.py)
-------------------------
Basic smoke tests to verify the app boots and routes respond.
"""

import pytest
from app import create_app, db


@pytest.fixture
def client():
    app = create_app('testing')
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client


def test_index_loads(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'AI Career Connect' in response.data


def test_login_page_loads(client):
    response = client.get('/auth/login')
    assert response.status_code == 200


def test_register_page_loads(client):
    response = client.get('/auth/register')
    assert response.status_code == 200
