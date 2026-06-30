/**
 * 簡易日期格式化（取代舊版 moment 依賴）。
 * 後端傳回 YYYY-MM-DD；前端只需格式化呈現，不做時區運算。
 */

export function formatChineseDate(input: string | null | undefined): string {
  if (!input) return ''
  const [y, m, d] = input.split('-')
  if (!y || !m || !d) return input
  return `${y} 年 ${Number(m)} 月 ${Number(d)} 日`
}

export function formatShortDate(input: string | null | undefined): string {
  if (!input) return ''
  const [y, m, d] = input.split('-')
  if (!y || !m || !d) return input
  return `${y}/${m}/${d}`
}
