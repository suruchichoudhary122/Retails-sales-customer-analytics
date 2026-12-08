export function logEvent(route: string, message: string, meta: Record<string, unknown> = {}): void {
  console.log(JSON.stringify({ ts: new Date().toISOString(), level: 'info', route, message, ...meta }));
}

export function logError(route: string, message: string, error: unknown): void {
  const detail = error instanceof Error ? { name: error.name, msg: error.message } : { raw: String(error) };
  console.error(JSON.stringify({ ts: new Date().toISOString(), level: 'error', route, message, ...detail }));
}
