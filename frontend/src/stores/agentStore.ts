import { create } from 'zustand';
import type { Agent, AgentCreate } from '../types';
import { agentService } from '../services/agent';

interface AgentState {
  agents: Agent[];
  selectedAgent: Agent | null;
  isLoading: boolean;
  error: string | null;
  fetchAgents: () => Promise<void>;
  selectAgent: (agent: Agent | null) => void;
  createAgent: (data: AgentCreate) => Promise<Agent>;
  deleteAgent: (id: string) => Promise<void>;
  clearError: () => void;
}

export const useAgentStore = create<AgentState>((set, get) => ({
  agents: [],
  selectedAgent: null,
  isLoading: false,
  error: null,

  fetchAgents: async () => {
    set({ isLoading: true, error: null });
    try {
      const agents = await agentService.getAgents();
      set({ agents, isLoading: false });
    } catch (err) {
      const error = err as { message?: string };
      set({ error: error.message || 'Failed to fetch agents', isLoading: false });
    }
  },

  selectAgent: (agent: Agent | null) => {
    set({ selectedAgent: agent });
  },

  createAgent: async (data: AgentCreate) => {
    set({ isLoading: true, error: null });
    try {
      const agent = await agentService.createAgent(data);
      set((state) => ({
        agents: [...state.agents, agent],
        isLoading: false,
      }));
      return agent;
    } catch (err) {
      const error = err as { message?: string };
      set({ error: error.message || 'Failed to create agent', isLoading: false });
      throw err;
    }
  },

  deleteAgent: async (id: string) => {
    try {
      await agentService.deleteAgent(id);
      set((state) => ({
        agents: state.agents.filter((a) => a.id !== id),
        selectedAgent: state.selectedAgent?.id === id ? null : state.selectedAgent,
      }));
    } catch (err) {
      const error = err as { message?: string };
      set({ error: error.message || 'Failed to delete agent' });
      throw err;
    }
  },

  clearError: () => set({ error: null }),
}));
