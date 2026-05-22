import { CheckCircle2, Clock3, RotateCcw, Trash2 } from 'lucide-react';

const dateFormatter = new Intl.DateTimeFormat(undefined, {
  dateStyle: 'medium',
  timeStyle: 'short',
});

export default function FeedbackItem({ feedback, isBusy, onToggleReviewed, onDelete }) {
  const statusLabel = feedback.is_reviewed ? 'Reviewed' : 'Pending';
  const createdAt = feedback.created_at ? dateFormatter.format(new Date(feedback.created_at)) : 'Unknown date';

  return (
    <article className="feedback-item">
      <div className="feedback-content">
        <div className="feedback-meta">
          <span className="category-chip">{feedback.category}</span>
          <span className={`status-chip ${feedback.is_reviewed ? 'reviewed' : 'pending'}`}>
            {feedback.is_reviewed ? <CheckCircle2 size={15} aria-hidden="true" /> : <Clock3 size={15} aria-hidden="true" />}
            {statusLabel}
          </span>
          <time dateTime={feedback.created_at}>{createdAt}</time>
        </div>
        <p>{feedback.message}</p>
      </div>

      <div className="feedback-actions">
        <button
          className="secondary-button"
          type="button"
          onClick={() => onToggleReviewed(feedback)}
          disabled={isBusy}
          aria-label={feedback.is_reviewed ? 'Mark as pending' : 'Mark as reviewed'}
        >
          {feedback.is_reviewed ? <RotateCcw size={17} aria-hidden="true" /> : <CheckCircle2 size={17} aria-hidden="true" />}
          {feedback.is_reviewed ? 'Pending' : 'Reviewed'}
        </button>
        <button
          className="danger-button"
          type="button"
          onClick={() => onDelete(feedback)}
          disabled={isBusy}
          aria-label="Delete feedback"
        >
          <Trash2 size={17} aria-hidden="true" />
          Delete
        </button>
      </div>
    </article>
  );
}
