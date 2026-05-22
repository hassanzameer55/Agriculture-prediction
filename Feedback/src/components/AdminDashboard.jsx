import { useCallback, useEffect, useMemo, useState } from 'react';
import { Activity, RefreshCcw } from 'lucide-react';
import EmptyState from './EmptyState';
import FeedbackItem from './FeedbackItem';
import FilterPanel from './FilterPanel';
import LoadingState from './LoadingState';
import { isSupabaseConfigured } from '../services/supabaseClient';
import { deleteFeedback, fetchFeedback, setFeedbackReviewed } from '../services/feedbackService';
import { useRealtimeFeedback } from '../hooks/useRealtimeFeedback';

const initialFilters = {
  search: '',
  category: 'all',
  status: 'all',
};

function sortNewestFirst(items) {
  return [...items].sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
}

export default function AdminDashboard({ adminEmail }) {
  const [feedback, setFeedback] = useState([]);
  const [filters, setFilters] = useState(initialFilters);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [busyId, setBusyId] = useState(null);
  const [realtimeStatus, setRealtimeStatus] = useState('Live');

  const loadFeedback = useCallback(async () => {
    if (!isSupabaseConfigured) {
      setError('Supabase environment variables are missing.');
      setIsLoading(false);
      return;
    }

    setIsLoading(true);
    setError('');

    try {
      const rows = await fetchFeedback();
      setFeedback(sortNewestFirst(rows));
    } catch (fetchError) {
      setError(fetchError.message || 'Unable to load feedback.');
    } finally {
      setIsLoading(false);
    }
  }, []);

  const handleRealtimeError = useCallback((message) => {
    setRealtimeStatus('Realtime issue');
    setError(message || 'Realtime connection failed.');
  }, []);

  useRealtimeFeedback({
    enabled: isSupabaseConfigured,
    onChange: setFeedback,
    onError: handleRealtimeError,
  });

  useEffect(() => {
    loadFeedback();
  }, [loadFeedback]);

  const filteredFeedback = useMemo(() => {
    const searchText = filters.search.trim().toLowerCase();

    return feedback.filter((item) => {
      const matchesSearch = !searchText || item.message.toLowerCase().includes(searchText);
      const matchesCategory = filters.category === 'all' || item.category === filters.category;
      const matchesStatus =
        filters.status === 'all' ||
        (filters.status === 'reviewed' && item.is_reviewed) ||
        (filters.status === 'pending' && !item.is_reviewed);

      return matchesSearch && matchesCategory && matchesStatus;
    });
  }, [feedback, filters]);

  const dashboardStats = useMemo(() => {
    const reviewed = feedback.filter((item) => item.is_reviewed).length;
    const pending = feedback.length - reviewed;
    return { total: feedback.length, reviewed, pending };
  }, [feedback]);

  async function handleToggleReviewed(item) {
    const nextReviewed = !item.is_reviewed;
    const previousFeedback = feedback;

    setBusyId(item.id);
    setFeedback((current) =>
      sortNewestFirst(current.map((entry) => (entry.id === item.id ? { ...entry, is_reviewed: nextReviewed } : entry))),
    );

    try {
      await setFeedbackReviewed(item.id, nextReviewed);
    } catch (updateError) {
      setFeedback(previousFeedback);
      setError(updateError.message || 'Unable to update review status.');
    } finally {
      setBusyId(null);
    }
  }

  async function handleDelete(item) {
    const shouldDelete = window.confirm('Delete this feedback permanently?');
    if (!shouldDelete) return;

    const previousFeedback = feedback;
    setBusyId(item.id);
    setFeedback((current) => current.filter((entry) => entry.id !== item.id));

    try {
      await deleteFeedback(item.id);
    } catch (deleteError) {
      setFeedback(previousFeedback);
      setError(deleteError.message || 'Unable to delete feedback.');
    } finally {
      setBusyId(null);
    }
  }

  if (isLoading) {
    return <LoadingState label="Loading feedback" />;
  }

  return (
    <div className="dashboard">
      <section className="dashboard-hero">
        <div>
          <p className="eyebrow">Admin Dashboard</p>
          <h1>Feedback Review</h1>
          {adminEmail && <p className="admin-email">{adminEmail}</p>}
        </div>
        <div className="live-indicator" aria-live="polite">
          <Activity size={17} aria-hidden="true" />
          {realtimeStatus}
        </div>
      </section>

      <section className="stats-grid" aria-label="Feedback summary">
        <div className="stat-card">
          <span>Total</span>
          <strong>{dashboardStats.total}</strong>
        </div>
        <div className="stat-card">
          <span>Pending</span>
          <strong>{dashboardStats.pending}</strong>
        </div>
        <div className="stat-card">
          <span>Reviewed</span>
          <strong>{dashboardStats.reviewed}</strong>
        </div>
      </section>

      {error && (
        <div className="notice error dashboard-notice">
          {error}
          <button className="inline-action" type="button" onClick={loadFeedback}>
            <RefreshCcw size={15} aria-hidden="true" />
            Retry
          </button>
        </div>
      )}

      <FilterPanel
        filters={filters}
        onFilterChange={setFilters}
        totalCount={feedback.length}
        visibleCount={filteredFeedback.length}
      />

      <section className="feedback-list" aria-label="Feedback records">
        {filteredFeedback.length > 0 ? (
          filteredFeedback.map((item) => (
            <FeedbackItem
              key={item.id}
              feedback={item}
              isBusy={busyId === item.id}
              onToggleReviewed={handleToggleReviewed}
              onDelete={handleDelete}
            />
          ))
        ) : (
          <EmptyState
            title={feedback.length === 0 ? 'No feedback yet' : 'No matching feedback'}
            message={feedback.length === 0 ? 'New submissions appear here automatically.' : 'Adjust filters to widen the view.'}
          />
        )}
      </section>
    </div>
  );
}
