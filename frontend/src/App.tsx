import { BrowserRouter, Route, Routes } from "react-router-dom";
import AppShell from "./components/AppShell";
import RequireAuth from "./components/RequireAuth";
import CertificationSelectPage from "./pages/CertificationSelectPage";
import LoginPage from "./pages/LoginPage";
import PerformancePage from "./pages/PerformancePage";
import ProviderSelectPage from "./pages/ProviderSelectPage";
import StudySessionPage from "./pages/StudySessionPage";

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<LoginPage />} />

        <Route element={<RequireAuth />}>
          <Route element={<AppShell />}>
            <Route path="/providers" element={<ProviderSelectPage />} />
            <Route path="/providers/:providerId/certifications" element={<CertificationSelectPage />} />
            <Route path="/study/:certificationId" element={<StudySessionPage />} />
            <Route path="/performance/:certificationId" element={<PerformancePage />} />
            <Route path="/" element={<ProviderSelectPage />} />
          </Route>
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
