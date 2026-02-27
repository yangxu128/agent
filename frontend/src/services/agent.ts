import api from './api';
import type { Agent, AgentCreate, AgentUpdate } from '../types';

export const agentService = {
  async getAgents(): Promise<Agent[]> {
    const response = await api.get<Agent[]>('/agents');
    return response.data;
  },

  async getAgent(id: string): Promise<Agent> {
    const response = await api.get<Agent>(`/agents/${id}`);
    return response.data;
  },

  async createAgent(data: AgentCreate): Promise<Agent> {
    const response = await api.post<Agent>('/agents', data);
    return response.data;
  },

  async updateAgent(id: string, data: AgentUpdate): Promise<Agent> {
    const response = await api.put<Agent>(`/agents/${id}`, data);
    return response.data;
  },

  async deleteAgent(id: string): Promise<void> {
    await api.delete(`/agents/${id}`);
  },
};
