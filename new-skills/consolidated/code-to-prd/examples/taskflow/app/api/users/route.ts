import { NextRequest, NextResponse } from 'next/server';

// GET /api/users?page=1&keyword=&status= -> { items, total, page }
export async function GET(req: NextRequest) {
  const { searchParams } = new URL(req.url);
  const page = Number(searchParams.get('page') ?? 1);
  return NextResponse.json({ items: [], total: 0, page });
}

// POST /api/users { name, email, role } -> 201 { id, name, email, role, status }
export async function POST(req: NextRequest) {
  const body = await req.json();
  if (!body.email || !body.name) {
    return NextResponse.json({ error: 'name and email are required' }, { status: 400 });
  }
  return NextResponse.json({ id: 'new', ...body, status: 'active' }, { status: 201 });
}
