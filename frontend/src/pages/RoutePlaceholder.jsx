import Container from "../components/common/Container";

function RoutePlaceholder({ title, description }) {
  return (
    <Container>
      <section style={{ paddingBlock: "100px", textAlign: "center" }}>
        <p className="text-accent">LUXELANE BOUTIQUE</p>
        <h1 style={{ fontSize: "2.5rem", marginTop: "12px" }}>
          {title}
        </h1>
        <p className="text-muted" style={{ marginTop: "12px" }}>
          {description}
        </p>
      </section>
    </Container>
  );
}

export default RoutePlaceholder;