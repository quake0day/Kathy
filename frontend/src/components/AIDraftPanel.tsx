"use client";

import { useState } from "react";
import { draftReply, replyToEmail } from "@/lib/api";

interface AIDraftPanelProps {
  accountId: number;
  messageId: string;
  onSend?: () => void;
}

const TONES = [
  { value: "professional", label: "Professional" },
  { value: "friendly", label: "Friendly" },
  { value: "brief", label: "Brief" },
  { value: "formal", label: "Formal" },
];

export default function AIDraftPanel({
  accountId,
  messageId,
  onSend,
}: AIDraftPanelProps) {
  const [tone, setTone] = useState("professional");
  const [instructions, setInstructions] = useState("");
  const [draft, setDraft] = useState("");
  const [generating, setGenerating] = useState(false);
  const [sending, setSending] = useState(false);
  const [genError, setGenError] = useState<string | null>(null);
  const [sendStatus, setSendStatus] = useState<"idle" | "success" | "error">(
    "idle"
  );

  async function handleGenerate() {
    setGenerating(true);
    setGenError(null);
    setSendStatus("idle");
    try {
      const res = await draftReply({
        account_id: accountId,
        message_id: messageId,
        tone,
        instructions: instructions || undefined,
      });
      setDraft(res.draft);
    } catch (err) {
      setGenError(
        err instanceof Error ? err.message : "Failed to generate draft"
      );
    } finally {
      setGenerating(false);
    }
  }

  async function handleSend() {
    if (!draft.trim()) return;
    setSending(true);
    setSendStatus("idle");
    try {
      await replyToEmail(accountId, messageId, draft);
      setSendStatus("success");
      onSend?.();
    } catch {
      setSendStatus("error");
    } finally {
      setSending(false);
    }
  }

  return (
    <div className="flex flex-col h-full bg-gray-50 border-l border-gray-200">
      <div className="px-4 py-3 border-b border-gray-200 bg-white">
        <h2 className="text-sm font-semibold text-gray-900 flex items-center gap-2">
          <svg
            className="w-4 h-4 text-blue-600"
            fill="none"
            stroke="currentColor"
            viewBox="0 0 24 24"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M9.813 15.904L9 18.75l-.813-2.846a4.5 4.5 0 00-3.09-3.09L2.25 12l2.846-.813a4.5 4.5 0 003.09-3.09L9 5.25l.813 2.846a4.5 4.5 0 003.09 3.09L15.75 12l-2.846.813a4.5 4.5 0 00-3.09 3.09zM18.259 8.715L18 9.75l-.259-1.035a3.375 3.375 0 00-2.455-2.456L14.25 6l1.036-.259a3.375 3.375 0 002.455-2.456L18 2.25l.259 1.035a3.375 3.375 0 002.455 2.456L21.75 6l-1.036.259a3.375 3.375 0 00-2.455 2.456z"
            />
          </svg>
          AI Reply Assistant
        </h2>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {/* Tone selector */}
        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">
            Tone
          </label>
          <select
            value={tone}
            onChange={(e) => setTone(e.target.value)}
            className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg bg-white focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
          >
            {TONES.map((t) => (
              <option key={t.value} value={t.value}>
                {t.label}
              </option>
            ))}
          </select>
        </div>

        {/* Instructions */}
        <div>
          <label className="block text-xs font-medium text-gray-600 mb-1">
            Instructions (optional)
          </label>
          <textarea
            value={instructions}
            onChange={(e) => setInstructions(e.target.value)}
            placeholder="E.g., Decline politely, suggest next Tuesday instead..."
            className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg resize-none h-20 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
          />
        </div>

        {/* Generate button */}
        <button
          onClick={handleGenerate}
          disabled={generating}
          className="w-full px-4 py-2.5 text-sm font-medium text-white bg-blue-600 rounded-lg hover:bg-blue-700 disabled:opacity-60 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
        >
          {generating ? (
            <>
              <svg
                className="animate-spin w-4 h-4"
                fill="none"
                viewBox="0 0 24 24"
              >
                <circle
                  className="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  strokeWidth="4"
                />
                <path
                  className="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
                />
              </svg>
              Generating...
            </>
          ) : (
            "Generate Draft"
          )}
        </button>

        {genError && (
          <div className="p-3 text-sm text-red-700 bg-red-50 rounded-lg border border-red-200">
            {genError}
          </div>
        )}

        {/* Draft */}
        {draft && (
          <div className="space-y-3">
            <label className="block text-xs font-medium text-gray-600">
              Draft Reply
            </label>
            <textarea
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              className="w-full px-3 py-2 text-sm border border-gray-300 rounded-lg resize-none h-48 focus:ring-2 focus:ring-blue-500 focus:border-blue-500 outline-none"
            />
            <button
              onClick={handleSend}
              disabled={sending || !draft.trim()}
              className="w-full px-4 py-2.5 text-sm font-medium text-white bg-green-600 rounded-lg hover:bg-green-700 disabled:opacity-60 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
            >
              {sending ? (
                <>
                  <svg
                    className="animate-spin w-4 h-4"
                    fill="none"
                    viewBox="0 0 24 24"
                  >
                    <circle
                      className="opacity-25"
                      cx="12"
                      cy="12"
                      r="10"
                      stroke="currentColor"
                      strokeWidth="4"
                    />
                    <path
                      className="opacity-75"
                      fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"
                    />
                  </svg>
                  Sending...
                </>
              ) : (
                "Send Reply"
              )}
            </button>

            {sendStatus === "success" && (
              <div className="p-3 text-sm text-green-700 bg-green-50 rounded-lg border border-green-200">
                Reply sent successfully!
              </div>
            )}
            {sendStatus === "error" && (
              <div className="p-3 text-sm text-red-700 bg-red-50 rounded-lg border border-red-200">
                Failed to send reply. Please try again.
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
