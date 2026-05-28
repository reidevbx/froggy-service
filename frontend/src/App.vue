<template lang="html">
  <div class="container" v-if="!inLineApp">
    <ThemeSong v-if="!ismobile"/>
    <router-view/>
  </div>
</template>

<script>
import InApp from 'detect-inapp'
import ThemeSong from '@/components/ThemeSong.vue'

export default {
  name: 'App',
  components: { ThemeSong },
  data: () => ({
    ismobile: false,
    inLineApp: false
  }),
  created () {
    // 缺圖（如已關閉的 GCS 素材 403）時隱藏 <img>，避免破圖 icon。
    // capture 階段全域攔截，涵蓋所有現有與未來的圖片。
    window.addEventListener('error', (e) => {
      const el = e.target
      if (el && el.tagName === 'IMG') {
        el.style.visibility = 'hidden'
      }
    }, true)

    const inapp = new InApp(navigator.userAgent || navigator.vendor || window.opera)
    this.ismobile = inapp.isMobile
    if (inapp.ua.indexOf('Edge') > -1) {
      this.$store.commit('setBrowser', 'edge')
    } else if (inapp.ua.indexOf('Trident') > -1 || inapp.ua.indexOf('MSIE') > -1) {
      this.$store.commit('setBrowser', 'ie')
    } else {
      this.$store.commit('setBrowser', inapp.browser)
    }
    if (inapp.isMobile) {
      this.$store.commit('setIsMobile', true)
      if (inapp.isInApp === true) {
        if (inapp.browser === 'line') {
          location.href = 'home?openExternalBrowser=1'
          this.inLineApp = true
        }
        this.$store.commit('setIsInApp', true)
      }
    } else {
      this.$store.commit('setIsMobile', false)
    }

    if (this.$store.state.types.length === 0 || this.$store.state.regions.length === 0) {
      this.$store.dispatch('getRegionsList')
      this.$store.dispatch('getTypeList')
    }
    this.$store.dispatch("getMarqueeMessages");
  }
}
</script>

<style lang="sass">
@import '@/assets/css/style.sass'
</style>
