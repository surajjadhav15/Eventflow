import { useEffect, useState } from 'react'
import './App.css'

const API = 'http://127.0.0.1:8000'

type EventItem = {
  id: number
  event_code: string
  name: string
  venue: string
  category: string
  start_at: string
  ticket_price: number
  seats_available: number
}

type Booking = {
  id: number
  event_id: number
  ticket_count: number
  total_price: number
  booked_at: string
  status: string
}

async function request(path: string, token: string, options: RequestInit = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...options.headers,
    },
  })

  const data = response.status === 204 ? null : await response.json()

  if (!response.ok) {
    throw new Error(data?.detail || 'Something went wrong')
  }

  return data
}

function App() {
  const [token, setToken] = useState(localStorage.getItem('eventflow_token') || '')
  const [role, setRole] = useState('user')
  const [page, setPage] = useState('events')
  const [authMode, setAuthMode] = useState('login')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [events, setEvents] = useState<EventItem[]>([])
  const [bookings, setBookings] = useState<Booking[]>([])
  const [search, setSearch] = useState('')
  const [category, setCategory] = useState('')
  const [venue, setVenue] = useState('')
  const [ticketCounts, setTicketCounts] = useState<Record<number, number>>({})
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [editingEvent, setEditingEvent] = useState<EventItem | null>(null)

  const [editForm, setEditForm] = useState({
    name: '',
    venue: '',
    category: '',
    start_at: '',
    ticket_price: '0',
    seats_available: '0',
  })

  const [newEvent, setNewEvent] = useState({
    event_code: '',
    name: '',
    venue: '',
    category: 'Technology',
    start_at: '',
    ticket_price: '500',
    seats_available: '100',
  })

  function notify(text: string) {
    setMessage(text)
    window.setTimeout(() => setMessage(''), 3500)
  }

  async function loadEvents() {
    try {
      const params = new URLSearchParams()
      if (search) params.set('name', search)
      if (category) params.set('category', category)
      if (venue) params.set('venue', venue)
      const query = params.toString()
      const data = await request(`/api/v1/events${query ? `?${query}` : ''}`, token)
      setEvents(data)
    } catch (error) {
      notify(error instanceof Error ? error.message : 'Could not load events')
    }
  }

  async function loadBookings() {
    try {
      const data = await request('/api/v1/bookings', token)
      setBookings(data)
    } catch (error) {
      notify(error instanceof Error ? error.message : 'Could not load bookings')
    }
  }

  async function loadProfile(currentToken: string) {
    try {
      const user = await request('/api/v1/auth/me', currentToken)
      setRole(user.role)
    } catch {
      localStorage.removeItem('eventflow_token')
      setToken('')
    }
  }

  useEffect(() => {
    if (token) {
      loadProfile(token)
      loadEvents()
    }
  }, [token])

  useEffect(() => {
    if (token && page === 'bookings') loadBookings()
  }, [token, page])

  async function authenticate(event: React.FormEvent) {
    event.preventDefault()
    setLoading(true)

    try {
      const path = authMode === 'login'
        ? '/api/v1/auth/login'
        : '/api/v1/auth/register'

      const data = await request(path, '', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      })

      if (authMode === 'register') {
        notify('Account created. Please log in.')
        setAuthMode('login')
      } else {
        localStorage.setItem('eventflow_token', data.access_token)
        setToken(data.access_token)
        notify('Welcome to EventFlow!')
      }
    } catch (error) {
      notify(error instanceof Error ? error.message : 'Authentication failed')
    } finally {
      setLoading(false)
    }
  }

  function logout() {
    localStorage.removeItem('eventflow_token')
    setToken('')
    setRole('user')
    setPage('events')
  }

  async function bookEvent(eventId: number) {
    try {
      const count = ticketCounts[eventId] || 1
      await request('/api/v1/bookings', token, {
        method: 'POST',
        body: JSON.stringify({ event_id: eventId, ticket_count: count }),
      })
      notify('Tickets booked successfully!')
      loadEvents()
    } catch (error) {
      notify(error instanceof Error ? error.message : 'Booking failed')
    }
  }

  async function cancelBooking(id: number) {
    try {
      await request(`/api/v1/bookings/${id}/cancel`, token, { method: 'POST' })
      notify('Booking cancelled successfully.')
      loadBookings()
      loadEvents()
    } catch (error) {
      notify(error instanceof Error ? error.message : 'Cancellation failed')
    }
  }

  async function createEvent(event: React.FormEvent) {
    event.preventDefault()
    try {
      await request('/api/v1/events', token, {
        method: 'POST',
        body: JSON.stringify({
          ...newEvent,
          ticket_price: Number(newEvent.ticket_price),
          seats_available: Number(newEvent.seats_available),
          start_at: new Date(newEvent.start_at).toISOString(),
        }),
      })
      notify('Event created successfully!')
      setNewEvent({
        event_code: '',
        name: '',
        venue: '',
        category: 'Technology',
        start_at: '',
        ticket_price: '500',
        seats_available: '100',
      })
      loadEvents()
    } catch (error) {
      notify(error instanceof Error ? error.message : 'Could not create event')
    }
  }
  function startEditing(event: EventItem) {
    setEditingEvent(event)

    setEditForm({
      name: event.name,
      venue: event.venue,
      category: event.category,
      start_at: new Date(event.start_at).toISOString().slice(0, 16),
      ticket_price: String(event.ticket_price),
      seats_available: String(event.seats_available),
    })
  }

  async function updateEvent(event: React.FormEvent) {
    event.preventDefault()

    if (!editingEvent) return

    try {
      await request(`/api/v1/events/${editingEvent.id}`, token, {
        method: 'PUT',
        body: JSON.stringify({
          ...editForm,
          ticket_price: Number(editForm.ticket_price),
          seats_available: Number(editForm.seats_available),
          start_at: new Date(editForm.start_at).toISOString(),
        }),
      })

      notify('Event updated successfully!')
      setEditingEvent(null)
      await loadEvents()
    } catch (error) {
      notify(error instanceof Error ? error.message : 'Event update failed')
    }
  }

  async function deleteEvent(id: number) {
    if (!window.confirm('Are you sure you want to delete this event?')) return
    try {
      await request(`/api/v1/events/${id}`, token, { method: 'DELETE' })
      notify('Event deleted.')
      loadEvents()
    } catch (error) {
      notify(error instanceof Error ? error.message : 'Delete failed')
    }
  }

  if (!token) {
    return (
      <main className="auth-screen">
        <section className="auth-card">
          <div className="brand-mark">E</div>
          <p className="eyebrow">EVENTFLOW PLATFORM</p>
          <h1>{authMode === 'login' ? 'Welcome back' : 'Create your account'}</h1>
          <p className="muted">Your next experience starts here.</p>

          <form onSubmit={authenticate} className="form-stack">
            <label>Email address</label>
            <input type="email" required value={email} onChange={e => setEmail(e.target.value)} placeholder="you@example.com" />
            <label>Password</label>
            <input type="password" required minLength={8} value={password} onChange={e => setPassword(e.target.value)} placeholder="At least 8 characters" />
            <button className="primary-btn" disabled={loading}>
              {loading ? 'Please wait...' : authMode === 'login' ? 'Sign in' : 'Create account'}
            </button>
          </form>

          <p className="switch-auth">
            {authMode === 'login' ? "Don't have an account?" : 'Already registered?'}
            <button onClick={() => setAuthMode(authMode === 'login' ? 'register' : 'login')}>
              {authMode === 'login' ? 'Create account' : 'Sign in'}
            </button>
          </p>
          {message && <div className="notice">{message}</div>}
        </section>
      </main>
    )
  }

  return (
    <div className="app-shell">
      <header className="topbar">
        <div className="brand"><span className="brand-mark small">E</span> EventFlow</div>
        <nav>
          <button className={page === 'events' ? 'nav-active' : ''} onClick={() => setPage('events')}>Explore Events</button>
          <button className={page === 'bookings' ? 'nav-active' : ''} onClick={() => setPage('bookings')}>My Bookings</button>
          {role === 'admin' && <button className={page === 'admin' ? 'nav-active' : ''} onClick={() => setPage('admin')}>Admin</button>}
        </nav>
        <div className="user-area">
          <span>{role === 'admin' ? 'Administrator' : email || 'Account'}</span>
          <button className="logout-btn" onClick={logout}>Sign out</button>
        </div>
      </header>

      <main className="main-content">
        {message && <div className="toast">{message}</div>}

        {page === 'events' && (
          <>
            <section className="hero">
              <p className="eyebrow">DISCOVER • EXPERIENCE • CONNECT</p>
              <h1>Find your next<br /><span>great experience.</span></h1>
              <p>Discover events, book your tickets and make memories.</p>
            </section>

            <section className="search-panel">
              <input placeholder="Search event name..." value={search} onChange={e => setSearch(e.target.value)} />
              <input placeholder="Category..." value={category} onChange={e => setCategory(e.target.value)} />
              <input placeholder="Venue..." value={venue} onChange={e => setVenue(e.target.value)} />
              <button className="primary-btn" onClick={loadEvents}>Search events</button>
              <button className="secondary-btn" onClick={() => { setSearch(''); setCategory(''); setVenue(''); setTimeout(loadEvents, 0) }}>Clear</button>
            </section>

            <div className="section-heading">
              <div><p className="eyebrow">WHAT'S HAPPENING</p><h2>Upcoming events</h2></div>
              <span>{events.length} events found</span>
            </div>

            <section className="event-grid">
              {events.map(event => (
                <article className="event-card" key={event.id}>
                  <div className="event-art"><span>{event.category}</span><div>✦</div></div>
                  <div className="event-info">
                    <span className="category-tag">{event.category}</span>
                    <h3>{event.name}</h3>
                    <p>📍 {event.venue}</p>
                    <p>📅 {new Date(event.start_at).toLocaleString()}</p>
                    <div className="event-bottom">
                      <div><strong>₹{Number(event.ticket_price).toFixed(2)}</strong><small>{event.seats_available} seats left</small></div>
                      <div className="booking-controls">
                        <input type="number" min="1" max={event.seats_available} value={ticketCounts[event.id] || 1} onChange={e => setTicketCounts({ ...ticketCounts, [event.id]: Math.max(1, Number(e.target.value)) })} />
                        <button className="primary-btn" disabled={event.seats_available < 1} onClick={() => bookEvent(event.id)}>Book</button>
                      </div>
                    </div>
                    {role === 'admin' && <button className="delete-btn" onClick={() => deleteEvent(event.id)}>Delete event</button>}
                  </div>
                </article>
              ))}
              {events.length === 0 && <p className="empty-state">No events found. Try changing your search.</p>}
            </section>
          </>
        )}

        {page === 'bookings' && (
          <>
            <div className="section-heading"><div><p className="eyebrow">YOUR ACTIVITY</p><h2>My Bookings</h2></div><button className="secondary-btn" onClick={loadBookings}>Refresh</button></div>
            <section className="booking-list">
              {bookings.map(booking => (
                <article className="booking-row" key={booking.id}>
                  <div><span className={booking.status === 'confirmed' ? 'status-confirmed' : 'status-cancelled'}>{booking.status}</span><h3>Booking #{booking.id}</h3><p>Event ID: {booking.event_id} · {booking.ticket_count} tickets</p><small>Booked: {new Date(booking.booked_at).toLocaleString()}</small></div>
                  <div className="booking-price"><strong>₹{Number(booking.total_price).toFixed(2)}</strong>{booking.status === 'confirmed' && <button className="cancel-btn" onClick={() => cancelBooking(booking.id)}>Cancel booking</button>}</div>
                </article>
              ))}
              {bookings.length === 0 && <p className="empty-state">You haven't booked any events yet.</p>}
            </section>
          </>
        )}

        {page === 'admin' && role === 'admin' && (
          <>
            <div className="section-heading"><div><p className="eyebrow">CONTROL PANEL</p><h2>Manage events</h2></div></div>
            {editingEvent && (
              <form className="admin-form" onSubmit={updateEvent}>
                <h3>Edit event: {editingEvent.name}</h3>

                <div className="form-grid">
                  <label>
                    Event name
                    <input
                      required
                      value={editForm.name}
                      onChange={e => setEditForm({ ...editForm, name: e.target.value })}
                    />
                  </label>

                  <label>
                    Venue
                    <input
                      required
                      value={editForm.venue}
                      onChange={e => setEditForm({ ...editForm, venue: e.target.value })}
                    />
                  </label>

                  <label>
                    Category
                    <input
                      required
                      value={editForm.category}
                      onChange={e => setEditForm({ ...editForm, category: e.target.value })}
                    />
                  </label>

                  <label>
                    Date and time
                    <input
                      type="datetime-local"
                      required
                      value={editForm.start_at}
                      onChange={e => setEditForm({ ...editForm, start_at: e.target.value })}
                    />
                  </label>

                  <label>
                    Ticket price (₹)
                    <input
                      type="number"
                      min="0"
                      step="0.01"
                      required
                      value={editForm.ticket_price}
                      onChange={e => setEditForm({ ...editForm, ticket_price: e.target.value })}
                    />
                  </label>

                  <label>
                    Available seats
                    <input
                      type="number"
                      min="0"
                      required
                      value={editForm.seats_available}
                      onChange={e => setEditForm({ ...editForm, seats_available: e.target.value })}
                    />
                  </label>
                </div>

                <button type="submit" className="primary-btn">Save changes</button>
                <button
                  type="button"
                  className="secondary-btn"
                  onClick={() => setEditingEvent(null)}
                >
                  Cancel
                </button>
              </form>
            )}
            <form className="admin-form" onSubmit={createEvent}>
              <h3>Create a new event</h3>
              <div className="form-grid">
                <label>Event code<input required value={newEvent.event_code} onChange={e => setNewEvent({ ...newEvent, event_code: e.target.value })} /></label>
                <label>Event name<input required value={newEvent.name} onChange={e => setNewEvent({ ...newEvent, name: e.target.value })} /></label>
                <label>Venue<input required value={newEvent.venue} onChange={e => setNewEvent({ ...newEvent, venue: e.target.value })} /></label>
                <label>Category<input required value={newEvent.category} onChange={e => setNewEvent({ ...newEvent, category: e.target.value })} /></label>
                <label>Date and time<input type="datetime-local" required value={newEvent.start_at} onChange={e => setNewEvent({ ...newEvent, start_at: e.target.value })} /></label>
                <label>Ticket price (₹)<input type="number" min="0" step="0.01" required value={newEvent.ticket_price} onChange={e => setNewEvent({ ...newEvent, ticket_price: e.target.value })} /></label>
                <label>Available seats<input type="number" min="0" required value={newEvent.seats_available} onChange={e => setNewEvent({ ...newEvent, seats_available: e.target.value })} /></label>
              </div>
              <button className="primary-btn">Create event</button>
            </form>
            <h3 className="admin-list-title">Existing events</h3>
            <section className="admin-event-list">
              {events.map(event => (
                <div key={event.id}>
                  <span>{event.name} · {event.event_code}</span>
                  <button
                    type="button"
                    className="secondary-btn"
                    onClick={() => startEditing(event)}
                  >
                    Edit
                  </button>
                  <button
                    type="button"
                    className="delete-btn"
                    onClick={() => deleteEvent(event.id)}
                  >
                    Delete
                  </button>
                </div>
              ))}
            </section>
          </>
        )}
      </main>

      <footer>© 2026 EventFlow · Event ticket booking platform</footer>
    </div>
  )
}

export default App
