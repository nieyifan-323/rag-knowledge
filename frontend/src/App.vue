<template>
  <div class="layout">
    <header class="topbar">
      <h1>企业知识库 RAG 问答系统</h1>
      <div class="status" v-if="health">
        <span>模型：{{ health.llm_model }}</span>
        <span>Embedding：{{ health.embedding_model }}（{{health.embedding_dim}} 维）</span>
        <span>
          Milvus：{{ health.milvus_ok ? '已连接' : '未连接' }}
          （{{ health.milvus_rows }} 条）
        </span>
      </div>
      <div class="status error" v-else>后端未启动或无法访问：请检查</div>
    </header>
    <main class="main">
      <!-- 左：文档导入 -->
      <DocPanel @ingest="loadHealth" />
      <!-- 右：对话 -->
      <ChatWindow />
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { getHealth } from './api/index.js'
import DocPanel from './components/DocPanel.vue'
import ChatWindow from './components/ChatWindow.vue'

const health = ref(false)

const loadHealth = async () => {
  const { data } = await getHealth()
  console.log(data)
  health.value = data
}

onMounted(() => {
  loadHealth()
})
</script>

<style>
  * { margin: 0; padding: 0; box-sizing: border-box; }
</style>
<style scoped>
.layout { height: 100vh; display: flex; flex-direction: column; font-family: "Microsoft YaHei", sans-serif; background: #f2f4f7; }
.topbar { padding: 12px 20px; background: #1f2d3d; color: #fff; display: flex; align-items: center; gap: 24px; flex-wrap: wrap; }
.topbar h1 { font-size: 18px; margin: 0; }
.status { display: flex; gap: 16px; font-size: 12px; opacity: .9; flex-wrap: wrap; }
.status .bad { color: #ffb4b4; }
.status.error { color: #ffb4b4; }
.main { flex: 1; display: grid; grid-template-columns: 320px 1fr; gap: 12px; padding: 12px; overflow: hidden; }
</style>
