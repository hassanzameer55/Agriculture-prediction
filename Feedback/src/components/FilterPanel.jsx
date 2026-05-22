import { Search } from 'lucide-react';
import { FEEDBACK_CATEGORIES } from '../constants/categories';

export default function FilterPanel({ filters, onFilterChange, totalCount, visibleCount }) {
  function handleChange(event) {
    const { name, value } = event.target;
    onFilterChange({ ...filters, [name]: value });
  }

  function handleReset() {
    onFilterChange({ search: '', category: 'all', status: 'all' });
  }

  return (
    <section className="filter-panel" aria-label="Feedback filters">
      <label className="search-field" htmlFor="search">
        <Search size={18} aria-hidden="true" />
        <input
          id="search"
          name="search"
          type="search"
          value={filters.search}
          onChange={handleChange}
          placeholder="Search feedback"
        />
      </label>

      <label className="compact-field" htmlFor="category-filter">
        <span>Category</span>
        <select id="category-filter" name="category" value={filters.category} onChange={handleChange}>
          <option value="all">All categories</option>
          {FEEDBACK_CATEGORIES.map((category) => (
            <option key={category} value={category}>
              {category}
            </option>
          ))}
        </select>
      </label>

      <label className="compact-field" htmlFor="status-filter">
        <span>Status</span>
        <select id="status-filter" name="status" value={filters.status} onChange={handleChange}>
          <option value="all">All statuses</option>
          <option value="pending">Pending</option>
          <option value="reviewed">Reviewed</option>
        </select>
      </label>

      <div className="result-count" aria-live="polite">
        {visibleCount} of {totalCount}
      </div>

      <button className="secondary-button" type="button" onClick={handleReset}>
        Reset
      </button>
    </section>
  );
}
