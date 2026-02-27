export interface User {
  id: string;
  username: string;
  email: string;
  role: string;
  is_active: boolean;
  created_at: string;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  email: string;
  password: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export interface Agent {
  id: string;
  name: string;
  description: string | null;
  system_prompt: string;
  avatar: string | null;
  is_preset: boolean;
  creator_id: string | null;
  created_at: string;
}

export interface AgentCreate {
  name: string;
  description?: string;
  system_prompt: string;
  avatar?: string;
}

export interface AgentUpdate {
  name?: string;
  description?: string;
  system_prompt?: string;
  avatar?: string;
}

export interface Conversation {
  id: string;
  title: string | null;
  user_id: string;
  agent_id: string;
  created_at: string;
  updated_at: string;
  messages?: Message[];
}

export interface Message {
  id: string;
  conversation_id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  created_at: string;
}

export interface ConversationCreate {
  title?: string;
  agent_id: string;
}

export interface ChatStreamRequest {
  conversation_id: string;
  message: string;
}

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, unknown>;
}
