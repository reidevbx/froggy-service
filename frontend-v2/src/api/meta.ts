import { apiClient } from './client'

// 型別暫以 hand-rolled interface 撐住；待 `pnpm gen:api` 生 schema.ts 後改為
// `components['schemas']['Type']` 等自動推導的型別（見 §4.1）。
export interface CaseType {
  id: number
  name: string
}

export interface Region {
  id: number
  name: string
}

export interface Marquee {
  message: string
  order: number
  display: boolean
}

export async function listTypes(): Promise<CaseType[]> {
  const { data } = await apiClient.get<CaseType[]>('/types')
  return data
}

export async function listRegions(): Promise<Region[]> {
  const { data } = await apiClient.get<Region[]>('/regions')
  return data
}

export async function listMarquees(): Promise<Marquee[]> {
  const { data } = await apiClient.get<Marquee[]>('/marquees')
  return data
}
