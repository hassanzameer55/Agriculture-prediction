import { Inbox } from 'lucide-react';

export default function EmptyState({ title, message }) {
  return (
    <div className="state-panel empty-state">
      <Inbox size={34} aria-hidden="true" />
      <h3>{title}</h3>
      {message && <p>{message}</p>}
    </div>
  );
}
