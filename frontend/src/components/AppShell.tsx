import { Link, Outlet, useNavigate } from "react-router-dom";
import { clearToken } from "../api/client";

export default function AppShell() {
  const navigate = useNavigate();

  function handleLogout() {
    clearToken();
    navigate("/login");
  }

  return (
    <div className="app-shell">
      <header className="top-bar">
        <Link to="/providers" className="brand" style={{ textDecoration: "none" }}>
          Trilha
        </Link>
        <nav>
          <Link to="/providers">Provedores</Link>
          <button
            onClick={handleLogout}
            style={{ background: "none", border: "none", cursor: "pointer", color: "inherit", font: "inherit" }}
          >
            Sair
          </button>
        </nav>
      </header>
      <Outlet />
    </div>
  );
}
