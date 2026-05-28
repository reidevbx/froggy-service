import { apiClient } from './client'

// 暫以 hand-rolled interface 撐住；待 schema.ts 生成後改為自動推導型別。

export interface CaseListItem {
  id: number
  type: string
  create_time: string
  title: string
  state: string
}

export interface ArrangeRecord {
  title: string
  arrange_time: string
  content: string
}

export interface CaseDetail {
  id: number
  number: string
  create_time: string
  title: string
  content: string
  location: string | null
  type: string
  state: string
  arranges: ArrangeRecord[]
  disapprove_info: string
}

export interface ListCasesParams {
  limit?: number
  page?: number
  sort?: string
  ascending?: 'asc' | 'desc'
  query?: string
  type?: number | null
  state?: string | null
}

export interface ListCasesResponse {
  data: CaseListItem[]
  count: number
}

// 對應 backend /api/cases/vuetable（legacy 分頁端點，沿用直到後端有更乾淨的版本）
export async function listCases(params: ListCasesParams): Promise<ListCasesResponse> {
  const { data } = await apiClient.get<ListCasesResponse>('/cases/vuetable', { params })
  return data
}

export async function getCase(id: number): Promise<CaseDetail> {
  const { data } = await apiClient.get<CaseDetail>(`/cases/${id}`)
  return data
}
