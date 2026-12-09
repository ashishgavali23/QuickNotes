import React, { useState, useEffect, useCallback } from 'react';
import { notesApi } from './services/api';

export default function App() {
  const [notes, setNotes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [searchQuery, setSearchQuery] = useState('');

  // Modal state
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [currentNote, setCurrentNote] = useState(null); // null = creating, object = editing
  const [formData, setFormData] = useState({ title: '', content: '' });
  const [formSubmitting, setFormSubmitting] = useState(false);
  const [formError, setFormError] = useState(null);

  // Fetch notes on load and search change
  const fetchNotes = useCallback(async (query = '') => {
    try {
      setLoading(true);
      setError(null);
      const data = await notesApi.getAll(query);
      setNotes(data.notes);
    } catch (err) {
      setError(err.message || 'Failed to load notes. Make sure backend is running.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = setTimeout(() => {
      fetchNotes(searchQuery);
    }, 300); // Debounce search

    return () => clearTimeout(timer);
  }, [searchQuery, fetchNotes]);

  // Open modal for creating new note
  const handleOpenCreate = () => {
    setCurrentNote(null);
    setFormData({ title: '', content: '' });
    setFormError(null);
    setIsModalOpen(true);
  };

  // Open modal for editing note
  const handleOpenEdit = (note) => {
    setCurrentNote(note);
    setFormData({ title: note.title, content: note.content });
    setFormError(null);
    setIsModalOpen(true);
  };

  // Close modal
  const handleCloseModal = () => {
    setIsModalOpen(false);
    setCurrentNote(null);
    setFormData({ title: '', content: '' });
  };

  // Handle form submit (Create or Update)
  const handleSubmitForm = async (e) => {
    e.preventDefault();
    if (!formData.title.trim() || !formData.content.trim()) {
      setFormError('Title and content are required');
      return;
    }

    try {
      setFormSubmitting(true);
      setFormError(null);

      if (currentNote) {
        // Update existing note
        await notesApi.update(currentNote.id, formData);
      } else {
        // Create new note
        await notesApi.create(formData);
      }

      handleCloseModal();
      fetchNotes(searchQuery);
    } catch (err) {
      setFormError(err.message || 'Failed to save note');
    } finally {
      setFormSubmitting(false);
    }
  };

  // Handle note deletion
  const handleDeleteNote = async (id) => {
    if (!window.confirm('Are you sure you want to delete this note?')) return;

    try {
      await notesApi.delete(id);
      fetchNotes(searchQuery);
    } catch (err) {
      alert(err.message || 'Failed to delete note');
    }
  };

  // Format date helper
  const formatDate = (dateString) => {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  return (
    <div className="app-container">
      {/* Header */}
      <header className="app-header">
        <div className="header-content">
          <div className="logo">
            <div className="logo-icon">QN</div>
            <span>QuickNotes</span>
          </div>
          <button className="btn btn-primary" onClick={handleOpenCreate}>
            <span>+</span> New Note
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="main-content">
        {/* Controls Bar */}
        <div className="controls-bar">
          <div className="search-box">
            <span className="search-icon">🔍</span>
            <input
              type="text"
              className="search-input"
              placeholder="Search notes by title or content..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
        </div>

        {/* Error Alert */}
        {error && (
          <div className="alert alert-danger">
            {error}
          </div>
        )}

        {/* Loading State */}
        {loading && notes.length === 0 ? (
          <div className="spinner"></div>
        ) : notes.length === 0 ? (
          /* Empty State */
          <div className="empty-state">
            <div className="empty-icon">📝</div>
            <h3 className="empty-title">No notes found</h3>
            <p className="empty-description">
              {searchQuery ? 'Try adjusting your search query' : 'Create your first note to get started!'}
            </p>
            {!searchQuery && (
              <button className="btn btn-primary" onClick={handleOpenCreate}>
                Create Note
              </button>
            )}
          </div>
        ) : (
          /* Notes Grid */
          <div className="notes-grid">
            {notes.map((note) => (
              <div key={note.id} className="note-card">
                <div>
                  <h3 className="note-title">{note.title}</h3>
                  <p className="note-content">{note.content}</p>
                </div>
                <div className="note-footer">
                  <span className="note-date">{formatDate(note.updated_at || note.created_at)}</span>
                  <div className="note-actions">
                    <button
                      className="btn btn-secondary btn-sm"
                      onClick={() => handleOpenEdit(note)}
                    >
                      Edit
                    </button>
                    <button
                      className="btn btn-danger btn-sm"
                      onClick={() => handleDeleteNote(note.id)}
                    >
                      Delete
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </main>

      {/* Create / Edit Modal */}
      {isModalOpen && (
        <div className="modal-overlay" onClick={handleCloseModal}>
          <div className="modal-container" onClick={(e) => e.stopPropagation()}>
            <div className="modal-header">
              <h3 className="modal-title">
                {currentNote ? 'Edit Note' : 'Create New Note'}
              </h3>
              <button className="close-btn" onClick={handleCloseModal}>&times;</button>
            </div>
            <form onSubmit={handleSubmitForm}>
              <div className="modal-body">
                {formError && (
                  <div className="alert alert-danger">
                    {formError}
                  </div>
                )}
                <div className="form-group">
                  <label className="form-label">Title</label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="Enter note title..."
                    value={formData.title}
                    onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                    maxLength={200}
                    required
                  />
                </div>
                <div className="form-group">
                  <label className="form-label">Content</label>
                  <textarea
                    className="form-textarea"
                    placeholder="Write your note content here..."
                    value={formData.content}
                    onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                    maxLength={10000}
                    required
                  />
                </div>
              </div>
              <div className="modal-footer">
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={handleCloseModal}
                  disabled={formSubmitting}
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="btn btn-primary"
                  disabled={formSubmitting}
                >
                  {formSubmitting ? 'Saving...' : currentNote ? 'Update Note' : 'Create Note'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}