<template>
  <div class="favorite-page">
    <div class="page-header">
      <div class="header-left">
        <el-button v-if="showBack" class="back-btn" :icon="ArrowLeft" circle @click="goBack" />
        <div>
          <h2>我的收藏</h2>
          <p>已收藏 {{ list.length }} 个充电站，一键快速预约</p>
        </div>
      </div>
      <el-button type="primary" @click="$router.push('/station')">去发现更多站点</el-button>
    </div>

    <el-row :gutter="18" v-loading="loading">
      <el-col :xs="24" :sm="12" :lg="8" v-for="s in list" :key="s.id">
        <el-card class="fav-card" shadow="hover">
          <div class="card-head">
            <span class="card-name">{{ s.name }}</span>
            <el-tag size="small" :type="s.type === '快充' ? 'danger' : 'success'" effect="plain">{{ s.type }}</el-tag>
          </div>
          <div class="card-addr">{{ s.address }}</div>
          <div class="card-row">
            <span>空闲 {{ s.freePiles }}/{{ s.totalPiles }}</span>
            <span>￥{{ s.price }}/度</span>
          </div>
          <el-progress :percentage="s.freeRate" :stroke-width="6"
            :color="s.freeRate > 50 ? '#67c23a' : '#e6a23c'" />
          <div class="card-ops">
            <el-button type="primary" :disabled="s.freePiles === 0" @click="$router.push(`/reserve/${s.id}`)">预约</el-button>
            <el-button type="danger" plain @click="remove(s)">取消收藏</el-button>
          </div>
        </el-card>
      </el-col>
      <el-col :span="24" v-if="!loading && list.length === 0">
        <el-empty description="还没有收藏任何站点">
          <el-button type="primary" @click="$router.push('/station')">去看看附近充电站</el-button>
        </el-empty>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { favoriteApi } from '../../api'

const router = useRouter()
const route = useRoute()
// 仅从首页快捷功能进入时显示返回按钮；侧边栏菜单进入不显示
const showBack = computed(() => route.query.from === 'home')
const goBack = () => router.push('/home')

const loading = ref(false)
const list = ref([])

const load = async () => {
  loading.value = true
  try {
    const res = await favoriteApi.list()
    if (res.code === 200) list.value = res.data
  } finally {
    loading.value = false
  }
}

const remove = async (s) => {
  const res = await favoriteApi.remove(s.id)
  if (res.code === 200) {
    ElMessage.success('已取消收藏')
    load()
  }
}

onMounted(load)
</script>

<style scoped>
.favorite-page { padding: 4px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 18px; }
.header-left { display: flex; align-items: center; gap: 12px; }
.back-btn { flex-shrink: 0; margin-top: 2px; }
.page-header h2 { margin: 0 0 8px; font-size: 22px; color: var(--text); }
.page-header p { margin: 0; font-size: 13px; color: var(--text-muted); }
.fav-card { border-radius: var(--radius-lg); margin-bottom: 18px; }
.card-head { display: flex; justify-content: space-between; align-items: center; }
.card-name { font-size: 16px; font-weight: 600; color: var(--text); }
.card-addr { font-size: 13px; color: var(--text-muted); margin: 8px 0 12px; }
.card-row { display: flex; justify-content: space-between; font-size: 13px; color: var(--text-sub); margin-bottom: 10px; }
.card-ops { display: flex; gap: 8px; margin-top: 16px; }
.card-ops .el-button { flex: 1; margin: 0; }
</style>
