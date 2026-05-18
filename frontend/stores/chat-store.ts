import { create } from 'zustand';
import { chatApi } from '@/lib/api';
import type { Conversation, ChatMessage, SourceDocument } from '@/types';

interface ChatState {
  conversations: Conversation[];
  currentConversation: Conversation | null;
  messages: ChatMessage[];
  isLoading: boolean;
  isSending: boolean;
  isStreaming: boolean;
  streamingContent: string;
  error: string | null;
  loadConversations: () => Promise<void>;
  createConversation: (title?: string) => Promise<Conversation>;
  selectConversation: (id: string) => Promise<void>;
  deleteConversation: (id: string) => Promise<void>;
  sendMessage: (content: string) => Promise<void>;
  streamMessage: (content: string) => Promise<void>;
  clearStreaming: () => void;
  clearError: () => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  conversations: [],
  currentConversation: null,
  messages: [],
  isLoading: false,
  isSending: false,
  isStreaming: false,
  streamingContent: '',
  error: null,

  loadConversations: async () => {
    set({ isLoading: true });
    try {
      const response = await chatApi.listConversations();
      set({ conversations: response.data.conversations, isLoading: false });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to load conversations';
      set({ error: message, isLoading: false });
    }
  },

  createConversation: async (title?: string) => {
    const response = await chatApi.createConversation({ title });
    const { conversations } = get();
    set({ conversations: [response.data, ...conversations] });
    return response.data;
  },

  selectConversation: async (id: string) => {
    set({ isLoading: true });
    try {
      const response = await chatApi.getConversation(id);
      set({
        currentConversation: response.data.conversation,
        messages: response.data.messages,
        isLoading: false,
      });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to load conversation';
      set({ error: message, isLoading: false });
    }
  },

  deleteConversation: async (id: string) => {
    await chatApi.deleteConversation(id);
    const { conversations, currentConversation } = get();
    set({
      conversations: conversations.filter((c) => c.id !== id),
      currentConversation: currentConversation?.id === id ? null : currentConversation,
      messages: currentConversation?.id === id ? [] : get().messages,
    });
  },

  sendMessage: async (content: string) => {
    const { currentConversation, messages } = get();
    set({ isSending: true });

    try {
      const response = await chatApi.send({
        message: content,
        conversation_id: currentConversation?.id,
      });

      const newUserMessage: ChatMessage = {
        id: response.data.message_id,
        conversation_id: response.data.conversation_id,
        role: 'user',
        content,
        created_at: new Date().toISOString(),
      };

      const newAssistantMessage: ChatMessage = {
        id: response.data.message_id,
        conversation_id: response.data.conversation_id,
        role: 'assistant',
        content: response.data.response,
        created_at: response.data.created_at,
        metadata: {
          sources: response.data.sources,
          retrieval_latency_ms: response.data.retrieval_latency_ms,
          total_latency_ms: response.data.total_latency_ms,
          tokens_used: response.data.tokens_used,
        },
      };

      if (!get().currentConversation) {
        const conv = await chatApi.getConversation(response.data.conversation_id);
        set({ currentConversation: conv.data.conversation });
        await get().loadConversations();
      }

      set({
        messages: [...messages, newUserMessage, newAssistantMessage],
        isSending: false,
      });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to send message';
      set({ error: message, isSending: false });
    }
  },

  streamMessage: async (content: string) => {
    const { currentConversation } = get();
    set({ isStreaming: true, streamingContent: '' });

    try {
      const response = await fetch(
        `${process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'}/api/v1/chat/stream`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${localStorage.getItem('access_token')}`,
          },
          body: JSON.stringify({
            message: content,
            conversation_id: currentConversation?.id,
          }),
        }
      );

      const reader = response.body?.getReader();
      const decoder = new TextDecoder();
      let buffer = '';

      if (!reader) throw new Error('No reader available');

      while (true) {
        const { done, value } = await reader.read();
        if (done) break;

        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop() || '';

        for (const line of lines) {
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6));
              if (data.token) {
                set({ streamingContent: get().streamingContent + data.token });
              } else if (data.done) {
                const { messages } = get();
                const newUserMessage: ChatMessage = {
                  id: `temp-${Date.now()}-user`,
                  conversation_id: currentConversation?.id || '',
                  role: 'user',
                  content,
                  created_at: new Date().toISOString(),
                };

                const newAssistantMessage: ChatMessage = {
                  id: `temp-${Date.now()}-assistant`,
                  conversation_id: currentConversation?.id || '',
                  role: 'assistant',
                  content: get().streamingContent,
                  created_at: new Date().toISOString(),
                };

                set({
                  messages: [...messages, newUserMessage, newAssistantMessage],
                  isStreaming: false,
                });

                if (data.conversation_id && !get().currentConversation) {
                  const conv = await chatApi.getConversation(data.conversation_id);
                  set({ currentConversation: conv.data.conversation });
                  await get().loadConversations();
                }
              }
            } catch {
              // Skip invalid JSON
            }
          }
        }
      }
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to stream message';
      set({ error: message, isStreaming: false });
    }
  },

  clearStreaming: () => {
    set({ streamingContent: '', isStreaming: false });
  },

  clearError: () => {
    set({ error: null });
  },
}));