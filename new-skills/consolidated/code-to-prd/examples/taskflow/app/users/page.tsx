'use client';

import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useRouter } from 'next/navigation';
import { listUsers, createUser, deleteUser } from '@/services/user';
import { STATUS_MAP } from '@/constants/status';
import type { UserRole } from '@/types/user';

type User = {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  status: keyof typeof STATUS_MAP;
};

const PAGE_SIZE = 20;

export default function UserList() {
  const router = useRouter();
  const queryClient = useQueryClient();

  const [keyword, setKeyword] = useState('');
  const [status, setStatus] = useState<keyof typeof STATUS_MAP | ''>('');
  const [page, setPage] = useState(1);
  const [toDelete, setToDelete] = useState<User | null>(null);
  const [showCreate, setShowCreate] = useState(false);

  const { data, isLoading } = useQuery({
    queryKey: ['users', { keyword, status, page }],
    queryFn: () => listUsers({ page, keyword: keyword || undefined, status: status || undefined }),
  });

  const createMutation = useMutation({
    mutationFn: createUser,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
      setShowCreate(false);
    },
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => deleteUser(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['users'] });
      setToDelete(null);
    },
  });

  const users: User[] = data?.data?.items ?? [];
  const canDelete = (u: User) => u.role === 'ADMIN';

  return (
    <div>
      <h1>Users</h1>

      <div className="filter-bar">
        <input
          type="search"
          value={keyword}
          onChange={(e) => { setKeyword(e.target.value); setPage(1); }}
          placeholder="Search by name or email"
        />
        <select value={status} onChange={(e) => { setStatus(e.target.value as typeof status); setPage(1); }}>
          <option value="">All statuses</option>
          {Object.entries(STATUS_MAP).map(([value, label]) => (
            <option key={value} value={value}>{label}</option>
          ))}
        </select>
        <button onClick={() => setShowCreate(true)}>New User</button>
      </div>

      <table>
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Role</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id}>
              <td><a href={`/users/${u.id}`}>{u.name}</a></td>
              <td>{u.email}</td>
              <td>{u.role}</td>
              <td>{STATUS_MAP[u.status]}</td>
              <td>
                {canDelete(u) && (
                  <button onClick={() => setToDelete(u)}>Delete</button>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {isLoading && <p>Loading…</p>}

      <div className="pager">
        <button disabled={page === 1} onClick={() => setPage((p) => p - 1)}>Previous</button>
        <span>Page {page}</span>
        <button disabled={users.length < PAGE_SIZE} onClick={() => setPage((p) => p + 1)}>Next</button>
      </div>

      {showCreate && (
        <div className="modal">
          <h2>New User</h2>
          <form
            onSubmit={(e) => {
              e.preventDefault();
              const form = new FormData(e.currentTarget);
              createMutation.mutate({
                name: String(form.get('name') ?? ''),
                email: String(form.get('email') ?? ''),
                role: String(form.get('role') ?? 'USER') as UserRole,
              });
            }}
          >
            <label>Name <input name="name" required maxLength={50} /></label>
            <label>Email <input name="email" type="email" required maxLength={120} /></label>
            <label>
              Role
              <select name="role" defaultValue="USER">
                <option value="ADMIN">Admin</option>
                <option value="MANAGER">Manager</option>
                <option value="USER">User</option>
              </select>
            </label>
            <button type="submit" disabled={createMutation.isPending}>Save</button>
            <button type="button" onClick={() => setShowCreate(false)}>Cancel</button>
          </form>
          {createMutation.isError && <p className="error">Could not create user. Check the email is unique.</p>}
        </div>
      )}

      {toDelete && (
        <div className="modal">
          <h2>Delete user</h2>
          <p>Permanently delete <strong>{toDelete.name}</strong> ({toDelete.email})? This cannot be undone.</p>
          <button onClick={() => deleteMutation.mutate(toDelete.id)} disabled={deleteMutation.isPending}>
            Delete
          </button>
          <button type="button" onClick={() => setToDelete(null)}>Cancel</button>
        </div>
      )}
    </div>
  );
}
