import { NextResponse } from 'next/server';
import { DATASETS } from '@/lib/server/datasets';
import { logEvent, logError } from '@/lib/server/log';

export async function GET() {
  try {
    logEvent('health', 'health check');
    return NextResponse.json({
      status: 'ok',
      service: 'retailiq-api',
      datasets: Object.keys(DATASETS),
      time: new Date().toISOString(),
    });
  } catch (error) {
    logError('health', 'health check failed', error);
    return NextResponse.json({ status: 'error' }, { status: 500 });
  }
}
