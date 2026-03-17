"use client";

import { useRef, useEffect } from "react";
import type { EmailDetail } from "@/lib/types";

function formatFullDate(dateStr: string): string {
  const date = new Date(dateStr);
  return date.toLocaleDateString([], {
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

interface EmailViewProps {
  email: EmailDetail;
}

export default function EmailView({ email }: EmailViewProps) {
  const iframeRef = useRef<HTMLIFrameElement>(null);

  useEffect(() => {
    if (email.html_body && iframeRef.current) {
      const doc = iframeRef.current.contentDocument;
      if (doc) {
        doc.open();
        doc.write(`
          <!DOCTYPE html>
          <html>
          <head>
            <style>
              body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                font-size: 14px;
                line-height: 1.6;
                color: #1f2937;
                margin: 0;
                padding: 16px;
                word-wrap: break-word;
              }
              img { max-width: 100%; height: auto; }
              a { color: #2563eb; }
              pre { overflow-x: auto; }
              blockquote {
                border-left: 3px solid #d1d5db;
                margin: 8px 0;
                padding-left: 12px;
                color: #6b7280;
              }
            </style>
          </head>
          <body>${email.html_body}</body>
          </html>
        `);
        doc.close();
      }
    }
  }, [email.html_body]);

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="px-6 py-5 border-b border-gray-200">
        <h1 className="text-xl font-semibold text-gray-900 mb-4">
          {email.subject || "(no subject)"}
        </h1>

        <div className="flex items-start gap-3">
          <div className="w-10 h-10 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center text-sm font-semibold flex-shrink-0">
            {email.sender.charAt(0).toUpperCase()}
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2">
              <span className="font-medium text-gray-900">{email.sender}</span>
              <span className="text-sm text-gray-400">
                &lt;{email.sender_email}&gt;
              </span>
            </div>
            <div className="text-sm text-gray-500 mt-0.5">
              <span>To: {email.to.join(", ")}</span>
              {email.cc.length > 0 && (
                <span className="ml-3">CC: {email.cc.join(", ")}</span>
              )}
            </div>
            <p className="text-xs text-gray-400 mt-1">
              {formatFullDate(email.date)}
            </p>
          </div>
        </div>
      </div>

      {/* Body */}
      <div className="flex-1 overflow-y-auto">
        {email.html_body ? (
          <iframe
            ref={iframeRef}
            sandbox="allow-same-origin"
            className="w-full h-full border-0"
            title="Email content"
          />
        ) : (
          <div className="px-6 py-4">
            <pre className="whitespace-pre-wrap font-sans text-sm text-gray-700 leading-relaxed">
              {email.body}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}
