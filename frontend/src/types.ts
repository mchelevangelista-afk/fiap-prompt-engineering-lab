// Contrato da API entre o front e o backend. Não altere os nomes dos campos.

export type Intent = 'pedido' | 'politica' | 'ambos' | 'recusa' | 'outros' | 'desconhecida';

export interface ChatRequest {
  session_id: string;
  message: string; // 1 a 2000 caracteres
}

export interface Fonte {
  doc: string; // ex.: "quantum_returns.md"
  secao: string; // ex.: "3.1"
  score: number; // 0 a 1
}

export interface ChatResponse {
  answer: string;
  sources: Fonte[];
  needs_human: boolean;
  intent: Intent;
}

export interface HealthResponse {
  status: string;
}

export const MENSAGEM_MIN = 1;
export const MENSAGEM_MAX = 2000;
