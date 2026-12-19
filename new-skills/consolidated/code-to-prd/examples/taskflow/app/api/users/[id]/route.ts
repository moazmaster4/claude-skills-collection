import { NextRequest, NextResponse } from 'next/server';

// GET /api/users/:id -> { id, name, email, role, status }
export async function GET(_req: NextRequest, { params }: { params: { id: string } }) {
  return NextResponse.json({ id: params.id, name: '', email: '', role: 'user', status: 'active' });
}

// DELETE /api/users/:id -> 204 No Content
export async function DELETE(_req: NextRequest, { params }: { params: { id: string } }) {
  return new NextResponse(null, { status: 204 });
}
