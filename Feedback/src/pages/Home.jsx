import FeedbackForm from '../components/FeedbackForm';

export default function Home() {
  return (
    <section className="page-grid public-page">
      <div className="intro-panel">
        <p className="eyebrow">Anonymous Feedback Box</p>
        <h1>Share honest feedback with confidence.</h1>
        <p className="lede">Your message is submitted without an account or identity field.</p>
      </div>
      <FeedbackForm />
    </section>
  );
}
