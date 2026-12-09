"""
QuickNotes Backend - Flask REST API
Provides CRUD operations for notes management.
"""
import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Import our database and models
from database import init_db, get_db
from models import Note

# Initialize Flask app
app = Flask(__name__)

# Enable CORS for frontend communication
# In production, restrict origins to your frontend domain
CORS(app, resources={
    r"/api/*": {
        "origins": os.environ.get('CORS_ORIGINS', '*'),
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})

# Initialize database on startup
init_db()


@app.route('/api/health', methods=['GET'])
def health_check():
    """
    Health check endpoint.
    Used by Docker, Kubernetes, and load balancers to verify service health.
    """
    return jsonify({
        'status': 'healthy',
        'service': 'quicknotes-backend',
        'version': '1.0.0'
    }), 200


@app.route('/api/notes', methods=['GET'])
def get_notes():
    """
    GET /api/notes - Retrieve all notes with optional search.
    Query parameters:
        - search: Search term for title or content (optional)
        - limit: Maximum number of notes to return (optional, default 50)
        - offset: Pagination offset (optional, default 0)
    """
    search = request.args.get('search', '').strip()
    limit = min(int(request.args.get('limit', 50)), 100)  # Cap at 100
    offset = max(int(request.args.get('offset', 0)), 0)

    with get_db() as conn:
        if search:
            # Search in both title and content using LIKE
            query = '''
                SELECT * FROM notes
                WHERE title LIKE ? OR content LIKE ?
                ORDER BY updated_at DESC
                LIMIT ? OFFSET ?
            '''
            search_term = f'%{search}%'
            cursor = conn.execute(query, (search_term, search_term, limit, offset))
        else:
            # Get all notes, most recently updated first
            query = '''
                SELECT * FROM notes
                ORDER BY updated_at DESC
                LIMIT ? OFFSET ?
            '''
            cursor = conn.execute(query, (limit, offset))

        notes = [Note.from_row(row).to_dict() for row in cursor.fetchall()]

        # Get total count for pagination
        if search:
            count_query = 'SELECT COUNT(*) as count FROM notes WHERE title LIKE ? OR content LIKE ?'
            count_cursor = conn.execute(count_query, (f'%{search}%', f'%{search}%'))
        else:
            count_query = 'SELECT COUNT(*) as count FROM notes'
            count_cursor = conn.execute(count_query)

        total = count_cursor.fetchone()['count']

    return jsonify({
        'notes': notes,
        'pagination': {
            'total': total,
            'limit': limit,
            'offset': offset,
            'has_more': offset + limit < total
        }
    }), 200


@app.route('/api/notes/<int:note_id>', methods=['GET'])
def get_note(note_id):
    """
    GET /api/notes/<id> - Retrieve a single note by ID.
    """
    with get_db() as conn:
        cursor = conn.execute('SELECT * FROM notes WHERE id = ?', (note_id,))
        row = cursor.fetchone()

    if row is None:
        return jsonify({'error': 'Note not found'}), 404

    return jsonify(Note.from_row(row).to_dict()), 200


@app.route('/api/notes', methods=['POST'])
def create_note():
    """
    POST /api/notes - Create a new note.
    Request body (JSON):
        - title: Note title (required)
        - content: Note content (required)
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Request body must be JSON'}), 400

    # Create note instance for validation
    note = Note(
        title=data.get('title', ''),
        content=data.get('content', '')
    )

    # Validate input
    errors = note.validate()
    if errors:
        return jsonify({'errors': errors}), 400

    with get_db() as conn:
        cursor = conn.execute(
            'INSERT INTO notes (title, content) VALUES (?, ?)',
            (note.title.strip(), note.content.strip())
        )
        conn.commit()
        note.id = cursor.lastrowid

        # Fetch the created note with timestamps
        cursor = conn.execute('SELECT * FROM notes WHERE id = ?', (note.id,))
        row = cursor.fetchone()

    return jsonify(Note.from_row(row).to_dict()), 201


@app.route('/api/notes/<int:note_id>', methods=['PUT'])
def update_note(note_id):
    """
    PUT /api/notes/<id> - Update an existing note.
    Request body (JSON):
        - title: New title (optional)
        - content: New content (optional)
    At least one field must be provided.
    """
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Request body must be JSON'}), 400

    # Check if note exists
    with get_db() as conn:
        cursor = conn.execute('SELECT * FROM notes WHERE id = ?', (note_id,))
        row = cursor.fetchone()

    if row is None:
        return jsonify({'error': 'Note not found'}), 404

    existing_note = Note.from_row(row)

    # Update only provided fields
    new_title = data.get('title', existing_note.title).strip()
    new_content = data.get('content', existing_note.content).strip()

    # Validate
    updated_note = Note(
        id=note_id,
        title=new_title,
        content=new_content,
        created_at=existing_note.created_at
    )
    errors = updated_note.validate()
    if errors:
        return jsonify({'errors': errors}), 400

    # Check if anything actually changed
    if new_title == existing_note.title and new_content == existing_note.content:
        return jsonify(existing_note.to_dict()), 200

    with get_db() as conn:
        conn.execute(
            'UPDATE notes SET title = ?, content = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (new_title, new_content, note_id)
        )
        conn.commit()

        # Fetch updated note
        cursor = conn.execute('SELECT * FROM notes WHERE id = ?', (note_id,))
        row = cursor.fetchone()

    return jsonify(Note.from_row(row).to_dict()), 200


@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    """
    DELETE /api/notes/<id> - Delete a note.
    """
    with get_db() as conn:
        cursor = conn.execute('SELECT * FROM notes WHERE id = ?', (note_id,))
        row = cursor.fetchone()

    if row is None:
        return jsonify({'error': 'Note not found'}), 404

    with get_db() as conn:
        conn.execute('DELETE FROM notes WHERE id = ?', (note_id,))
        conn.commit()

    return jsonify({'message': 'Note deleted successfully'}), 200


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors for API routes."""
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors."""
    app.logger.error(f'Server error: {error}')
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    # Get port from environment or default to 5000
    port = int(os.environ.get('PORT', 5000))
    # Debug mode from environment (never enable in production!)
    debug = os.environ.get('FLASK_DEBUG', 'false').lower() == 'true'

    print(f"Starting QuickNotes Backend on port {port}")
    print(f"Debug mode: {debug}")
    print(f"Database: {os.environ.get('DATABASE_PATH', 'instance/notes.db')}")

    app.run(host='0.0.0.0', port=port, debug=debug)