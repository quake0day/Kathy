export interface User {
  id: number;
  email: string;
  display_name: string | null;
}

export interface EmailAccount {
  id: number;
  provider: "google" | "microsoft";
  email_address: string;
  created_at: string;
}

export interface EmailSummary {
  id: string;
  account_id: number;
  message_id: string;
  subject: string;
  sender: string;
  sender_email: string;
  snippet: string;
  date: string;
  is_read: boolean;
}

export interface EmailDetail {
  id: string;
  account_id: number;
  message_id: string;
  subject: string;
  sender: string;
  sender_email: string;
  to: string[];
  cc: string[];
  date: string;
  body: string;
  html_body: string | null;
  is_read: boolean;
  thread_id: string | null;
}

export interface AIDraftResponse {
  draft: string;
  subject: string;
}
