import { WifiOff, RefreshCw } from "lucide-react";
import Button from "../../components/common/Button";
import Container from "../../components/common/Container";
import "../../styles/offline.css";

function Offline() {
  function retryConnection() {
    window.location.reload();
  }

  return (
    <Container>
      <section className="offline-page">
        <div className="offline-page__icon">
          <WifiOff size={36} />
        </div>

        <h1>You're currently offline</h1>

        <p>
          It looks like your internet connection is unavailable.
          Please reconnect and try again.
        </p>

        <Button onClick={retryConnection}>
          <RefreshCw size={16} />
          Try Again
        </Button>
      </section>
    </Container>
  );
}

export default Offline;