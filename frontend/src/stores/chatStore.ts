import { create } from 'zustand';
import type { Conversation, Message } from '../types';
import { chatService } from '../services/chat';

interface ChatState {
  conversations: Conversation[];
  currentConversation: Conversation | null;
  messages: Message[];
  isLoading: boolean;
  isStreaming: boolean;
  streamingContent: string;
  error: string | null;
  fetchConversations: () => Promise<void>;
  fetchConversation: (id: string) => Promise<void>;
  createConversation: (agentId: string, title?: string) => Promise<Conversation>;
  deleteConversation: (id: string) => Promise<void>;
  sendMessage: (message: string, token: string) => Promise<void>;
  clearCurrentConversation: () => void;
  clearError: () => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  conversations: [],
  currentConversation: null,
  messages: [],
  isLoading: false,
  isStreaming: false,
  streamingContent: '',
  error: null,

  fetchConversations: async () => {
    set({ isLoading: true, error: null });
    try {
      const conversations = await chatService.getConversations();
      set({ conversations, isLoading: false });
    } catch (err) {
      const error = err as { message?: string };
      set({ error: error.message || 'Failed to fetch conversations', isLoading: false });
    }
  },

  fetchConversation: async (id: string) => {
    set({ isLoading: true, error: null });
    try {
      const conversation = await chatService.getConversation(id);
      set({
        currentConversation: conversation,
        messages: conversation.messages || [],
        isLoading: false,
      });
    } catch (err) {
      const error = err as { message?: string };
      set({ error: error.message || 'Failed to fetch conversation', isLoading: false });
    }
  },

  createConversation: async (agentId: string, title?: string) => {
    set({ isLoading: true, error: null });
    try {
      const conversation = await chatService.createConversation({ agent_id: agentId, title });
      set((state) => ({
        conversations: [conversation, ...state.conversations],
        currentConversation: conversation,
        messages: [],
        isLoading: false,
      }));
      return conversation;
    } catch (err) {
      const error = err as { message?: string };
      set({ error: error.message || 'Failed to create conversation', isLoading: false });
      throw err;
    }
  },

  deleteConversation: async (id: string) => {
    try {
      await chatService.deleteConversation(id);
      set((state) => ({
        conversations: state.conversations.filter((c) => c.id !== id),
        currentConversation:
          state.currentConversation?.id === id ? null : state.currentConversation,
        messages: state.currentConversation?.id === id ? [] : state.messages,
      }));
    } catch (err) {
      const error = err as { message?: string };
      set({ error: error.message || 'Failed to delete conversation' });
      throw err;
    }
  },

  sendMessage: async (message: string, token: string) => {
    const { currentConversation, messages } = get();
    if (!currentConversation) return;

    const userMessage: Message = {
      id: `temp-${Date.now()}`,
      conversation_id: currentConversation.id,
      role: 'user',
      content: message,
      created_at: new Date().toISOString(),
    };

    set({
      messages: [...messages, userMessage],
      isStreaming: true,
      streamingContent: '',
    });

    try {
      let assistantContent = '';
      for await (const chunk of chatService.streamChat(
        currentConversation.id,
        message,
        token
      )) {
        assistantContent += chunk;
        set({ streamingContent: assistantContent });
      }

      const assistantMessage: Message = {
        id: `temp-assistant-${Date.now()}`,
        conversation_id: currentConversation.id,
        role: 'assistant',
        content: assistantContent,
        created_at: new Date().toISOString(),
      };

      set((state) => ({
        messages: [...state.messages.slice(0, -1), userMessage, assistantMessage],
        isStreaming: false,
        streamingContent: '',
      }));
    } catch (err) {
      const error = err as { message?: string };
      set({
        isStreaming: false,
        streamingContent: '',
        error: error.message || 'Failed to send message',
      });
    }
  },

  clearCurrentConversation: () => {
    set({ currentConversation: null, messages: [] });
  },

  clearError: () => set({ error: null }),
}));
