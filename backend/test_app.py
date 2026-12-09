"""
Backend Tests for QuickNotes
Run with: python -m pytest test_app.py -v
"""
import pytest
import tempfile
import os
import sys

# Add backend to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app
from database import init_db, get_db, DATABASE_PATH


@pytest.fixture
def client():
    """Create a test client with temporary database."""
    # Use temporary database for testing
    db_fd, db_path = tempfile.mkstemp()
    os.environ['DATABASE_PATH'] = db_path

    app.config['TESTING'] = True
    with app.test_client() as client:
        with app.app_context():
            init_db()
        yield client

    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def sample_note():
    """Sample note data for testing."""
    return {
        'title': 'Test Note',
        'content': 'This is a test note content.'
    }


def test_health_check(client):
    """Test health check endpoint."""
    response = client.get('/api/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'
    assert data['service'] == 'quicknotes-backend'


def test_create_note(client, sample_note):
    """Test creating a new note."""
    response = client.post('/api/notes',
                          json=sample_note,
                          content_type='application/json')
    assert response.status_code == 201
    data = response.get_json()
    assert data['title'] == sample_note['title']
    assert data['content'] == sample_note['content']
    assert 'id' in data
    assert 'created_at' in data
    assert 'updated_at' in data


def test_create_note_validation(client):
    """Test validation when creating note."""
    # Missing title
    response = client.post('/api/notes',
                          json={'content': 'Content only'},
                          content_type='application/json')
    assert response.status_code == 400
    data = response.get_json()
    assert 'errors' in data

    # Missing content
    response = client.post('/api/notes',
                          json={'title': 'Title only'},
                          content_type='application/json')
    assert response.status_code == 400

    # Empty strings
    response = client.post('/api/notes',
                          json={'title': '', 'content': ''},
                          content_type='application/json')
    assert response.status_code == 400


def test_get_notes(client, sample_note):
    """Test retrieving notes."""
    # Create a note first
    client.post('/api/notes', json=sample_note, content_type='application/json')

    # Get all notes
    response = client.get('/api/notes')
    assert response.status_code == 200
    data = response.get_json()
    assert 'notes' in data
    assert len(data['notes']) == 1
    assert data['notes'][0]['title'] == sample_note['title']
    assert 'pagination' in data


def test_get_single_note(client, sample_note):
    """Test retrieving a single note by ID."""
    # Create a note
    create_response = client.post('/api/notes', json=sample_note, content_type='application/json')
    note_id = create_response.get_json()['id']

    # Get the note
    response = client.get(f'/api/notes/{note_id}')
    assert response.status_code == 200
    data = response.get_json()
    assert data['id'] == note_id
    assert data['title'] == sample_note['title']


def test_get_nonexistent_note(client):
    """Test retrieving a note that doesn't exist."""
    response = client.get('/api/notes/999')
    assert response.status_code == 404
    data = response.get_json()
    assert 'error' in data


def test_update_note(client, sample_note):
    """Test updating a note."""
    # Create a note
    create_response = client.post('/api/notes', json=sample_note, content_type='application/json')
    note_id = create_response.get_json()['id']

    # Update the note
    updated_data = {
        'title': 'Updated Title',
        'content': 'Updated content'
    }
    response = client.put(f'/api/notes/{note_id}',
                         json=updated_data,
                         content_type='application/json')
    assert response.status_code == 200
    data = response.get_json()
    assert data['title'] == updated_data['title']
    assert data['content'] == updated_data['content']


def test_update_note_partial(client, sample_note):
    """Test partial update of a note."""
    create_response = client.post('/api/notes', json=sample_note, content_type='application/json')
    note_id = create_response.get_json()['id']

    # Update only title
    response = client.put(f'/api/notes/{note_id}',
                         json={'title': 'New Title Only'},
                         content_type='application/json')
    assert response.status_code == 200
    data = response.get_json()
    assert data['title'] == 'New Title Only'
    assert data['content'] == sample_note['content']


def test_update_nonexistent_note(client):
    """Test updating a note that doesn't exist."""
    response = client.put('/api/notes/999',
                         json={'title': 'New Title'},
                         content_type='application/json')
    assert response.status_code == 404


def test_delete_note(client, sample_note):
    """Test deleting a note."""
    create_response = client.post('/api/notes', json=sample_note, content_type='application/json')
    note_id = create_response.get_json()['id']

    # Delete the note
    response = client.delete(f'/api/notes/{note_id}')
    assert response.status_code == 200
    data = response.get_json()
    assert 'message' in data

    # Verify it's gone
    get_response = client.get(f'/api/notes/{note_id}')
    assert get_response.status_code == 404


def test_delete_nonexistent_note(client):
    """Test deleting a note that doesn't exist."""
    response = client.delete('/api/notes/999')
    assert response.status_code == 404


def test_search_notes(client):
    """Test searching notes."""
    # Create test notes
    client.post('/api/notes', json={'title': 'Meeting Notes', 'content': 'Discuss project timeline'}, content_type='application/json')
    client.post('/api/notes', json={'title': 'Shopping List', 'content': 'Buy groceries and milk'}, content_type='application/json')
    client.post('/api/notes', json={'title': 'Project Ideas', 'content': 'New feature ideas for the app'}, content_type='application/json')

    # Search by title
    response = client.get('/api/notes?search=meeting')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['notes']) == 1
    assert data['notes'][0]['title'] == 'Meeting Notes'

    # Search by content
    response = client.get('/api/notes?search=groceries')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['notes']) == 1
    assert data['notes'][0]['title'] == 'Shopping List'

    # Search with no results
    response = client.get('/api/notes?search=nonexistent')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['notes']) == 0


def test_pagination(client):
    """Test pagination of notes."""
    # Create multiple notes
    for i in range(15):
        client.post('/api/notes',
                   json={'title': f'Note {i}', 'content': f'Content {i}'},
                   content_type='application/json')

    # Get first page (default limit 50)
    response = client.get('/api/notes')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['notes']) == 15

    # Get with limit
    response = client.get('/api/notes?limit=5')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['notes']) == 5
    assert data['pagination']['limit'] == 5
    assert data['pagination']['has_more'] == True

    # Get second page
    response = client.get('/api/notes?limit=5&offset=5')
    assert response.status_code == 200
    data = response.get_json()
    assert len(data['notes']) == 5
    assert data['pagination']['offset'] == 5


if __name__ == '__main__':
    pytest.main([__file__, '-v'])