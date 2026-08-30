"""Serviço de priorização e seleção de perguntas.

Regra central do CLAUDE.md: a seleção NÃO é puramente aleatória. Cada
pergunta recebe uma pontuação de prioridade combinando vários sinais do
histórico do usuário, e a seleção final usa amostragem ponderada por essa
pontuação (perguntas de maior prioridade têm mais chance de aparecer, mas
perguntas de baixa prioridade continuam podendo aparecer — nada some
permanentemente).

Sinais que AUMENTAM a prioridade:
- Errou recentemente.
- Erra com frequência (baixa acurácia na pergunta).
- Tema com desempenho baixo.
- Muito tempo sem revisar / revisão vencida (spaced repetition).
- Nunca respondida (prioridade alta para novidade, mas moderada).

Sinais que DIMINUEM a prioridade (sem jamais chegar a zero):
- Acertou recentemente.
- Acertou várias vezes seguidas.
- Tema com desempenho consistente/alto.
"""
import math
import random
from datetime import datetime

from app.domain.entities.performance import QuestionPerformance, TopicPerformance
from app.domain.entities.question import Question
from app.domain.entities.review import ReviewInfo
from app.domain.services.spaced_repetition_service import SpacedRepetitionService

# Prioridade mínima que uma pergunta sempre mantém, mesmo dominada,
# para garantir que ela eventualmente volte a aparecer (retenção).
MIN_PRIORITY = 0.05


class QuestionSelectionService:
    @staticmethod
    def compute_priority_score(
        question: Question,
        question_performance: QuestionPerformance,
        topic_performance: TopicPerformance,
        review_info: ReviewInfo,
        now: datetime | None = None,
    ) -> float:
        now = now or datetime.utcnow()

        # 1) Nunca respondida: prioridade alta, mas não a máxima absoluta
        #    (perguntas atrasadas na revisão podem ser mais urgentes).
        if question_performance.times_answered == 0:
            base_score = 0.8
        else:
            # 2) Quanto menor a acurácia da pergunta, maior a prioridade.
            error_rate = 1 - question_performance.accuracy
            base_score = 0.3 + 0.6 * error_rate

            # 3) Erro recente pesa mais que erro antigo.
            last_answer_correct = question_performance.times_incorrect == 0
            if not last_answer_correct:
                base_score += 0.15

        # 4) Desempenho do tema: tema fraco aumenta a prioridade de todas
        #    as perguntas daquele tema.
        topic_error_rate = 1 - topic_performance.accuracy if topic_performance.times_answered > 0 else 0.5
        base_score += 0.25 * topic_error_rate

        # 5) Revisão espaçada: perguntas atrasadas para revisão sobem de
        #    prioridade proporcionalmente ao atraso.
        if SpacedRepetitionService.is_due_for_review(review_info, now):
            if review_info.next_review_at is not None:
                days_overdue = max(0.0, (now - review_info.next_review_at).total_seconds() / 86400)
                base_score += min(0.4, 0.05 * days_overdue)
            else:
                base_score += 0.1
        else:
            # Ainda não está no ponto de revisão -> reduz bastante a
            # prioridade (mas não zera).
            base_score *= 0.4

        return max(MIN_PRIORITY, min(base_score, 2.0))

    @classmethod
    def select_questions(
        cls,
        candidates: list[Question],
        performances: dict[int, QuestionPerformance],
        topic_performances: dict[int, TopicPerformance],
        review_infos: dict[int, ReviewInfo],
        count: int,
        now: datetime | None = None,
        rng: random.Random | None = None,
    ) -> list[Question]:
        """Seleciona `count` perguntas priorizando pelo histórico, mas
        distribuindo entre os temas disponíveis (para não repetir sempre o
        mesmo assunto) e usando amostragem ponderada (não determinística)
        para dar variedade entre sessões.
        """
        rng = rng or random.Random()
        now = now or datetime.utcnow()

        if not candidates:
            return []

        scored: list[tuple[Question, float]] = []
        for question in candidates:
            qp = performances.get(question.id) or QuestionPerformance(
                user_id=0, question_id=question.id, times_answered=0,
                times_correct=0, times_incorrect=0, last_answered_at=None,
            )
            tp = topic_performances.get(question.topic_id) or TopicPerformance(
                user_id=0, topic_id=question.topic_id, times_answered=0, times_correct=0,
            )
            ri = review_infos.get(question.id) or ReviewInfo.initial(user_id=0, question_id=question.id)
            score = cls.compute_priority_score(question, qp, tp, ri, now)
            scored.append((question, score))

        # Distribuição por tema: agrupa candidatos por tema para garantir
        # que múltiplos temas apareçam na sessão, proporcionalmente à
        # prioridade média de cada tema.
        by_topic: dict[int, list[tuple[Question, float]]] = {}
        for question, score in scored:
            by_topic.setdefault(question.topic_id, []).append((question, score))

        topic_weight = {
            topic_id: sum(s for _, s in items) for topic_id, items in by_topic.items()
        }
        total_weight = sum(topic_weight.values()) or 1.0

        selected: list[Question] = []
        remaining = {tid: list(items) for tid, items in by_topic.items()}

        # Aloca cotas por tema proporcionalmente ao peso, com mínimo de 1
        # quando possível, depois preenche o restante por amostragem
        # ponderada global entre o que sobrou.
        quotas: dict[int, int] = {}
        for tid, weight in topic_weight.items():
            quotas[tid] = max(1, math.floor(count * (weight / total_weight)))

        for tid, quota in quotas.items():
            pool = remaining[tid]
            for _ in range(min(quota, len(pool))):
                if len(selected) >= count:
                    break
                picked = cls._weighted_pick(pool, rng)
                selected.append(picked[0])
                pool.remove(picked)

        # Preenche vagas remanescentes com amostragem ponderada global.
        leftover = [item for items in remaining.values() for item in items]
        while len(selected) < count and leftover:
            picked = cls._weighted_pick(leftover, rng)
            selected.append(picked[0])
            leftover.remove(picked)

        return selected[:count]

    @staticmethod
    def _weighted_pick(
        items: list[tuple[Question, float]], rng: random.Random
    ) -> tuple[Question, float]:
        total = sum(score for _, score in items)
        if total <= 0:
            return rng.choice(items)
        threshold = rng.uniform(0, total)
        cumulative = 0.0
        for item in items:
            cumulative += item[1]
            if cumulative >= threshold:
                return item
        return items[-1]
