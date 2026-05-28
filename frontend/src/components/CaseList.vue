<template>
  <el-container class="page2">
    <transition name="fade" @after-leave="redirect">
      <el-row
        class="row-table"
        type="flex"
        align="middle"
        justify="center"
        v-show="showMainContent"
      >
        <el-col class="searchField" :span="22" style="max-width: 1024px;">
          <el-input
            class="searchInput"
            v-model="query"
            size="small"
            @keyup.enter="search(query)"
            clearable="clearable"
            placeholder="請輸入編號或內容"
          ></el-input>
          <el-button
            class="searchButton"
            type="primary"
            size="small"
            @click="search(query)"
            >搜尋</el-button
          >
        </el-col>
        <el-col class="filterTags" :span="22" style="max-width: 1024px;">
          <div
            class="typeTag"
            v-for="(t, index) in types"
            size="mini"
            @click="selectType(t.id)"
            :class="{ tagSelected: t.id === selectedType }"
            :key="index + '-type'"
          >
            {{ t.text }}
          </div>
          <div class="clearTag" size="mini" @click="selectType()">
            <i class="fas fa-times-circle"></i>
          </div>
          <div class="break"></div>
          <div
            class="stateTag"
            v-for="(s, index) in states"
            size="mini"
            @click="selectState(s.id)"
            :class="{ tagSelected: s.id === selectedState }"
            :key="index + '-state'"
          >
            {{ s.text }}
          </div>
          <div class="clearTag" size="mini" @click="selectState()">
            <i class="fas fa-times-circle"></i>
          </div>
        </el-col>
        <el-col :span="22" style="max-width: 1024px;">
          <el-table
            v-loading="isLoadingTable"
            :data="tableData"
            @row-click="click"
            @sort-change="onSortChange"
            style="width: 100%"
          >
            <el-table-column prop="id" label="案件編號" sortable="custom" />
            <el-table-column prop="type" label="案件類型" sortable="custom" />
            <el-table-column prop="create_time" label="時間" sortable="custom" :formatter="formatDate" />
            <el-table-column prop="title" label="主旨" :formatter="formatTitle" />
            <el-table-column prop="state" label="處理進度" sortable="custom" />
          </el-table>
          <el-pagination
            layout="prev, pager, next"
            :total="totalCount"
            :page-size="perPage"
            :current-page="currentPage"
            @current-change="onPageChange"
            style="margin-top: 12px; justify-content: center; display: flex;"
          />
          <!-- <CardDetail :dialogVisible="dialogVisible"></CardDetail> -->
          <el-dialog title v-model="dialogVisible" @closed="closeDialog">
            <div class="upper-block">
              <div class="upper-block-bkg">
                <div class="case-content-type-header">
                  {{ selectedCaseDetails.type }}
                </div>
              </div>
            </div>
            <div class="case-content">
              <div class="case-content-type-body">
                案件類別：{{ selectedCaseDetails.type }}
              </div>
              <div class="case-content-title">
                案件標題：{{ selectedCaseDetails.title }}
              </div>
              <div class="case-content-date">
                時間：{{ selectedCaseDetails.create_time.split("-")[0] }} 年 {{ selectedCaseDetails.create_time.split("-")[1] }} 月 {{ selectedCaseDetails.create_time.split("-")[2] }} 日
              </div>
              <div
                class="case-content-location"
                v-if="selectedCaseDetails.location !== null"
              >
                地點：{{ selectedCaseDetails.location }}
              </div>
              <hr />
              <div class="case-content-details">案件內容：</div>
              <br />
              <div v-html="selectedCaseDetails.content"></div>
              <hr />
              <div
                v-if="selectedCaseDetails.state === '不受理' &amp;&amp; selectedCaseDetails.disapprove_info !== ''"
              >
                <div class="case-disapproved">案件不受理原因：</div>
                <br />
                <div class="disapprove-info">
                  {{ selectedCaseDetails.disapprove_info }}
                </div>
              </div>
              <div
                v-if="selectedCaseDetails.state !== '不受理' &amp;&amp; selectedCaseDetails.arranges.length !== 0"
              >
                <div class="arranges-title">案件處理進度：</div>
                <br />
                <div
                  class="case-content-arranges"
                  v-for="(arrange, index) in reverseCaseProcess"
                  :key="index"
                >
                  <hr v-if="index &gt; 0" />
                  <div class="arrange-title">
                    處理主旨： {{ arrange.title }}
                  </div>
                  <div class="arrange-time">
                    處理時間： {{ arrange.arrange_time }}
                  </div>
                  <div class="arrange-content" v-html="arrange.content"></div>
                </div>
              </div>
              <div style="text-align: center; display:block;"></div>
            </div>
            <template #footer>
              <div class="dialog-footer">
                <div class="footer-block">
                  <div class="content-state">
                    處理進度：{{ selectedCaseDetails.state }}
                  </div>
                </div>
              </div>
            </template>
          </el-dialog>
        </el-col>
      </el-row>
    </transition>
    <BottomGameDialog :title="dialogTitle"></BottomGameDialog>
  </el-container>
