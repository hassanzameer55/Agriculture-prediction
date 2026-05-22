import { useMemo, useState } from 'react';
import { SendHorizonal } from 'lucide-react';
import { FEEDBACK_CATEGORIES } from '../constants/categories';
import { isSupabaseConfigured } from '../services/supabaseClient';
import { submitFeedback } from '../services/feedbackService';

const initialForm = {
  message: '',
  category: '',
};

export default function FeedbackForm() {
  const [form, setForm] = useState(initialForm);
  const [errors, setErrors] = useState({});
  const [status, setStatus] = useState({ type: '', message: '' });
  const [isSubmitting, setIsSubmitting] = useState(false);

  const charactersRemaining = useMemo(() => 2000 - form.message.length, [form.message.length]);

  function validate(nextForm) {
    const nextErrors = {};

    if (!nextForm.category) {
      nextErrors.category = 'Choose a category.';
    }

    if (!nextForm.message.trim()) {
      nextErrors.message = 'Feedback message is required.';
    } else if (nextForm.message.trim().length < 8) {
      nextErrors.message = 'Message must be at least 8 characters.';
    }

    return nextErrors;
  }

  function handleChange(event) {
    const { name, value } = event.target;
    const nextValue = name === 'message' ? value.slice(0, 2000) : value;
    setForm((current) => ({ ...current, [name]: nextValue }));
    setErrors((current) => ({ ...current, [name]: '' }));
    setStatus({ type: '', message: '' });
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setStatus({ type: '', message: '' });

    const validationErrors = validate(form);
    setErrors(validationErrors);

    if (Object.keys(validationErrors).length > 0) return;

    if (!isSupabaseConfigured) {
      setStatus({
        type: 'error',
        message: 'Supabase environment variables are missing. Add them before submitting feedback.',
      });
      return;
    }

    setIsSubmitting(true);

    try {
      await submitFeedback({
        message: form.message.trim(),
        category: form.category,
      });
      setForm(initialForm);
      setStatus({ type: 'success', message: 'Feedback submitted successfully.' });
    } catch (error) {
      setStatus({
        type: 'error',
        message: error.message || 'Unable to submit feedback right now.',
      });
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form className="form-panel feedback-form" onSubmit={handleSubmit} noValidate>
      <div className="form-header">
        <h2>Submit Feedback</h2>
        <span className="privacy-pill">Anonymous</span>
      </div>

      <label className="field" htmlFor="category">
        <span>Category</span>
        <select id="category" name="category" value={form.category} onChange={handleChange} aria-invalid={Boolean(errors.category)}>
          <option value="">Select category</option>
          {FEEDBACK_CATEGORIES.map((category) => (
            <option key={category} value={category}>
              {category}
            </option>
          ))}
        </select>
        {errors.category && <small className="field-error">{errors.category}</small>}
      </label>

      <label className="field" htmlFor="message">
        <span>Feedback Message</span>
        <textarea
          id="message"
          name="message"
          rows="8"
          value={form.message}
          onChange={handleChange}
          placeholder="Write your feedback..."
          aria-invalid={Boolean(errors.message)}
        />
        <span className="field-meta">{charactersRemaining} characters remaining</span>
        {errors.message && <small className="field-error">{errors.message}</small>}
      </label>

      {status.message && <div className={`notice ${status.type}`}>{status.message}</div>}

      <button className="primary-button" type="submit" disabled={isSubmitting}>
        <SendHorizonal size={18} aria-hidden="true" />
        {isSubmitting ? 'Submitting' : 'Submit Feedback'}
      </button>
    </form>
  );
}
