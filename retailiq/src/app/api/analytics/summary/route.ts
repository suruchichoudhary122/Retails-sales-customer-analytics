import { NextRequest, NextResponse } from 'next/server';
import { readDataset, num, DATASETS } from '@/lib/server/datasets';
import { logEvent, logError } from '@/lib/server/log';

export async function GET(req: NextRequest) {
  const route = 'analytics/summary';
  try {
    const dataset = req.nextUrl.searchParams.get('dataset') || 'retail_sales_demo';
    if (!DATASETS[dataset]) {
      return NextResponse.json(
        { error: `Unknown dataset "${dataset}". Allowed: ${Object.keys(DATASETS).join(', ')}` },
        { status: 400 },
      );
    }

    const rows = await readDataset(dataset);
    if (rows.length === 0) {
      return NextResponse.json({ error: 'Dataset is empty' }, { status: 404 });
    }

    let revenue = 0;
    let profit = 0;
    const orders = new Set<string>();
    const customers = new Set<string>();
    const byCategory = new Map<string, { revenue: number; profit: number }>();
    const byMonth = new Map<string, number>();

    for (const r of rows) {
      revenue += num(r.sales_amount);
      profit += num(r.profit_amount);
      orders.add(String(r.transaction_id));
      customers.add(String(r.customer_id));
      const cat = String(r.category ?? 'Unknown');
      const c = byCategory.get(cat) || { revenue: 0, profit: 0 };
      c.revenue += num(r.sales_amount);
      c.profit += num(r.profit_amount);
      byCategory.set(cat, c);
      const month = String(r.transaction_date ?? '').slice(0, 7);
      if (/^\d{4}-\d{2}$/.test(month)) byMonth.set(month, (byMonth.get(month) || 0) + num(r.sales_amount));
    }

    const categories = Array.from(byCategory.entries())
      .map(([category, v]) => ({ category, ...v, margin: v.revenue > 0 ? v.profit / v.revenue : 0 }))
      .sort((a, b) => b.revenue - a.revenue);

    const monthly = Array.from(byMonth.entries()).sort(([a], [b]) => a.localeCompare(b))
      .map(([month, rev]) => ({ month, revenue: rev }));

    const payload = {
      dataset,
      rows: rows.length,
      kpis: {
        revenue,
        profit,
        margin: revenue > 0 ? profit / revenue : 0,
        orders: orders.size,
        customers: customers.size,
        aov: orders.size > 0 ? revenue / orders.size : 0,
      },
      categories,
      monthly,
    };

    logEvent(route, 'summary computed', { dataset, rows: rows.length });
    return NextResponse.json(payload);
  } catch (error) {
    logError(route, 'summary failed', error);
    return NextResponse.json({ error: 'Internal server error' }, { status: 500 });
  }
}
