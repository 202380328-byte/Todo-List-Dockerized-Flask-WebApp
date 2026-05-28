import pytest
import os

os.environ['DATABASE_URL'] = 'sqlite:///:memory:'

from app import app, db


@pytest.fixture
def client():

    app.config['TESTING'] = True

    with app.app_context():

        db.drop_all()
        db.create_all()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


# ==================================
# POSITIVE TESTS
# ==================================

def test_get_todos(client):

    response = client.get('/api/todos')

    assert response.status_code == 200
    assert response.json == []


def test_create_todo(client):

    response = client.post(
        '/api/todos',
        json={
            'task': 'Study Flask',
            'user_id': 1
        }
    )

    assert response.status_code == 201
    assert response.json['task'] == 'Study Flask'


def test_update_todo(client):

    create_response = client.post(
        '/api/todos',
        json={
            'task': 'Old Task',
            'user_id': 1
        }
    )

    todo_id = create_response.json['id']

    response = client.put(
        f'/api/todos/{todo_id}',
        json={
            'task': 'Updated Task'
        }
    )

    assert response.status_code == 200
    assert response.json['task'] == 'Updated Task'


def test_delete_todo(client):

    create_response = client.post(
        '/api/todos',
        json={
            'task': 'To Delete',
            'user_id': 1
        }
    )

    todo_id = create_response.json['id']

    response = client.delete(
        f'/api/todos/{todo_id}'
    )

    assert response.status_code == 200
    assert response.json['message'] == 'Todo deleted successfully'


# ==================================
# NEGATIVE TESTS
# ==================================

def test_create_todo_missing_task(client):

    response = client.post(
        '/api/todos',
        json={}
    )

    assert response.status_code == 400


def test_update_nonexistent_todo(client):

    response = client.put(
        '/api/todos/999',
        json={
            'task': 'Does not exist'
        }
    )

    assert response.status_code == 404


def test_delete_nonexistent_todo(client):

    response = client.delete('/api/todos/999')

    assert response.status_code == 404