import axios from 'axios';
import type { User, UserRole, UserStatus, ListUsersResponse } from '@/types/user';

export const listUsers = (params: { page: number; keyword?: string; status?: UserStatus }) =>
  axios.get<ListUsersResponse>('/api/users', { params });

export const getUser = (id: string) => axios.get<User>(`/api/users/${id}`);

export const createUser = (body: { name: string; email: string; role: UserRole }) =>
  axios.post<User>('/api/users', body);

export const deleteUser = (id: string) => axios.delete(`/api/users/${id}`);
