const STORAGE_KEY = 'ledger.session.v1';
const labels = {
  email: 'Email', old_password: 'Current password', new_password: 'New password',
  receiver_wallet: 'Recipient wallet ID', sender_wallet: 'Your wallet', ifsc_code: 'IFSC code',
  non_field_errors: '', detail: '',
};

function describe(data) {
  if (typeof data === 'string') return data;
  if (Array.isArray(data)) return data.map(describe).filter(Boolean).join(' ');
  if (!data || typeof data !== 'object') return '';
  return Object.entries(data).filter(([field]) => field !== 'code').map(([field, value]) => {
    const message = describe(value);
    const label = labels[field] ?? field.replaceAll('_', ' ').replace(/^./, c => c.toUpperCase());
    return message && (label ? `${label}: ${message}` : message);
  }).filter(Boolean).join(' ');
}

export class ApiError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

async function request(path, { method = 'GET', body, access } = {}) {
  let response;
  try {
    response = await fetch(`/api/${path}`, {
      method,
      headers: {
        Accept: 'application/json',
        ...(body !== undefined && { 'Content-Type': 'application/json' }),
        ...(access && { Authorization: `Bearer ${access}` }),
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new ApiError(0, method === 'GET'
      ? 'Could not reach the Ledger server. Check your connection and try again.'
      : 'Could not confirm the request. Check your ledger before trying again.');
  }
  const isJson = response.headers.get('content-type')?.includes('application/json');
  const data = isJson ? await response.json() : null;
  if (!response.ok) {
    throw new ApiError(response.status, describe(data) || (
      response.status >= 500 ? 'Ledger is temporarily unavailable. Please try again shortly.'
        : response.status === 404 ? 'This item could not be found.'
          : `The request could not be completed (${response.status}).`
    ));
  }
  if (!isJson && ![204, 205].includes(response.status)) {
    throw new ApiError(response.status, 'Ledger returned an unexpected response. Check that the backend is running.');
  }
  return data;
}

function restore() {
  try {
    const tokens = JSON.parse(sessionStorage.getItem(STORAGE_KEY));
    if (typeof tokens?.access === 'string' && typeof tokens?.refresh === 'string') return { tokens };
  } catch { /* Storage may be disabled. The in-memory session still works. */ }
  return null;
}

let current = restore();
const listeners = new Set();
function persist(tokens) {
  try {
    if (tokens) sessionStorage.setItem(STORAGE_KEY, JSON.stringify(tokens));
    else sessionStorage.removeItem(STORAGE_KEY);
  } catch { /* Keep the current tab usable without storage. */ }
}
function setSession(session) {
  current = session;
  persist(session?.tokens);
  listeners.forEach(listener => listener());
}

export const getSession = () => current;
export function subscribeSession(listener) {
  listeners.add(listener);
  return () => listeners.delete(listener);
}
export function forgetSession() {
  setSession(null);
}

export async function authenticate(mode, body) {
  const { access, refresh } = await request(`auth/${mode}/`, { method: 'POST', body });
  setSession({ tokens: { access, refresh } });
}

async function renew(session) {
  // Parallel reads may all get a 401. Only one should rotate the refresh token.
  session.refreshTask ??= request('auth/refresh/', {
    method: 'POST', body: { refresh: session.tokens.refresh },
  }).then(({ access, refresh }) => {
    if (current !== session) return;
    session.tokens = { access, refresh: refresh ?? session.tokens.refresh };
    persist(session.tokens);
  }).catch(error => {
    if ([400, 401, 403].includes(error.status) && current === session) forgetSession();
    throw error;
  }).finally(() => { session.refreshTask = null; });
  return session.refreshTask;
}

export async function api(path, options = {}) {
  const session = current;
  const expired = () => new ApiError(401, 'Your session has ended. Please sign in again.');
  if (!session) throw expired();
  const sentWith = session.tokens.access;
  const send = () => request(path, {
    ...options,
    body: typeof options.body === 'function' ? options.body(session.tokens) : options.body,
    access: session.tokens.access,
  });
  try {
    return await send();
  } catch (error) {
    if (error.status !== 401) throw error;
    if (current !== session) throw expired();
    if (sentWith === session.tokens.access) await renew(session);
    if (current !== session) throw expired();
    return send();
  }
}

export async function signOut() {
  const session = current;
  if (!session) return;
  try {
    if (session.refreshTask) await session.refreshTask;
    if (current === session) {
      await api('auth/logout/', { method: 'POST', body: ({ refresh }) => ({ refresh }) });
    }
  } finally {
    if (current === session) forgetSession();
  }
}

export async function getBanks() {
  const banks = [];
  for (let page = 1; ; page++) {
    const data = await api(`bank-accounts/?page=${page}`);
    banks.push(...data.results);
    if (!data.next) return banks;
  }
}
