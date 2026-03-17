"use client";

import { useRouter } from "next/navigation";
import type { EmailSummary } from "@/lib/types";

function formatDate(dateStr: string): string {
  const date = new Date(dateStr);
  const now = new Date();
  const isToday = date.toDateString() === now.toDateString();
  if (isToday) {
    return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }
  const diffDays = Math.floor(
    (now.getTime() - date.getTime()) / (1000 * 60 * 60 * 24)
  );
  if (diffDays < 7) {
    return date.toLocaleDateString([], { weekday: "short" });
  }
  return date.toLocaleDateString([], { month: "short", day: "numeric" });
}

function EmailSkeleton() {
  return (
    <div className="animate-pulse px-4 py-3 border-b border-gray-100">
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-full bg-gray-200" />
        <div className="flex-1 space-y-2">
          <div className="h-4 bg-gray-200 rounded w-1/4" />
          <div className="h-3 bg-gray-200 rounded w-3/4" />
          <div className="h-3 bg-gray-100 rounded w-1/2" />
        </div>
        <div className="h-3 bg-gray-200 rounded w-12" />
      </div>
    </div>
  );
}

interface EmailListProps {
  emails?: EmailSummary[];
  loading: boolean;
  error: string | null;
  page: number;
  total: number;
  perPage?: number;
  onPageChange: (page: number) => void;
  onRetry: () => void;
}

export default function EmailList({
  emails,
  loading,
  error,
  page,
  total,
  perPage = 25,
  onPageChange,
  onRetry,
}: EmailListProps) {
  const router = useRouter();
  const totalPages = Math.ceil(total / perPage);

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-gray-500">
        <svg
          className="w-12 h-12 mb-3 text-red-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={1.5}
            d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z"
          />
        </svg>
        <p className="text-sm mb-3">Failed to load emails</p>
        <button
          onClick={onRetry}
          className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 transition-colors"
        >
          Retry
        </button>
      </div>
    );
  }

  if (loading) {
    return (
      <div>
        {Array.from({ length: 8 }).map((_, i) => (
          <EmailSkeleton key={i} />
        ))}
      </div>
    );
  }

  if (!emails || emails.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-16 text-gray-400">
        <svg
          className="w-16 h-16 mb-4"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={1}
            d="M21.75 9v.906a2.25 2.25 0 01-1.183 1.981l-6.478 3.488M2.25 9v.906a2.25 2.25 0 001.183 1.981l6.478 3.488m8.839 2.51l-4.66-2.51m0 0l-1.023-.55a2.25 2.25 0 00-2.134 0l-1.022.55m0 0l-4.661 2.51m16.5 1.615a2.25 2.25 0 01-2.25 2.25h-15a2.25 2.25 0 01-2.25-2.25V8.844a2.25 2.25 0 011.183-1.98l7.5-4.04a2.25 2.25 0 012.134 0l7.5 4.04a2.25 2.25 0 011.183 1.98V19.5z"
          />
        </svg>
        <p className="text-lg font-medium">No emails yet</p>
        <p className="text-sm mt-1">Connect an account to get started</p>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-y-auto">
        {emails.map((email) => (
          <button
            key={email.id}
            onClick={() =>
              router.push(`/email/${email.account_id}/${encodeURIComponent(email.message_id)}`)
            }
            className={`w-full text-left px-4 py-3 border-b border-gray-100 hover:bg-blue-50 transition-colors cursor-pointer flex items-start gap-3 ${
              !email.is_read ? "bg-white" : "bg-gray-50/50"
            }`}
          >
            {/* Unread indicator */}
            <div className="pt-1.5 flex-shrink-0">
              {!email.is_read ? (
                <div className="w-2.5 h-2.5 rounded-full bg-blue-600" />
              ) : (
                <div className="w-2.5 h-2.5" />
              )}
            </div>

            {/* Avatar */}
            <div className="w-9 h-9 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center text-sm font-semibold flex-shrink-0">
              {email.sender.charAt(0).toUpperCase()}
            </div>

            {/* Content */}
            <div className="flex-1 min-w-0">
              <div className="flex items-center justify-between gap-2">
                <span
                  className={`text-sm truncate ${
                    !email.is_read
                      ? "font-semibold text-gray-900"
                      : "font-normal text-gray-700"
                  }`}
                >
                  {email.sender}
                </span>
                <span className="text-xs text-gray-400 flex-shrink-0">
                  {formatDate(email.date)}
                </span>
              </div>
              <p
                className={`text-sm truncate ${
                  !email.is_read
                    ? "font-medium text-gray-900"
                    : "text-gray-600"
                }`}
              >
                {email.subject || "(no subject)"}
              </p>
              <p className="text-xs text-gray-400 truncate mt-0.5">
                {email.snippet}
              </p>
            </div>
          </button>
        ))}
      </div>

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between px-4 py-3 border-t border-gray-200 bg-white">
          <p className="text-sm text-gray-500">
            {(page - 1) * perPage + 1}&ndash;
            {Math.min(page * perPage, total)} of {total}
          </p>
          <div className="flex gap-1">
            <button
              disabled={page <= 1}
              onClick={() => onPageChange(page - 1)}
              className="px-3 py-1.5 text-sm rounded-md border border-gray-300 hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              Previous
            </button>
            <button
              disabled={page >= totalPages}
              onClick={() => onPageChange(page + 1)}
              className="px-3 py-1.5 text-sm rounded-md border border-gray-300 hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed transition-colors"
            >
              Next
            </button>
          </div>
        </div>
      )}
    </div>
  );
}
