import { Link, NavLink } from 'react-router-dom';
import { Lock, LogOut, MessageSquareText } from 'lucide-react';

export default function Navbar({ isAuthenticated, onLogout }) {
  return (
    <header className="site-header">
      <Link className="brand" to="/" aria-label="Anonymous Feedback Box home">
        <span className="brand-mark">
          <MessageSquareText size={22} aria-hidden="true" />
        </span>
        <span>Feedback Box</span>
      </Link>

      <nav className="nav-actions" aria-label="Primary navigation">
        <NavLink className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`} to="/">
          Submit
        </NavLink>
        <NavLink className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`} to="/admin">
          <Lock size={16} aria-hidden="true" />
          Admin
        </NavLink>
        {isAuthenticated && (
          <button className="icon-button logout-button" type="button" onClick={onLogout} aria-label="Log out">
            <LogOut size={18} aria-hidden="true" />
          </button>
        )}
      </nav>
    </header>
  );
}
