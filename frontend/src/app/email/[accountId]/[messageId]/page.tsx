"use client";

import { useEffect, useState } from "react";
import { useRouter, useParams } from "next/navigation";
import EmailView from "@/components/EmailView";
import AIDraftPanel from "@/components/AIDraftPanel";
import { useAuth } from "@/hooks/useAuth";
import { getEmailDetail } from "@/lib/api";
import type { EmailDetail } from "@/lib/types";

function EmailSkeleton() {
  return (
    <div className="animate-pulse p-6 space-y-4">
      <div className="h-6 bg-gray-200 rounded w-2/3" />
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 bg-gray-200 rounded-full" />
        <div className="space-y-2 flex-1">
          <div className="h-4 bg-gray-200 rounded w-1/3" />
          <div className="h-3 bg-gray-100 rounded w-1/4" />
        </div>
      </div>
      <div className="space-y-2 pt-4">
        <div className="h-3 bg-gray-100 rounded w-full" />
        <div className="h-3 bg-gray-100 rounded w-5/6" />
        <div className="h-3 bg-gray-100 rounded w-4/6" />
        <div className="h-3 bg-gray-100 rounded w-full" />
        <div className="h-3 bg-gray-100 rounded w-3/4" />
      </div>
    </div>
  );
}

export default function EmailDetailPage() {
  const router = useRouter();
  const params = useParams();
  const { user, loading: authLoading } = useAuth();
  const [email, setEmail] = useState<EmailDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const accountId = Number(params.accountId);
  const messageId = decodeURIComponent(params.messageId as string);

  useEffect(() => {
    if (!authLoading && !user) {
      router.replace("/");
    }
  }, [authLoading, user, router]);

  useEffect(() => {
    if (!accountId || !messageId) return;
    setLoading(true);
    setError(null);
    getEmailDetail(accountId, messageId)
      .then(setEmail)
      .catch((err) =>
        setError(err instanceof Error ? err.message : "Failed to load email")
      )
      .finally(() => setLoading(false));
  }, [accountId, messageId]);

  if (authLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin w-8 h-8 border-2 border-blue-600 border-t-transparent rounded-full" />
      </div>
    );
  }

  if (!user) return null;

  return (
    <div className="flex flex-col h-screen">
      {/* Top bar */}
      <div className="flex items-center gap-3 px-4 py-3 border-b border-gray-200 bg-white">
        <button
          onClick={() => router.push("/inbox")}
          className="p-1.5 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg transition-colors"
        >
          <svg
            className="w-5 h-5"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M10.5 19.5L3 12m0 0l7.5-7.5M3 12h18"
            />
          </svg>
        </button>
        <span className="text-sm font-medium text-gray-600">Back to Inbox</span>

        <div className="flex-1" />

        {email && (
          <div className="flex items-center gap-1">
            <button
              onClick={() => {
                /* Reply scroll to AI panel */
              }}
              className="px-3 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded-lg transition-colors flex items-center gap-1.5"
            >
              <svg
                className="w-4 h-4"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M9 15L3 9m0 0l6-6M3 9h12a6 6 0 010 12h-3"
                />
              </svg>
              Reply
            </button>
            <button className="px-3 py-1.5 text-sm font-medium text-gray-700 hover:bg-gray-100 rounded-lg transition-colors flex items-center gap-1.5">
              <svg
                className="w-4 h-4"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M15 15l6-6m0 0l-6-6m6 6H9a6 6 0 000 12h3"
                />
              </svg>
              Forward
            </button>
          </div>
        )}
      </div>

      {/* Content */}
      {error ? (
        <div className="flex-1 flex flex-col items-center justify-center text-gray-500">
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
          <p className="text-sm mb-3">Failed to load email</p>
          <button
            onClick={() => {
              setLoading(true);
              setError(null);
              getEmailDetail(accountId, messageId)
                .then(setEmail)
                .catch((e) =>
                  setError(
                    e instanceof Error ? e.message : "Failed to load email"
                  )
                )
                .finally(() => setLoading(false));
            }}
            className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 transition-colors"
          >
            Retry
          </button>
        </div>
      ) : (
        <div className="flex-1 flex overflow-hidden">
          {/* Email view */}
          <div className="flex-1 overflow-y-auto bg-white">
            {loading ? <EmailSkeleton /> : email && <EmailView email={email} />}
          </div>

          {/* AI Draft Panel */}
          {email && (
            <div className="w-96 flex-shrink-0">
              <AIDraftPanel
                accountId={accountId}
                messageId={messageId}
                onSend={() => router.push("/inbox")}
              />
            </div>
          )}
        </div>
      )}
    </div>
  );
}
