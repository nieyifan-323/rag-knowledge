<template>
    <aside class="panel">
        <section>
            <h3>① 文档入库</h3>
            <label>来源名称</label>
            <el-input
                v-model="source"
                class="doc-input"
                placeholder="如 leave_policy.md"
            />
            <label>文档内容</label>
            <el-input
                v-model="content"
                class="doc-textarea"
                type="textarea"
                :rows="12"
                resize="vertical"
                placeholder="把制度/FAQ 粘贴到这里，点击导入"
            />
            <el-button
                class="ingest-btn"
                type="primary"
                :disabled="loading"
                @click="sendDocument"
            >{{ loading ? '导入中…' : '导入知识库' }}</el-button>
        </section>
        <section>
            <h3>② 检索参数</h3>
            <label>TopK（召回片段数）：{{retrieval.topK}}</label>
            <input type="range" min="1" max="10" v-model.number="retrieval.topK" />

            <label>相似度阈值：{{retrieval.scoreThreshold.toFixed(2)}}</label>
            <input type="range" min="0" max="0.9" step="0.05" v-model.number="retrieval.scoreThreshold" />

            <p class="tip">
                阈值越高越"严谨"（答不上来就说找不到）；TopK 越大越"啰嗦"且更贵。
            </p>
        </section>
    </aside>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { ingestDoc } from '@/api'
import { useRetrievalStore } from '@/stores/retrieval.js'

const loading = ref(false)

const retrieval = useRetrievalStore()

// 文档名称
const source = ref('')
// 文档内容
const content = ref('')

const emit = defineEmits(['ingest'])

const sendDocument = async () => {
  if (!content.value.trim()) {
    ElMessage.warning('请输入文档内容')
    return
  }
  loading.value = true

  // 接口请求
  const { data } = await ingestDoc({ source: source.value, content: content.value })
  console.log(data)
  if (data.ok) {
    ElMessage.success(data.message)
    content.value = ''
    source.value = ''
    emit('ingest')
  } else {
    ElMessage.error(data.message)
  }
  loading.value = false
}
</script>

<style scoped>
.panel { background: #f7f8fa; border-radius: 8px; padding: 14px; overflow-y: auto; }
section { margin-bottom: 22px; }
h3 { font-size: 14px; margin: 0 0 10px; color: #1f2d3d; }
label { display: block; font-size: 12px; margin: 10px 0 4px; color: #555; }
input[type='range'] { width: 100%; }

/* el-input：对齐原有 32px 高度、5px 圆角、#d5d8dd 边框 */
.doc-input { width: 100%; }
.doc-input :deep(.el-input__wrapper) {
  padding: 1px 7px;
  border-radius: 5px;
  box-shadow: 0 0 0 1px #d5d8dd inset;
}
.doc-input :deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 1px #2f6fed inset;
}
.doc-input :deep(.el-input__inner) {
  font-size: 13px; font-family: inherit; color: #333;
}

/* el-input textarea：原 padding 7px、圆角 5px、13px 字号 */
.doc-textarea :deep(.el-textarea__inner) {
  padding: 7px;
  border-radius: 5px;
  box-shadow: 0 0 0 1px #d5d8dd inset;
  font-size: 13px; font-family: inherit; line-height: 1.5; color: #333;
}
.doc-textarea :deep(.el-textarea__inner:focus) {
  box-shadow: 0 0 0 1px #2f6fed inset;
}

/* el-button：复刻原按钮配色与禁用态 */
.ingest-btn {
  width: 100%; height: 34px; margin-top: 10px;
  border-radius: 5px; font-size: 13px;
  --el-button-bg-color: #2f6fed;
  --el-button-border-color: #2f6fed;
  --el-button-text-color: #fff;
  --el-button-hover-bg-color: #2a63d4;
  --el-button-hover-border-color: #2a63d4;
  --el-button-hover-text-color: #fff;
  --el-button-active-bg-color: #2756c9;
  --el-button-active-border-color: #2756c9;
  --el-button-active-text-color: #fff;
  --el-button-disabled-bg-color: #a9bfe8;
  --el-button-disabled-border-color: #a9bfe8;
  --el-button-disabled-text-color: #fff;
}
.tip { font-size: 12px; color: #888; line-height: 1.6; white-space: pre-wrap; }
</style>
