export enum UserRole {
  ADMIN = 'admin',
  MANAGER = 'manager',
  USER = 'user',
}

export type UserStatus = 'active' | 'inactive' | 'suspended';

export type User = {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  status: UserStatus;
};

export type ListUsersResponse = {
  items: User[];
  total: number;
  page: number;
};
