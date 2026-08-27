"use client";
import { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { User } from "@/lib/types";
type AuthContextValue = {
    user: User | null;
    loading: boolean;
    refresh: () => Promise<void>;
    logout: () => Promise<void>;
};
const AuthContext = createContext<AuthContextValue | null>(null);
export function AuthProvider({ children }: {
    children: React.ReactNode;
}) {
    const [user, setUser] = useState<User | null>(null);
    const [loading, setLoading] = useState(true);
    const refresh = useCallback(async () => { try {
        setUser(await api.me());
    }
    catch {
        setUser(null);
    }
    finally {
        setLoading(false);
    } }, []);
    useEffect(() => { void refresh(); }, [refresh]);
    const logout = async () => { await api.logout(); setUser(null); };
    return <AuthContext.Provider value={{ user, loading, refresh, logout }}>{children}</AuthContext.Provider>;
}
export function useAuth() { const value = useContext(AuthContext); if (!value)
    throw new Error("useAuth must be used within AuthProvider"); return value; }
