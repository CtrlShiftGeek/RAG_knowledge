export interface User {
  id: string;
  email: string;
  full_name?: string;
  role: 'admin' | 'engineer' | 'viewer';
  is_active: boolean;
  created_at: string;
}

export interface AuthResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
}

export interface Document {
  id: string;
  title: string;
  file_type?: string;
  file_size?: number;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  error_message?: string;
  uploaded_by?: string;
  created_at: string;
  updated_at: string;
  metadata?: Record<string, unknown>;
}

export interface DocumentChunk {
  id: string;
  document_id: string;
  chunk_index: number;
  content: string;
  page_number?: number;
}

export interface SourceDocument {
  id: string;
  title: string;
  chunk_index: number;
  content: string;
  page_number?: number;
  score: number;
}

export interface ChatMessage {
  id: string;
  conversation_id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  created_at: string;
  metadata?: {
    sources?: SourceDocument[];
    retrieval_latency_ms?: number;
    total_latency_ms?: number;
    tokens_used?: number;
  };
}

export interface Conversation {
  id: string;
  user_id: string;
  title?: string;
  created_at: string;
  updated_at: string;
  message_count?: number;
}

export interface Feedback {
  id: string;
  message_id: string;
  user_id: string;
  feedback_type?: 'thumbs_up' | 'thumbs_down';
  score?: number;
  comment?: string;
  created_at: string;
}

export interface AnalyticsOverview {
  total_queries: number;
  total_users: number;
  total_documents: number;
  avg_latency_ms: number;
  avg_tokens_used: number;
  success_rate: number;
  avg_retrieval_latency_ms: number;
}

export interface UsageTrendPoint {
  date: string;
  queries: number;
  unique_users: number;
  avg_latency: number;
}

export interface TopicStats {
  topic: string;
  count: number;
  percentage: number;
}

export interface QueryLog {
  id: string;
  user_email: string;
  query: string;
  response?: string;
  latency_ms: number;
  tokens_used?: number;
  sources?: unknown[];
  created_at: string;
}