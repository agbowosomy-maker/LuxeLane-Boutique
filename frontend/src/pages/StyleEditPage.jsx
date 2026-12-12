import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import editorialService from "../services/editorialService";
import "../styles/style-edit.css";

function StyleEditPage() {
  const [posts, setPosts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedCategory, setSelectedCategory] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadContent() {
      try {
        const [postData, categoryData] = await Promise.all([
          editorialService.getPosts(),
          editorialService.getCategories(),
        ]);

        setPosts(postData.results || postData);
        setCategories(categoryData.results || categoryData);
      } catch {
        setError("Unable to load The Style Edit.");
      } finally {
        setLoading(false);
      }
    }

    loadContent();
  }, []);

  async function filterCategory(slug) {
    setSelectedCategory(slug);
    setLoading(true);

    try {
      const data = await editorialService.getPosts(
        slug ? { category: slug } : {}
      );

      setPosts(data.results || data);
      setError("");
    } catch {
      setError("Unable to filter articles.");
    } finally {
      setLoading(false);
    }
  }

  const featured = posts.find((post) => post.is_featured);
  const articles = posts.filter(
    (post) => post.id !== featured?.id
  );

  return (
    <main className="style-edit-page">
      <section className="style-edit-hero">
        <span>FASHION · BEAUTY · CULTURE</span>
        <h1>The Style Edit</h1>
        <p>
          Inspiration, ideas and thoughtful guides for
          expressing your own sense of style.
        </p>
      </section>

      <section className="style-edit-content">
        <div className="style-edit-intro">
          <span>THE LUXELANE JOURNAL</span>
          <h2>Stories worth discovering.</h2>
        </div>

        <div className="style-edit-categories">
          <button
            className={!selectedCategory ? "active" : ""}
            onClick={() => filterCategory("")}
          >
            All stories
          </button>

          {categories.map((category) => (
            <button
              key={category.id}
              className={
                selectedCategory === category.slug
                  ? "active"
                  : ""
              }
              onClick={() => filterCategory(category.slug)}
            >
              {category.name}
            </button>
          ))}
        </div>

        {error && <p className="style-edit-error">{error}</p>}

        {loading ? (
          <p className="style-edit-message">Loading stories...</p>
        ) : posts.length === 0 ? (
          <p className="style-edit-message">
            No published stories are available yet.
          </p>
        ) : (
          <>
            {featured && (
              <article className="style-edit-featured">
                <Link to={`/style-edit/${featured.slug}`}>
                  {featured.cover_image && (
                    <img
                      src={featured.cover_image}
                      alt={featured.title}
                    />
                  )}

                  <div>
                    <span>EDITOR'S PICK</span>
                    <h2>{featured.title}</h2>
                    <p>{featured.excerpt}</p>
                    <span>
                      Read story · {featured.read_time_minutes} min
                    </span>
                  </div>
                </Link>
              </article>
            )}

            <div className="style-edit-grid">
              {articles.map((post) => (
                <article
                  className="style-edit-card"
                  key={post.id}
                >
                  <Link to={`/style-edit/${post.slug}`}>
                    {post.cover_image ? (
                      <img
                        src={post.cover_image}
                        alt={post.title}
                        loading="lazy"
                      />
                    ) : (
                      <div className="style-edit-image-placeholder">
                        LUXELANE
                      </div>
                    )}

                    <div className="style-edit-card-content">
                      <span>{post.category_details?.name}</span>
                      <h2>{post.title}</h2>
                      <p>{post.excerpt}</p>
                      <small>
                        {post.read_time_minutes} min read
                      </small>
                    </div>
                  </Link>
                </article>
              ))}
            </div>
          </>
        )}
      </section>
    </main>
  );
}

export default StyleEditPage;