</template>

<script>
import BottomGameDialog from "./BottomGameDialog.vue";
import CardDetail from "./CardDetail.vue";

export default {
  name: "CaseList",
  components: { BottomGameDialog, CardDetail },
  data: function() {
    return {
      query: "",
      searched: false,
      showMainContent: false,
      dialogVisible: false,
      isDetailLoaded: false,
      selectedRow: null,
      mounted: false,
      // 取代 vue-tables-2：自管表格狀態，直接呼叫 /api/cases/vuetable
      tableData: [],
      totalCount: 0,
      currentPage: 1,
      perPage: 10,
      sortField: "id",
      sortAscending: "desc",
      selectedType: null,
      selectedState: null,
      types: [],
      states: [
        {
          id: "arranged",
          text: "處理中"
        },
        {
          id: "disapproved",
          text: "不受理"
        },
        {
          id: "closed",
          text: "已結案"
        }
      ],
      selectedCaseDetails: {
        id: 13,
        number: "000013",
        create_time: "2019-02-19",
        title: "台北101周邊交通亂象",
        content:
          "由（松廉路松智路口周邊）到（松智路）到（信義路五段）到（市府路），這段路，有很多計程車違規排班停等、自小客違規臨停、大客車併排停等上下客（加上計程車違規搗蛋，有時候一併就四排），車流常因上述違規打結，公車因上述違規無法停靠站，公車乘客因上述違規無法安全上下車等。\r\n\r\n松智路（世貿三館往101方向）本身就不寬，一排要違停，一排要左轉松廉路，就只剩中間車道可以行車，車流交織甚為嚴重。\r\n\r\n松廉路松智路口周邊也不時看到車輛因為車流交織而發生擦撞，已與市政單一陳情搞了好一陣子，行政單位都沒有打算認真看待此處的亂象。",
        location: "由松廉路松智路口周邊 到（松智路）到（信義路五段）到市府路",
        type: "交通運輸",
        state: "處理中",
        arranges: [],
        disapprove_info: ""
      },
      dialogTitle: [
        "在這裡，你可以看到對呱吉來說最重要的事情⋯⋯",
        "事情好多⋯⋯，但是我還是會努力做完的！"
      ],
    };
  },
  created() {
    if (this.$store.state.isMobile === true) {
      this.perPage = 8;
    }
  },
  mounted() {
    this.showMainContent = true;
    this.mounted = true;

    this.$store.dispatch("getTypeList").then(() => {
      let types = this.$store.state.types;
      let filterTypes = [];
      for (let key in types) {
        let type = { id: types[key]["id"], text: types[key]["name"] };
        filterTypes.push(type);
      }
      this.types = filterTypes;
    });
    let keyword = this.$route.query.keyword || null;
    let category = this.$route.query.category || null;

    if (keyword) {
      this.query = keyword;
    }

    if (category) {
      let type = this.$store.state.types.find(t => {
        return t.name == category;
      });
      this.selectedType = type ? type.id : null;
    }

    this.fetchCases();
  },
  methods: {
    // 取代 vue-tables-2：直接呼叫 /api/cases/vuetable，對應後端 limit/sort/ascending/query/page
    fetchCases() {
      this.$store.commit("setIsLoadingTable", true);
      this.$axios
        .get("/api/cases/vuetable", {
          params: {
            limit: this.perPage,
            sort: this.sortField,
            ascending: this.sortAscending,
            query: this.query,
            page: this.currentPage,
            type: this.selectedType,
            state: this.selectedState
          }
        })
        .then(response => {
          this.tableData = response.data.data;
          this.totalCount = response.data.count;
        })
        .catch(e => console.log(e))
        .finally(() => {
          this.$store.commit("setIsLoadingTable", false);
        });
    },
    formatDate(row) {
      if (!row.create_time) return "";
      const d = row.create_time.split("-");
      return `${d[0]}年${d[1]}月${d[2]}日`;
    },
    formatTitle(row) {
      const showLimit = this.$store.state.isMobile ? 10 : 18;
      const title = row.title || "";
      return title.length > showLimit ? title.substring(0, showLimit) + "..." : title;
    },
    onPageChange(page) {
      this.currentPage = page;
      this.fetchCases();
    },
    onSortChange({ prop, order }) {
      if (prop) this.sortField = prop;
      // element-plus: ascending / descending；對應後端 asc / desc
      this.sortAscending = order === "ascending" ? "asc" : "desc";
      this.fetchCases();
    },
    click: function(clickedRow) {
      let caseId = clickedRow.id;
      this.isDetailLoaded = false;
      const loading = this.$loading({
        lock: true,
        text: "案件資料讀取中",
        target: ".row-table",
        spinner: "el-icon-loading",
        background: "rgba(0, 0, 0, 0.7)"
      });
      this.$axios
        .get("/api/cases/" + caseId)
        .then(response => {
          this.selectedCaseDetails = response.data;
          return true;
        })
        .then(() => {
          this.dialogVisible = true;
          loading.close();
        })
        .catch(e => console.log(e))
        .finally(() => {
          const t = document.getElementsByClassName("case-content")[0];
          if (t) t.scrollTo(0, 0);
        });
    },
    closeDialog: function() {
      this.isDetailLoaded = false;
      this.selectedCaseDetails = {
        id: 0,
        number: "0",
        create_time: "",
        title: "",
        content: "",
        location: "",
        type: "",
        state: "",
        arranges: [],
        disapprove_info: ""
      };
    },
    toggleLeaveAnimation: function(destination) {
      this.showMainContent = false;
    },
    redirect: function() {
      let direction = this.$store.state.redirectTo;
      this.$router.push(direction);
    },
    search: function(query) {
      this.query = query;
      this.currentPage = 1;
      this.fetchCases();
    },
    selectType: function(typeId) {
      this.selectedType = typeId || null;
      this.currentPage = 1;
      this.fetchCases();
    },
    selectState: function(state) {
      this.selectedState = state || null;
      this.currentPage = 1;
      this.fetchCases();
    }
  },
  computed: {
    isLoadingTable() {
      return this.$store.state.isLoadingTable;
    },
    reverseCaseProcess() {
      return this.selectedCaseDetails.arranges.slice(0).reverse();
    }
  }
};
</script>

