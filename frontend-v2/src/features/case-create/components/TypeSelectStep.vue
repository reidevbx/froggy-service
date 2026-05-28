<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { useMetaStore } from '@/stores/meta'

const props = defineProps<{
  modelValue: number | null
}>()
const emit = defineEmits<{
  'update:modelValue': [value: number]
  next: []
}>()

const meta = useMetaStore()
const { types } = storeToRefs(meta)
void meta.fetchTypes()

function pick(id: number) {
  emit('update:modelValue', id)
  emit('next')
}
</script>

<template>
  <section class="space-y-4">
    <p class="text-sm text-neutral-700">請選擇您的案件屬於哪個類別。我們會依此分派處理單位。</p>
    <div class="grid grid-cols-2 sm:grid-cols-3 gap-3">
      <button
        v-for="t in types"
        :key="t.id"
        type="button"
        class="rounded-xl bg-white/80 ring-1 ring-white/60 p-4 text-left transition hover:bg-primary-50 hover:ring-primary-300 cursor-pointer"
        :class="props.modelValue === t.id ? 'bg-primary-100 ring-primary-400' : ''"
        @click="pick(t.id)"
      >
        <div class="text-base font-semibold text-primary-800">{{ t.name }}</div>
      </button>
    </div>
  </section>
</template>
