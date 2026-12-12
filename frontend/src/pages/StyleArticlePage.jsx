import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import editorialService from "../services/editorialService";
import "../styles/style-edit-article.css";

function StyleEditArticlePage() {
  const { slug } = useParams();

  const [post, setPost] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    async function loadPost() {
      try {
        const data = await editorialService.getPost(slug);

        if (active) setPost(data);
      } catch {
        if (active) setError("This story could not be found.");
      } finally {
        if (active) setLoading(false);
      }
    }

    loadPost();

    return () => {
      active = false;
    };
  }, [slug]);

  if (loading) {
    return <main className="style-edit-article">Loading...</main>;
  }

  if (error || !post) {
    return (
      <main className="style-edit-article">
        <h1>{error || "Story not found."}</h1>
        <Link to="/style-edit">Back to The Style Edit</Link>
      </main>
    );
  }

  return (
    <main className="style-edit-article">
      <Link to="/style-edit" className="style-edit-back">
        ← Back to The Style Edit
      </Link>

      <header className="style-edit-article-header">
        <span>{post.category_details?.name}</span>
        <h1>{post.title}</h1>
        <p>{post.excerpt}</p>

        <small>
          {post.author_name} · {post.read_time_minutes} min read
        </small>
      </header>

      {post.cover_image && (
        <img
          className="style-edit-article-cover"
          src={post.cover_image}
          alt={post.title}
        />
      )}

      <article className="style-edit-article-content">
        {post.content}
      </article>
    </main>
  );
}

export default StyleEditArticlePage;