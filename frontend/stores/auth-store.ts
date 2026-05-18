import { create } from 'zustand';
import { authApi } from '@/lib/api';
import { setAuth, clearAuth, getCurrentUser, isAuthenticated } from '@/lib/auth';
import type { User, AuthResponse } from '@/types';

interface AuthState {
  user: User | null;
  isLoading: boolean;
  error: string | null;
  initialized: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string, fullName?: string, role?: string) => Promise<void>;
  logout: () => void;
  checkAuth: () => void;
  clearError: () => void;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  isLoading: false,
  error: null,
  initialized: false,

  login: async (email: string, password: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authApi.login({ email, password });
      setAuth(response.data);
      set({ user: response.data.user, isLoading: false });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Login failed';
      set({ error: message, isLoading: false });
      throw error;
    }
  },

  register: async (email: string, password: string, fullName?: string, role?: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await authApi.register({ email, password, full_name: fullName, role });
      setAuth(response.data);
      set({ user: response.data.user, isLoading: false });
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : 'Registration failed';
      set({ error: message, isLoading: false });
      throw error;
    }
  },

  logout: () => {
    clearAuth();
    set({ user: null, error: null });
  },

  checkAuth: () => {
    if (isAuthenticated()) {
      const user = getCurrentUser();
      set({ user, initialized: true });
    } else {
      set({ user: null, initialized: true });
    }
  },

  clearError: () => {
    set({ error: null });
  },
}));