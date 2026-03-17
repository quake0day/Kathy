import type {
  User,
  EmailAccount,
  EmailSummary,
  EmailDetail,
  AIDraftResponse,
} from "./types";

const BASE_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function fetchApi<T>(path: string, options?: RequestInit): Promise<T> {
  const url = `${BASE_URL}${path}`;
  const res = await fetch(url, {
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers || {}),
    },
    ...options,
  });

  if (!res.ok) {
    const body = await res.text().catch(() => "");
    throw new ApiError(body || `Request failed: ${res.statusText}`, res.status);
  }

  if (res.status === 204) return undefined as T;

  return res.json() as Promise<T>;
}

export async function getMe(): Promise<User> {
  return fetchApi<User>("/api/auth/me");
}

export async function getAccounts(): Promise<EmailAccount[]> {
  return fetchApi<EmailAccount[]>("/api/accounts");
}

export async function deleteAccount(id: number): Promise<void> {
  return fetchApi<void>(`/api/accounts/${id}`, { method: "DELETE" });
}

export async function getEmails(
  page = 1,
  perPage = 25
): Promise<{ emails: EmailSummary[]; total: number }> {
  return fetchApi<{ emails: EmailSummary[]; total: number }>(
    `/api/emails?page=${page}&per_page=${perPage}`
  );
}

export async function getEmailDetail(
  accountId: number,
  messageId: string
): Promise<EmailDetail> {
  return fetchApi<EmailDetail>(
    `/api/emails/${accountId}/${encodeURIComponent(messageId)}`
  );
}

export async function sendEmail(
  accountId: number,
  data: { to: string; subject: string; body: string; cc?: string }
): Promise<void> {
  return fetchApi<void>(`/api/emails/${accountId}/send`, {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function replyToEmail(
  accountId: number,
  messageId: string,
  body: string
): Promise<void> {
  return fetchApi<void>(
    `/api/emails/${accountId}/${encodeURIComponent(messageId)}/reply`,
    {
      method: "POST",
      body: JSON.stringify({ body }),
    }
  );
}

export async function draftReply(data: {
  account_id: number;
  message_id: string;
  tone?: string;
  instructions?: string;
}): Promise<AIDraftResponse> {
  return fetchApi<AIDraftResponse>("/api/ai/draft-reply", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export async function logout(): Promise<void> {
  return fetchApi<void>("/api/auth/logout", { method: "POST" });
}

export { ApiError };
