import { AlertCircle, CheckCircle2, Info } from "lucide-react";
import "../../styles/status-message.css";

const icons = {
  error: AlertCircle,
  success: CheckCircle2,
  info: Info,
};

function StatusMessage({
  type = "info",
  title,
  message,
  action,
}) {
  const Icon = icons[type] || Info;

  return (
    <div
      className={`status-message status-message--${type}`}
      role={type === "error" ? "alert" : "status"}
    >
      <Icon size={22} className="status-message__icon" />

      <div className="status-message__content">
        {title && <h3>{title}</h3>}
        <p>{message}</p>

        {action && (
          <div className="status-message__action">
            {action}
          </div>
        )}
      </div>
    </div>
  );
}

export default StatusMessage;