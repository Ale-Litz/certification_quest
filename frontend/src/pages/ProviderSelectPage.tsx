import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { api } from "../api/client";
import type { Provider } from "../types";

export default function ProviderSelectPage() {
  const navigate = useNavigate();
  const [providers, setProviders] = useState<Provider[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    api
      .listProviders()
      .then(setProviders)
      .catch((err) => setError(err instanceof Error ? err.message : "Falha ao carregar provedores."))
      .finally(() => setLoading(false));
  }, []);

  return (
    <main>
      <h1>Escolha um provedor</h1>
      <p>Selecione a empresa cuja certificação você quer estudar.</p>

      {loading && <p>Carregando...</p>}
      {error && <p className="error-text">{error}</p>}

      {!loading && providers.length === 0 && !error && (
        <p>
          Nenhum provedor cadastrado ainda. Cadastre provedores e certificações antes de iniciar uma
          sessão de estudo.
        </p>
      )}

      {providers.map((provider) => (
        <div key={provider.id} className="list-row">
          <span>{provider.name}</span>
          <button onClick={() => navigate(`/providers/${provider.id}/certifications`)}>
            Ver certificações
          </button>
        </div>
      ))}
    </main>
  );
}
