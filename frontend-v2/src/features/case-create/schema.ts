import { z } from 'zod'

// 案件建立的兩段表單驗證 schema。
// 與舊版 InputUserInfo / InputCase 的 element-ui rules 一致，再加上 Zod 的型別推導。

export const userInfoSchema = z.object({
  type: z.number({ required_error: '請選擇案件類型' }).int().positive('請選擇案件類型'),
  username: z.string().min(1, '請輸入姓名').max(30, '姓名最多 30 字'),
  region: z.number({ required_error: '請選擇身份別' }).int().positive('請選擇身份別'),
  address: z.string().max(60, '住址最多 60 字').optional().or(z.literal('')),
  email: z.string().min(1, '請輸入電子郵件').email('電子郵件格式錯誤'),
  agreement: z.literal(true, {
    errorMap: () => ({ message: '請先閱讀並同意隱私權政策' }),
  }),
})

export type UserInfoSchema = z.infer<typeof userInfoSchema>

export const caseContentSchema = z.object({
  title: z.string().min(1, '請輸入案件主旨').max(30, '主旨最多 30 字'),
  content: z.string().min(1, '請輸入案件內容').max(800, '內容最多 800 字'),
  location: z.string().max(30, '地點最多 30 字').optional().or(z.literal('')),
})

export type CaseContentSchema = z.infer<typeof caseContentSchema>

// 整個 draft 結構（含暫存 uuid 供未來檔案上傳關聯）
export interface CaseDraft {
  uuid: string
  // step 1
  type: number | null
  // step 2
  username: string
  region: number | null
  address: string
  email: string
  agreement: boolean
  // step 3
  title: string
  content: string
  location: string
}

export function createEmptyDraft(): CaseDraft {
  return {
    uuid: crypto.randomUUID(),
    type: null,
    username: '',
    region: null,
    address: '',
    email: '',
    agreement: false,
    title: '',
    content: '',
    location: '',
  }
}
