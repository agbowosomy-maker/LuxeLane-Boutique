import { useEffect } from "react";
import { testBackendConnection } from "../services/testApi";

import Container from "../components/common/Container";
import Button from "../components/common/Button";
import Loader from "../components/common/Loader";
import SkeletonCard from "../components/common/SkeletonCard";
import StatusMessage from "../components/common/StatusMessage";
import { formatCurrency } from "../utils/formatCurrency";

function DesignSystemTest() {
  useEffect(() => {
    testBackendConnection();
  }, []);

  return (
    <Container>
      <section style={{ paddingBlock: "60px" }}>
        <p className="text-accent">LUXELANE BOUTIQUE</p>

        <h1 style={{ fontSize: "3rem", marginTop: "12px" }}>
          Design System
        </h1>

        <p className="text-muted">
          Testing the reusable components and visual foundation.
        </p>

        <div style={{ display: "flex", flexWrap: "wrap", gap: "12px", marginTop: "30px" }}>
          <Button>Primary Button</Button>
          <Button variant="secondary">Secondary Button</Button>
          <Button variant="outline">Outline Button</Button>
          <Button variant="text">Text Button</Button>
        </div>

        <div style={{ marginTop: "35px" }}>
          <h2>Currency</h2>
          <p>{formatCurrency(85000)}</p>
        </div>

        <div style={{ marginTop: "35px" }}>
          <h2>Loading State</h2>
          <Loader label="Loading products..." />
        </div>

        <div style={{ marginTop: "35px" }}>
          <h2>Skeleton Card</h2>
          <div style={{ maxWidth: "220px" }}>
            <SkeletonCard />
          </div>
        </div>

        <div style={{ display: "grid", gap: "12px", marginTop: "35px" }}>
          <h2>Status Messages</h2>

          <StatusMessage
            type="success"
            title="Success"
            message="Your changes have been saved."
          />

          <StatusMessage
            type="error"
            title="Something went wrong"
            message="We could not complete your request."
          />

          <StatusMessage
            type="info"
            title="Information"
            message="Your order is being processed."
          />
        </div>
      </section>
    </Container>
  );
}

export default DesignSystemTest;