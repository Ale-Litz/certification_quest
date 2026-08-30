import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { api } from "../api/client";
import type { AnswerResult, Question } from "../types";

export default function StudySessionPage() {
  const { certificationId } = useParams();
  const [questions, setQuestions] = useState<Question[]>([]);
  const [index, setIndex] = useState(0);
  const [selectedOption, setSelectedOption] = useState<number | null>(null);
  const [result, setResult] = useState<AnswerResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!certificationId) return;
    api
      .generateSession(Number(certificationId), 10)
      .then((session) => setQuestions(session.questions))
      .catch((err) => setError(err instanceof Error ? err.message : "Falha ao gerar sessão."))
      .finally(() => setLoading(false));
  }, [certificationId]);

  const current = questions[index];

  async function handleAnswer(optionId: number) {
    if (!current || result) return;
    setSelectedOption(optionId);
    try {
      const response = await api.submitAnswer(current.id, optionId);
      setResult(response);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Falha ao registrar resposta.");
    }
  }

  function handleNext() {
    setResult(null);
    setSelectedOption(null);
    setIndex((i) => i + 1);
  }

  if (loading) {
    return (
      <main>
        <p>Preparando sua sessão...</p>
      </main>
    );
  }

  if (error) {
    return (
      <main>
        <p className="error-text">{error}</p>
      </main>
    );
  }

  if (questions.length === 0) {
    return (
      <main>
        <h1>Nada para estudar ainda</h1>
        <p>Esta certificação ainda não tem perguntas cadastradas.</p>
      </main>
    );
  }

  if (index >= questions.length) {
    return (
      <main>
        <h1>Sessão concluída</h1>
        <p>Você respondeu {questions.length} perguntas. O histórico já foi atualizado.</p>
        <Link className="btn" to={`/performance/${certificationId}`}>
          Ver desempenho
        </Link>
      </main>
    );
  }

  return (
    <main>
      <div className="session-progress">
        <span>
          {index + 1} de {questions.length}
        </span>
        <div className="progress-track">
          <div className="progress-fill" style={{ width: `${((index + 1) / questions.length) * 100}%` }} />
        </div>
      </div>

      <div className="question-topic">Tema #{current.topic_id}</div>
      <h2 className="question-statement">{current.statement}</h2>

      {current.options.map((option) => {
        let className = "option-row";
        if (result && selectedOption === option.id) {
          className += result.is_correct ? " correct" : " incorrect";
        } else if (result && option.id === result.correct_option_id) {
          className += " correct";
        }
        return (
          <button
            key={option.id}
            className={className}
            disabled={Boolean(result)}
            onClick={() => handleAnswer(option.id)}
          >
            {option.text}
          </button>
        );
      })}

      {result && (
        <div className="feedback-explanation">
          <p>
            <strong>{result.is_correct ? "Resposta correta." : "Resposta incorreta."}</strong>
          </p>
          {result.explanation && <p>{result.explanation}</p>}
          <button className="btn" onClick={handleNext}>
            {index + 1 < questions.length ? "Próxima pergunta" : "Ver resultado"}
          </button>
        </div>
      )}
    </main>
  );
}
