import { useCallback, useEffect, useState } from "react";
import adminExperienceService from "../../services/adminExperienceService";
import "../../styles/admin-editorial.css";

async function fetchEditorialData() {
  const [postData, categoryData] = await Promise.all([
    adminExperienceService.getEditorialPosts(),
    adminExperienceService.getEditorialCategories?.() ??
      Promise.resolve([]),
  ]);

  return {
    posts: postData.results || postData,
    categories: categoryData.results || categoryData,
  };
}

function AdminEditorialPage() {
  const [posts, setPosts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [form, setForm] = useState({
    title: "",
    excerpt: "",
    content: "",
    category: "",
    read_time_minutes: 3,
    status: "DRAFT",
    is_featured: false,
  });

  const applyEditorialData = useCallback((data) => {
    setPosts(data.posts);
    setCategories(data.categories);
  }, []);

  const loadData = useCallback(async () => {
    setLoading(true);

    try {
      const data = await fetchEditorialData();
      applyEditorialData(data);
    } catch {
      setError("Unable to load editorial content.");
    } finally {
      setLoading(false);
    }
  }, [applyEditorialData]);

  useEffect(() => {
    let active = true;

    Promise.resolve()
      .then(() => {
        if (!active) return null;
        setLoading(true);
        return fetchEditorialData();
      })
      .then((data) => {
        if (!active || !data) return;
        applyEditorialData(data);
      })
      .catch(() => {
        if (!active) return;
        setError("Unable to load editorial content.");
      })
      .finally(() => {
        if (active) {
          setLoading(false);
        }
      });

    return () => {
      active = false;
    };
  }, [applyEditorialData]);

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");

    try {
      await adminExperienceService.createEditorialPost({
        ...form,
        category: Number(form.category),
        read_time_minutes: Number(form.read_time_minutes),
        published_at:
          form.status === "PUBLISHED"
            ? new Date().toISOString()
            : null,
      });

      setForm({
        title: "",
        excerpt: "",
        content: "",
        category: "",
        read_time_minutes: 3,
        status: "DRAFT",
        is_featured: false,
      });

      await loadData();
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to save the article. Check the required fields."
      );
    }
  }

  return (
    <main className="admin-editorial">
      <header>
        <span>CONTENT MANAGEMENT</span>
        <h1>The Style Edit</h1>
        <p>Create and manage LuxeLane editorial stories.</p>
      </header>

      {error && <p className="admin-editorial-error">{error}</p>}

      <section className="admin-editorial-panel">
        <h2>Create an article</h2>

        <form onSubmit={handleSubmit}>
          <label>
            Article title
            <input
              value={form.title}
              onChange={(e) =>
                setForm({ ...form, title: e.target.value })
              }
              required
            />
          </label>

          <label>
            Category
            <select
              value={form.category}
              onChange={(e) =>
                setForm({ ...form, category: e.target.value })
              }
              required
            >
              <option value="">Select category</option>
              {categories.map((category) => (
                <option key={category.id} value={category.id}>
                  {category.name}
                </option>
              ))}
            </select>
          </label>

          <label>
            Short description
            <textarea
              value={form.excerpt}
              onChange={(e) =>
                setForm({ ...form, excerpt: e.target.value })
              }
              maxLength={300}
              required
            />
          </label>

          <label>
            Article content
            <textarea
              value={form.content}
              onChange={(e) =>
                setForm({ ...form, content: e.target.value })
              }
              rows={10}
              required
            />
          </label>

          <label>
            Reading time (minutes)
            <input
              type="number"
              min="1"
              value={form.read_time_minutes}
              onChange={(e) =>
                setForm({
                  ...form,
                  read_time_minutes: e.target.value,
                })
              }
            />
          </label>

          <label>
            Publication status
            <select
              value={form.status}
              onChange={(e) =>
                setForm({ ...form, status: e.target.value })
              }
            >
              <option value="DRAFT">Draft</option>
              <option value="PUBLISHED">Published</option>
            </select>
          </label>

          <label className="admin-editorial-checkbox">
            <input
              type="checkbox"
              checked={form.is_featured}
              onChange={(e) =>
                setForm({
                  ...form,
                  is_featured: e.target.checked,
                })
              }
            />
            Feature this article
          </label>

          <button type="submit">Save article</button>
        </form>
      </section>

      <section className="admin-editorial-panel">
        <h2>Existing articles</h2>

        {loading ? (
          <p>Loading...</p>
        ) : posts.length === 0 ? (
          <p>No articles created yet.</p>
        ) : (
          <div className="admin-editorial-list">
            {posts.map((post) => (
              <article key={post.id}>
                <div>
                  <h3>{post.title}</h3>
                  <p>{post.status}</p>
                </div>
                <span>{post.category_details?.name}</span>
              </article>
            ))}
          </div>
        )}
      </section>
    </main>
  );
}

export default AdminEditorialPage;