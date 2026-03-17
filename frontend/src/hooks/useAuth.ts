"use client";

import { useState, useEffect, useCallback } from "react";
import type { User } from "@/lib/types";
import { getMe, logout as apiLogout } from "@/lib/api";

export function useAuth() {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchUser = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const me = await getMe();
      setUser(me);
    } catch (err) {
      setUser(null);
      if (err instanceof Error && "status" in err && (err as { status: number }).status === 401) {
        // Not logged in - not an error state
      } else {
        setError(err instanceof Error ? err.message : "Failed to fetch user");
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchUser();
  }, [fetchUser]);

  const logout = useCallback(async () => {
    try {
      await apiLogout();
    } catch {
      // ignore logout errors
    }
    setUser(null);
  }, []);

  return { user, loading, error, logout, refetch: fetchUser };
}
