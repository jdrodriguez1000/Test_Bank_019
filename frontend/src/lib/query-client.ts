// src/lib/query-client.ts — Config TanStack Query (cliente HTTP + estado de servidor)
// Scaffold base; los queryFn reales se añaden por feature en Arnés 030/050.
import { QueryClient } from "@tanstack/react-query";

export function makeQueryClient(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        staleTime: 60 * 1000, // 1 minuto
        retry: 1,
      },
    },
  });
}
