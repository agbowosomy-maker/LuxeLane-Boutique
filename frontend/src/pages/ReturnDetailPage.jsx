import { useParams } from "react-router-dom";

export default function ReturnDetailPage() {
  const { id } = useParams();

  return (
    <main>
      <h1>Return Details</h1>
      <p>Return ID: {id}</p>
    </main>
  );
}