import { useEffect, useState } from "react";
import { RiRobot2Line } from "react-icons/ri";
import { HiOutlineMoon, HiOutlineSun } from "react-icons/hi2";
import { FiMenu, FiX } from "react-icons/fi";
import { TbCircleFilled } from "react-icons/tb";
import { useTheme } from "../context/ThemeContext";
import { checkHealth } from "../services/api";
import "../styles/header.css";

export default function Header({ onToggleSidebar, sidebarOpen }) {
  const { theme, toggle } = useTheme();
  const [online, setOnline] = useState(null); // null=checking, true=ok, false=down

  useEffect(() => {
    let mounted = true;
    const ping = async () => {
      const ok = await checkHealth();
      if (mounted) setOnline(ok);
    };
    ping();
    const interval = setInterval(ping, 15000);
    return () => { mounted = false; clearInterval(interval); };
  }, []);

  return (
    <header className="header">
      <div className="header-left">
        <button className="header-icon-btn" onClick={onToggleSidebar} title="Toggle sidebar">
          {sidebarOpen ? <FiX /> : <FiMenu />}
        </button>
        <div className="header-brand">
          <RiRobot2Line className="header-brand-icon" />
          <span className="header-brand-title">Agentic RAG Assistant</span>
        </div>
      </div>

      <div className="header-actions">
        {/* Backend status indicator */}
        <div className={`header-status ${online === true ? "status-ok" : online === false ? "status-down" : "status-checking"}`}>
          <TbCircleFilled className="status-dot" />
          <span className="status-label">
            {online === null ? "Checking…" : online ? "Backend online" : "Backend offline"}
          </span>
        </div>

        {/* Theme toggle */}
        <button className="header-icon-btn" onClick={toggle} title="Toggle theme">
          {theme === "dark" ? <HiOutlineSun /> : <HiOutlineMoon />}
        </button>
      </div>
    </header>
  );
}