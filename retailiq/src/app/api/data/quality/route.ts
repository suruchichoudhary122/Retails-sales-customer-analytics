import { NextRequest, NextResponse } from 'next/server';
import type { Transaction } from '@/lib/types';
import { detectDataQuality } from '@/lib/validation';
import { readDataset, DATASETS } from '@/lib/server/datasets';
import { logEvent, logError } from '@/lib/server/log';

export async function GET(req: NextRequest) {
  const route = 'data/quality';
  try {
    const dataset = req.nextUrl.searchParams.get('dataset') || 'retail_sales_test';
    if (!DATASETS[dataset]) {
      return NextResponse.json(
        { error: `Unknown dataset "${dataset}". Allowed: ${Object.keys(DATASETS).join(', ')}` },
        { status: 400 },
      );
    }

    const rows = (await readDataset(dataset)) as unknown as Transaction[];
    if (rows.length === 0) {
      return NextResponse.json({ error: 'Dataset is empty' }, { status: 404 });
    }

    const report = detectDataQuality(rows);
    logEvent(route, 'quality scan complete', { dataset, issues: report.issues.length });
    return NextResponse.json({ dataset, ...report });
  } catch (error) {
    logError(route, 'quality scan failed', error);
    return NextResponse.json({ error: 'Internal server error' }, { status: 500 });
  }
}
