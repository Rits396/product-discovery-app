import api from './api';
import { AuthTokens, LoginCredentials, RegisterData, User } from '../types';

export const authService = {
  async login(credentials: LoginCredentials): Promise<AuthTokens> {
    const response = await api.post<AuthTokens>('/api/auth/login', credentials);
    localStorage.setItem('tokens', JSON.stringify(response.data));
    return response.data;
  },

  async register(data: RegisterData): Promise<AuthTokens> {
    const response = await api.post<AuthTokens>('/api/auth/register', data);
    localStorage.setItem('tokens', JSON.stringify(response.data));
    return response.data;
  },

  async getCurrentUser(): Promise<User> {
    const response = await api.get<User>('/api/auth/me');
    return response.data;
  },

  async updateProfile(data: { name?: string; email?: string }): Promise<User> {
    const response = await api.put<User>('/api/auth/me', data);
    return response.data;
  },

  async updatePassword(currentPassword: string, newPassword: string): Promise<void> {
    await api.put('/api/auth/me/password', {
      current_password: currentPassword,
      new_password: newPassword,
    });
  },

  async refreshTokens(refreshToken: string): Promise<AuthTokens> {
    const response = await api.post<AuthTokens>('/api/auth/refresh', {
      refresh_token: refreshToken,
    });
    localStorage.setItem('tokens', JSON.stringify(response.data));
    return response.data;
  },

  logout(): void {
    localStorage.removeItem('tokens');
  },

  getStoredTokens(): AuthTokens | null {
    const tokens = localStorage.getItem('tokens');
    return tokens ? JSON.parse(tokens) : null;
  },

  isAuthenticated(): boolean {
    return !!this.getStoredTokens();
  },
};

