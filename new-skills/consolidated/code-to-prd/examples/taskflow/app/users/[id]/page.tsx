'use client';

import { useQuery } from '@tanstack/react-query';
import { useParams } from 'next/navigation';
import { getUser } from '@/services/user';
import { STATUS_MAP } from '@/constants/status';

export default function UserDetail() {
  const params = useParams<{ id: string }>();
  const { data, isLoading } = useQuery({
    queryKey: ['user', params.id],
    queryFn: () => getUser(params.id),
  });

  if (isLoading) return <p>Loading…</p>;
  const user = data?.data;

  return (
    <div>
      <a href="/users">← Back to users</a>
      <h1>{user?.name}</h1>
      <dl>
        <dt>Email</dt>
        <dd>{user?.email}</dd>
        <dt>Role</dt>
        <dd>{user?.role}</dd>
        <dt>Status</dt>
        <dd>{user?.status ? STATUS_MAP[user.status] : ''}</dd>
      </dl>
    </div>
  );
}
