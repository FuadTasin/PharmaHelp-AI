export interface AuthUser {
    id?: string;
    email: string;
    role: "admin" | "staff" | string;
  }
  
  const TOKEN_KEY = "pharmahelp_token";
  const USER_KEY = "pharmahelp_user";
  
  export function getToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem(TOKEN_KEY);
  }
  
  export function getUser(): AuthUser | null {
    if (typeof window === "undefined") return null;
    const raw = localStorage.getItem(USER_KEY);
    if (!raw) return null;
    try {
      return JSON.parse(raw) as AuthUser;
    } catch {
      return null;
    }
  }
  
  export function decodeJwtPayload(token: string): Record<string, unknown> {
    try {
      const base64 = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
      return JSON.parse(atob(base64)) as Record<string, unknown>;
    } catch {
      return {};
    }
  }
  
  export function saveAuth(token: string, fallbackEmail: string): AuthUser {
    const payload = decodeJwtPayload(token);
    const user: AuthUser = {
      id: typeof payload.sub === "string" ? payload.sub : undefined,
      email: typeof payload.email === "string" ? payload.email : fallbackEmail,
      role: typeof payload.role === "string" ? payload.role : "staff",
    };
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(USER_KEY, JSON.stringify(user));
    return user;
  }
  
  export function clearAuth(): void {
    if (typeof window === "undefined") return;
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  }