import { Navigate, Route, Routes } from 'react-router-dom';
import Navbar from './components/Navbar';
import Admin from './pages/Admin';
import Home from './pages/Home';
import { useAuth } from './hooks/useAuth';

export default function App() {
  const auth = useAuth();

  return (
    <div className="app-shell">
      <Navbar isAuthenticated={auth.isAuthenticated} onLogout={auth.signOut} />
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/admin" element={<Admin auth={auth} />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  );
}
