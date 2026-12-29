import { createAuthClient } from '@neon/neon-js/auth'
import { BetterAuthReactAdapter } from '@neon/neon-js/auth/react/adapters'

const authUrl =
  import.meta.env.VITE_NEON_AUTH_URL ||
  'https://ep-soft-bird-br15yeu2.neonauth.c-6.ap-southeast-1.aws.neon.tech/neondb/auth'

export const authClient = createAuthClient(authUrl, {
  adapter: BetterAuthReactAdapter({ fetchOptions: { credentials: 'include' } }),
})

export async function getAdminJwt() {
  const session = await authClient.getSession()
  const token = session.data?.session?.token
  if (token) return token
  if ('getJWTToken' in authClient && typeof authClient.getJWTToken === 'function') {
    return (await authClient.getJWTToken()) ?? null
  }
  return null
}
