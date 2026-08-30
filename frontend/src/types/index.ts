export interface Provider {
  id: number;
  name: string;
  slug: string;
}

export interface Certification {
  id: number;
  provider_id: number;
  name: string;
  code: string;
}

export interface Topic {
  id: number;
  certification_id: number;
  name: string;
}

export interface AnswerOption {
  id: number;
  question_id: number;
  text: string;
}

export interface Question {
  id: number;
  certification_id: number;
  topic_id: number;
  statement: string;
  options: AnswerOption[];
  correct_option_id?: number; // não deve vir preenchido antes de responder
  difficulty?: string | null;
  explanation?: string | null;
}

export interface AnswerResult {
  is_correct: boolean;
  correct_option_id: number;
  explanation: string | null;
  next_review_at: string | null;
}

export interface GeneratedSession {
  session_id: number;
  questions: Question[];
}

export interface TopicPerformance {
  user_id: number;
  topic_id: number;
  times_answered: number;
  times_correct: number;
  accuracy: number;
}

export interface CertificationPerformance {
  user_id: number;
  certification_id: number;
  topic_performances: TopicPerformance[];
  overall_accuracy: number;
}
