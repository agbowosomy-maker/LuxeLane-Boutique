import { Link } from "react-router-dom";
import { ArrowLeft, Search } from "lucide-react";
import Button from "../../components/common/Button";
import Container from "../../components/common/Container";
import "../../styles/not-found.css";

function NotFound() {
  return (
    <Container>
      <section className="not-found">
        <span className="not-found__code">404</span>

        <h1>This page could not be found</h1>

        <p>
          The page you are looking for may have moved,
          or the address may be incorrect.
        </p>

        <div className="not-found__actions">
          <Button onClick={() => window.history.back()} variant="outline">
            <ArrowLeft size={16} />
            Go Back
          </Button>

          <Button onClick={() => window.location.assign("/")}>
            <Search size={16} />
            Return Home
          </Button>
        </div>

        <Link to="/" className="not-found__home-link">
          Continue exploring LuxeLane
        </Link>
      </section>
    </Container>
  );
}

export default NotFound;