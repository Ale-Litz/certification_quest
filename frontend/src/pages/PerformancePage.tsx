import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api/client";
import type { CertificationPerformance } from "../types";

export default function PerformancePage() {
  const { certificationId } = useParams();
  const [performance, setPerformance] = useState<CertificationPerformance | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!certificationId) return;
    api
      .getPerformance(Number(certificationId))
      .then(setPerformance)
      .catch((err) => setError(err instanceof Error ? err.message : "Falha ao carregar desempenho."))
      .finally(() => setLoading(false));
  }, [certificationId]);

  if (loading) return <main><p>Carregando desempenho...</p></main>;
  if (error) return <main><p className="error-text">{error}</p></main>;
  if (!performance) return null;

  return (
    <main>
      <h1>Seu desempenho</h1>
      <p>Acurácia geral: {(performance.overall_accuracy * 100).toFixed(0)}%</p>

      {performance.topic_performances.map((topic) => {
        const accuracyPct = topic.accuracy * 100;
        const barColor = accuracyPct >= 70 ? "var(--color-mastery)" : "var(--color-review)";
        return (
          <div className="topic-performance-row" key={topic.topic_id}>
            <div className="topic-performance-header">
              <span>Tema #{topic.topic_id}</span>
              <span>
                {topic.times_correct}/{topic.times_answered} ({accuracyPct.toFixed(0)}%)
              </span>
            </div>
            <div className="topic-bar-track">
              <div
                className="topic-bar-fill"
                style={{ width: `${accuracyPct}%`, background: barColor }}
              />
            </div>
          </div>
        );
      })}

      {performance.topic_performances.length === 0 && (
        <p>Ainda não há respostas registradas para esta certificação.</p>
      )}
    </main>
  );
}