<style lang="sass" scoped>
@import '@/assets/css/style.sass'

.page2
  background-image: linear-gradient(#EFCACD, #DE8F95, #C480A2, #B69FC6, #A2CEE5, #FFFFFF)
  background-position: center
  background-size: contain
  background-repeat: no-repeat
  overflow: hidden
  height: 100%
  width: 100%
  flex-direction: column

.el-row
  width: 100%
  height: 100%

// el-row 在欄向（column）排列時，el-col 的 grid flex-basis（span 對應寬度）
// 會被當成高度，導致三個 :span=22 的欄橫向錯位。改為各欄滿寬、自動高度、
// 不依 grid basis 撐高，讓搜尋列／篩選列／表格由上而下堆疊。
.el-col
  flex: 0 0 auto
  width: 100%
  max-width: 100%
  height: auto
  display: flex
  // 欄本身在 row-table（欄向）內由上而下堆疊；欄內元素（搜尋框＋按鈕、
  // 一排可換行的篩選標籤）仍維持橫向排列，故 flex-direction 用預設 row。
  flex-direction: row
  flex-wrap: wrap
  align-items: center
  justify-content: center

.row-table
  flex: $flex_mainContentPart
  flex-direction: column
  // el-row 預設 flex-wrap: wrap；欄向容器一旦換行會把後續欄擠成「側邊新欄」，
  // 造成搜尋／篩選／表格橫向錯位。強制 nowrap 讓三者單純由上而下堆疊。
  flex-wrap: nowrap
  align-items: center
  justify-content: flex-start
  max-height: 80vh
  @media screen and (max-width: $break_small)
    flex: 8
.row-dialog
  flex: $flex_dialogPart
  @media screen and (max-width: $break_small)
    flex: 2
</style>
