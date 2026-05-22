import { supabase } from './supabaseClient';

const FEEDBACK_COLUMNS = 'id, message, category, is_reviewed, created_at';

export async function submitFeedback({ message, category }) {
  const { data, error } = await supabase
    .from('feedback')
    .insert({ message, category })
    .select(FEEDBACK_COLUMNS)
    .single();

  if (error) throw error;
  return data;
}

export async function fetchFeedback() {
  const { data, error } = await supabase
    .from('feedback')
    .select(FEEDBACK_COLUMNS)
    .order('created_at', { ascending: false });

  if (error) throw error;
  return data ?? [];
}

export async function setFeedbackReviewed(id, isReviewed) {
  const { data, error } = await supabase
    .from('feedback')
    .update({ is_reviewed: isReviewed })
    .eq('id', id)
    .select(FEEDBACK_COLUMNS)
    .single();

  if (error) throw error;
  return data;
}

export async function deleteFeedback(id) {
  const { error } = await supabase.from('feedback').delete().eq('id', id);

  if (error) throw error;
}
