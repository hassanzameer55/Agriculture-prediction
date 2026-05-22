import { useState } from 'react';
import { LogIn } from 'lucide-react';
import { isSupabaseConfigured } from '../services/supabaseClient';

export default function AdminLogin({ authError, onLogin }) {
  const [credentials, setCredentials] = useState({ email: '', password: '' });
  const [formError, setFormError] = useState('');
  const [isSubmitting, setIsSubmitting] = useState(false);

  function handleChange(event) {
    const { name, value } = event.target;
    setCredentials((current) => ({ ...current, [name]: value }));
    setFormError('');
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setFormError('');

    if (!credentials.email.trim() || !credentials.password) {
      setFormError('Email and password are required.');
      return;
    }

    if (!isSupabaseConfigured) {
      setFormError('Supabase environment variables are missing.');
      return;
    }

    setIsSubmitting(true);

    try {
      await onLogin({
        email: credentials.email.trim(),
        password: credentials.password,
      });
    } catch (error) {
      setFormError(error.message || 'Unable to sign in.');
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <form className="form-panel login-panel" onSubmit={handleSubmit} noValidate>
      <div className="form-header">
        <div>
          <p className="eyebrow">Secure Admin</p>
          <h1>Admin Login</h1>
        </div>
      </div>

      <label className="field" htmlFor="email">
        <span>Email</span>
        <input
          id="email"
          name="email"
          type="email"
          value={credentials.email}
          onChange={handleChange}
          autoComplete="email"
          placeholder="admin@example.com"
        />
      </label>

      <label className="field" htmlFor="password">
        <span>Password</span>
        <input
          id="password"
          name="password"
          type="password"
          value={credentials.password}
          onChange={handleChange}
          autoComplete="current-password"
          placeholder="Enter password"
        />
      </label>

      {(formError || authError) && <div className="notice error">{formError || authError}</div>}

      <button className="primary-button" type="submit" disabled={isSubmitting}>
        <LogIn size={18} aria-hidden="true" />
        {isSubmitting ? 'Signing in' : 'Sign In'}
      </button>
    </form>
  );
}
