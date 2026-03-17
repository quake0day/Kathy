"use client";

import { useState, useEffect, useCallback } from "react";
import type { EmailSummary } from "@/lib/types";
import { getEmails } from "@/lib/api";

export function useEmails(perPage = 25) {
  const [emails, setEmails] = useState<EmailSummary[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);

  const fetchEmails = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getEmails(page, perPage);
      setEmails(data.emails || []);
      setTotal(data.total || 0);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to fetch emails");
    } finally {
      setLoading(false);
    }
  }, [page, perPage]);

  useEffect(() => {
    fetchEmails();
  }, [fetchEmails]);

  return { emails, loading, error, page, setPage, total, refetch: fetchEmails };
}
