import AdminDashboard from '../components/AdminDashboard';
import AdminLogin from '../components/AdminLogin';
import LoadingState from '../components/LoadingState';

export default function Admin({ auth }) {
  if (auth.isLoading) {
    return <LoadingState label="Restoring admin session" />;
  }

  return (
    <section className="admin-page">
      {auth.isAuthenticated ? (
        <AdminDashboard adminEmail={auth.user?.email} />
      ) : (
        <AdminLogin authError={auth.authError} onLogin={auth.signIn} />
      )}
    </section>
  );
}
