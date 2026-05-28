<script setup lang="ts">
import { computed, ref } from 'vue'

// 隱私權政策 modal：沿用舊版條文內容，介面改為「滾動到底才能按同意」的 UX
// （避免使用者不讀直接按同意）。

const props = defineProps<{
  modelValue: boolean
}>()

const emit = defineEmits<{
  'update:modelValue': [value: boolean]
  agree: []
  disagree: []
}>()

const open = computed({
  get: () => props.modelValue,
  set: (v) => emit('update:modelValue', v),
})

const reachedBottom = ref(false)

function onScroll(e: Event) {
  const t = e.target as HTMLElement
  if (t.scrollTop + t.clientHeight >= t.scrollHeight - 24) {
    reachedBottom.value = true
  }
}
</script>

<template>
  <UModal
    v-model:open="open"
    :ui="{ content: 'max-w-2xl' }"
    title="台北市議員邱威傑市民服務系統使用說明及隱私權政策"
    :close="false"
  >
    <template #body>
      <div
        class="max-h-[60vh] overflow-y-auto pr-2 text-sm leading-relaxed space-y-3 text-neutral-800"
        @scroll="onScroll"
      >
        <p>
          「選服魔鏡號」邱威傑市民服務系統（以下簡稱本網站）係為台北市議員邱威傑及其所屬團隊（以下簡稱本團隊）開發、維護及所有，範圍包含本網站之所有圖片、文字、動畫、音訊、影片及外觀設計、互動模式、服務流程等。
        </p>
        <h3 class="font-bold text-primary-800 mt-2">資訊蒐集說明</h3>
        <p>
          本網站會於您瀏覽時，依據您所進行的行為蒐集所輸入的案件資訊、個人資訊、附件檔案等，並儲存使用者紀錄以供聯絡服務使用。使用者個人資料之使用、處理期限，至您主動向本團隊提交終止服務通知為止（非指結案通知）。其目的為進行後續追蹤、所有服務案件總體分析（包含處理時間、案件類型、負責局處）之用，以利提供台北市民更好的市政體驗與提出台北市政府具體改善建議。
        </p>
        <p>
          本網站承諾相關資料均依原來所說明的使用目的和範圍，除非事先說明、或依照相關法律規定，否則本網站不會將使用者個人資料提供給第三人、或移作其他目的使用。
        </p>
        <p>
          本網站會記錄使用者上站的 IP 位址、及在網站內瀏覽活動等資料，但這些資料僅供本團隊內部作網站流量和網路行為調查的總量分析，不會授予本團隊以外之任意第三人。
        </p>
        <p>在下列情況下本團隊有可能會提供使用者個人資料給相關公機關，或主張其權利受侵害並向本團隊提示司法機關正式文件之第三人：</p>
        <ul class="list-disc pl-6 space-y-1">
          <li>基於法律之規定，或受司法機關與其他政府機關基於法定程序的要求。</li>
          <li>在緊急情況下為維護第三人的合法權益。</li>
          <li>為維護本網站的正常運作。</li>
          <li>使用者有任何違反政府法令或本網站使用條款的情形。</li>
        </ul>
        <h3 class="font-bold text-primary-800 mt-2">資訊處理公開說明</h3>
        <p>
          本網站實踐「透明監督」理念，將本團隊依使用者委託、請求、陳情之內容進行服務後去除隱私資訊後公開。下列內容皆不會向本團隊以外之第三人呈現：
        </p>
        <ul class="list-disc pl-6 space-y-1">
          <li>足以辨識使用者個人、案件關係人、所屬團體、機關、身分之資訊。</li>
          <li>使用者所上載的案件附件。</li>
          <li>使用者所登錄僅供本團隊聯絡之用的個人資訊。</li>
        </ul>
        <p>
          本團隊有權對於顯非一般、通常能達成之情事、違背善良風俗，或顯屬惡意濫用本服務之使用者所提供內容不予處理。
        </p>
        <h3 class="font-bold text-primary-800 mt-2">準據法與管轄法院</h3>
        <p>
          本使用條款之解釋與適用，以及與本使用條款有關的爭議，均依照中華民國法律予以處理。因本使用條款或使用本網站而引發任何求償或訴訟，您同意台灣台北地方法院有專屬管轄權。
        </p>
      </div>
    </template>
    <template #footer>
      <div class="flex justify-end gap-2 w-full">
        <UButton
          variant="ghost"
          color="neutral"
          @click="emit('disagree'); emit('update:modelValue', false)"
        >
          不同意
        </UButton>
        <UButton
          color="primary"
          :disabled="!reachedBottom"
          @click="emit('agree'); emit('update:modelValue', false)"
        >
          {{ reachedBottom ? '我已閱讀並同意' : '請滾動到底' }}
        </UButton>
      </div>
    </template>
  </UModal>
</template>
