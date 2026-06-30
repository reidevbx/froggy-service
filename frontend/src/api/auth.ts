import { apiClient } from './client'

// 後端 token_auth：拿 Firebase ID Token 換 JWT 回來供後續 /api/cases 等 endpoint 使用。
// 沿用舊版邏輯與 endpoint，向前相容。

export interface TokenAuthResponse {
  jwt: string
}

export async function exchangeFirebaseTokenForJwt(idToken: string): Promise<TokenAuthResponse> {
  const { data } = await apiClient.post<TokenAuthResponse>('/users/token_auth/', { token: idToken })
  return data
}
