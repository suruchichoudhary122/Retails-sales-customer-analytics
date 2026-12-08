import { readFile } from 'fs/promises';
import path from 'path';
import Papa from 'papaparse';

export const DATASETS: Record<string, string> = {
  retail_sales_demo: 'retail_sales_demo.csv',
  retail_sales_test: 'retail_sales_test.csv',
};

export type RawRow = Record<string, string | number | boolean | null>;

export async function readDataset(name: string): Promise<RawRow[]> {
  const file = DATASETS[name];
  if (!file) throw new Error(`UNKNOWN_DATASET:${name}`);
  const filePath = path.join(process.cwd(), 'public', file);
  const text = await readFile(filePath, 'utf8');
  const parsed = Papa.parse<RawRow>(text, { header: true, skipEmptyLines: true, dynamicTyping: true });
  return parsed.data;
}

export function num(v: unknown): number {
  const n = Number(v);
  return Number.isFinite(n) ? n : 0;
}
