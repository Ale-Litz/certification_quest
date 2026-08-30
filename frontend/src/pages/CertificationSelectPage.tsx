import { useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { api } from "../api/client";
import type { Certification } from "../types";

export default function CertificationSelectPage() {
  const { providerId } = useParams();
  const navigate = useNavigate();
  const [certifications, setCertifications] = useState<Certification[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!providerId) return;
    api
      .listCertifications(Number(providerId))
      .then(setCertifications)
      .catch((err) => setError(err instanceof Error ? err.message : "Falha ao carregar certificações."))
      .finally(() => setLoading(false));
  }, [providerId]);

  async function handleSelect(certification: Certification) {
    try {
      await api.selectCertification(certification.id);
      navigate(`/study/${certification.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Não foi possível selecionar a certificação.");
    }
  }

  return (
    <main>
      <h1>Escolha uma certificação</h1>
      <p>Sua próxima sessão de estudo será personalizada com base no seu histórico nesta certificação.</p>

      {loading && <p>Carregando...</p>}
      {error && <p className="error-text">{error}</p>}

      {certifications.map((certification) => (
        <div key={certification.id} className="list-row">
          <span>
            {certification.name} <span style={{ color: "var(--color-ink-muted)" }}>({certification.code})</span>
          </span>
          <button onClick={() => handleSelect(certification)}>Iniciar sessão</button>
        </div>
      ))}
    </main>
  );
}
