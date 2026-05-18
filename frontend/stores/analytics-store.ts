import { create } from 'zustand';
import { analyticsApi } from '@/lib/api';
import type { AnalyticsOverview, UsageTrendPoint, TopicStats, QueryLog } from '@/types';

interface AnalyticsState {
  overview: AnalyticsOverview | null;
  usageTrends: UsageTrendPoint[];
  topTopics: TopicStats[];
  queryLogs: QueryLog[];
  isLoading: boolean;
  error: string | null;
  loadOverview: () => Promise<void>;
  loadUsageTrends: (days?: number) => Promise<void>;
  loadTopTopics: (limit?: number) => Promise<void>;
  loadQueryLogs: (page?: number, pageSize?: number) => Promise<void>;
  clearError: () => void;
}

export const useAnalyticsStore = create<AnalyticsState>((set) => ({
  overview: null,
  usageTrends: [],
  topTopics: [],
  queryLogs: [],
  isLoading: false,
  error: null,

  loadOverview: async () => {
    set({ isLoading: true });
    try {
      const response = await analyticsApi.getOverview();
      set({ overview: response.data, isLoading: false });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to load overview';
      set({ error: message, isLoading: false });
    }
  },

  loadUsageTrends: async (days = 30) => {
    set({ isLoading: true });
    try {
      const response = await analyticsApi.getUsageTrend(days);
      set({ usageTrends: response.data.trends, isLoading: false });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to load usage trends';
      set({ error: message, isLoading: false });
    }
  },

  loadTopTopics: async (limit = 10) => {
    set({ isLoading: true });
    try {
      const response = await analyticsApi.getTopicStats();
      set({ topTopics: response.data.topics, isLoading: false });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to load top topics';
      set({ error: message, isLoading: false });
    }
  },

  loadQueryLogs: async (page = 1, pageSize = 50) => {
    set({ isLoading: true });
    try {
      const response = await analyticsApi.getQueryLog(page, pageSize);
      set({ queryLogs: response.data.logs, isLoading: false });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Failed to load query logs';
      set({ error: message, isLoading: false });
    }
  },

  clearError: () => {
    set({ error: null });
  },
}));