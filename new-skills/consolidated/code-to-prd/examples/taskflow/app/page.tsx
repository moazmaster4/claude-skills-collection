'use client';

import { useQuery } from '@tanstack/react-query';
import { getStats } from '@/services/dashboard';

export default function Home() {
  const { data } = useQuery({ queryKey: ['stats'], queryFn: getStats });

  return (
    <div>
      <h1>TaskFlow dashboard</h1>
      <p>Total users: {data?.totalUsers ?? '—'}</p>
      <p>Active today: {data?.activeToday ?? '—'}</p>
      <a href="/users">Manage users</a>
    </div>
  );
}
