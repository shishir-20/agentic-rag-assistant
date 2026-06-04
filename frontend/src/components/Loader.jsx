import { RiRobot2Fill } from "react-icons/ri";
import "../styles/loader.css";

export default function Loader() {
  return (
    <div className="loader-row">
      <div className="loader-avatar">
        <RiRobot2Fill />
      </div>
      <div className="loader-bubble">
        <span className="loader-label">Thinking</span>
        <div className="loader-dots">
          <span className="loader-dot" />
          <span className="loader-dot" />
          <span className="loader-dot" />
        </div>
      </div>
    </div>
  );
}