import { useEffect } from 'react';
import { supabase } from '../services/supabaseClient';

function sortNewestFirst(items) {
  return [...items].sort((a, b) => new Date(b.created_at) - new Date(a.created_at));
}

export function useRealtimeFeedback({ enabled, onChange, onError }) {
  useEffect(() => {
    if (!enabled) return undefined;

    const channel = supabase
      .channel('admin-feedback-realtime')
      .on(
        'postgres_changes',
        { event: '*', schema: 'public', table: 'feedback' },
        (payload) => {
          onChange((currentFeedback) => {
            if (payload.eventType === 'INSERT') {
              const exists = currentFeedback.some((item) => item.id === payload.new.id);
              return exists ? currentFeedback : sortNewestFirst([payload.new, ...currentFeedback]);
            }

            if (payload.eventType === 'UPDATE') {
              return sortNewestFirst(
                currentFeedback.map((item) => (item.id === payload.new.id ? payload.new : item)),
              );
            }

            if (payload.eventType === 'DELETE') {
              return currentFeedback.filter((item) => item.id !== payload.old.id);
            }

            return currentFeedback;
          });
        },
      )
      .subscribe((status, error) => {
        if (status === 'CHANNEL_ERROR' && error) {
          onError(error.message);
        }
      });

    return () => {
      supabase.removeChannel(channel);
    };
  }, [enabled, onChange, onError]);
}
