<template>
    <section class="chat">
        <div class="chat-head">
            <div class="presets">
                <span class="label">快捷提问：</span>
                <el-button
                    v-for="p in presets"
                    :key="p"
                    class="preset"
                    @click="usePreset(p)"
                >{{ p }}</el-button>
            </div>
            <el-button link class="clear" @click="clearAll">清空对话</el-button>
        </div>
        <div ref="bodyRef" class="chat-body">
            <div class="empty" v-if="!messages.length">
                左侧导入知识库文档后，在右侧提问试试（支持 SSE 逐字输出）
            </div>
            <div v-for="(m, i) in messages" :class="['msg', m.role]" :key="i">
               <div class="role">{{ m.role === 'user' ? '我' : '知识库助手' }}</div>
               <div class="bubble">
                {{ m.content }}<span v-if="m.streaming" class="cursor">▍</span>
                <div v-if="m.sources && m.sources.length" class="sources">
                  <div class="src-title">参考资料 （{{m.sources.length}} 条）</div>
                  <div v-for="(s, sidx) in m.sources" :key="sidx" class="src">
                     [{{sidx + 1}}] {{s.source}} · 第 {{sidx}} 段 · 相似度 {{s.score}}
                     <div class="src-text">
                      {{s.text.slice(0, 120)}}...
                     </div>
                  </div>
                  <div v-if="m.error" class="err">{{m.error}}</div>
                </div>
               </div>
            </div>
        </div>
        <div class="chat-input">
            <el-input
                v-model="inputText"
                class="chat-textarea"
                type="textarea"
                :rows="3"
                resize="none"
                placeholder="输入你的问题，Enter 发送，Shift+Enter 换行"
            />
            <div class="actions">
                <el-button
                    @click="sendMessage"
                    class="send-btn"
                    type="primary"
                    :disabled="loading"
                    >{{ loading ? '生成中…' : '发送' }}</el-button>
                <el-button v-if="loading" class="stop-btn" @click="stop">停止</el-button>
            </div>
        </div>
    </section>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'
import { chatStream } from '@/api'
import { useRetrievalStore } from '@/stores/retrieval.js'

// 快捷提问
const presets = [
  '年假怎么计算？',
  '差旅住宿标准是多少？',
  '报销超过多久就不能报了？',
  '公司食堂几点开饭？'        // ← 知识库外的问题，用来演示阈值与幻觉抑制
]

const loading = ref(false)

// 对话内容
const retrieval = useRetrievalStore()
let controller
const inputText = ref('')
const messages = ref([])
const sendMessage = async () => {
  const question = inputText.value.trim()
  if (!question || loading.value) return
  // 用户的提问
  messages.value.push(reactive({
    role: "user",
    content: question
  }))
  // ai回答
  const aiMessage = reactive({
    role: 'assistant',
    content: '',
    streaming: true,
    sources: [],
    error: ''
  })
  messages.value.push(aiMessage)
  loading.value = true
  
  // 调用接口拿到流式响应
  controller = new AbortController()

  try {
    await chatStream({ 
      question: inputText.value,
      top_k: retrieval.topK,
      score_threshold: retrieval.scoreThreshold,
    }, {
      onSources: (sources) => {
        aiMessage.sources = sources
      },
      onContent: (content) => {
        console.log(content, 'content')
        aiMessage.content += content
      },
      onError: (err) => {
        aiMessage.error = err
      },
      onDone: () => {
        aiMessage.streaming = false
      }
    }, controller)
  } finally {
    aiMessage.streaming = false
    loading.value = false
    inputText.value = ''
  }
}

const bodyRef = ref(null)
const scrollBottom = () => {
  if (bodyRef.value) {
    // 手动进行置底操作
    bodyRef.value.scrollTop = bodyRef.value.scrollHeight
  }
}
watch(
  messages,
  () => scrollBottom(),
  { deep: true }
)

// 停止流式对话
const stop = () => {
  controller.abort()
}

// 快捷入口
const usePreset = (text) => {
  inputText.value = text
}

// 清空对话
const clearAll = () => {
  messages.value = []
}
</script>

<style scoped>
.chat { background: #fff; border-radius: 8px; display: flex; flex-direction: column; overflow: hidden; }
.chat-head { display: flex; justify-content: space-between; align-items: center; padding: 10px 14px; border-bottom: 1px solid #eee; flex-wrap: wrap; gap: 8px; }
.presets { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.label { font-size: 12px; color: #888; }
/* el-button：保持原胶囊样式 */
.presets .el-button + .el-button { margin-left: 0; }
.preset {
  height: auto; line-height: 1;
  padding: 3px 9px; border-radius: 12px; font-size: 12px;
  --el-button-bg-color: #f7f8fa;
  --el-button-border-color: #d5d8dd;
  --el-button-text-color: #333;
  --el-button-hover-bg-color: #fff;
  --el-button-hover-border-color: #2f6fed;
  --el-button-hover-text-color: #2f6fed;
  --el-button-active-bg-color: #fff;
  --el-button-active-border-color: #2f6fed;
  --el-button-active-text-color: #2f6fed;
}
.clear {
  height: auto; padding: 0; font-size: 12px;
  --el-button-text-color: #999;
  --el-button-hover-text-color: #2f6fed;
}
.chat-body { flex: 1; overflow-y: auto; padding: 16px; }
.empty { text-align: center; color: #aaa; font-size: 13px; margin-top: 60px; }
.msg { margin-bottom: 16px; display: flex; flex-direction: column; }
.msg.user { align-items: flex-end; }
.role { font-size: 11px; color: #999; margin-bottom: 4px; }
.bubble {
  max-width: 78%; padding: 10px 13px; border-radius: 10px; font-size: 14px;
  line-height: 1.7; white-space: pre-wrap; word-break: break-word;
  background: #f2f6ff; border: 1px solid #dce6ff;
}
.msg.user .bubble { background: #2f6fed; color: #fff; border-color: #2f6fed; }
.cursor { animation: blink 1s steps(2) infinite; }
@keyframes blink { 50% { opacity: 0; } }
.sources { margin-top: 10px; border-top: 1px dashed #d5d8dd; padding-top: 8px; font-size: 12px; color: #666; }
.src-title { font-weight: bold; margin-bottom: 4px; }
.src { margin-bottom: 5px; }
.src-text { color: #999; font-size: 11px; }
.err { margin-top: 8px; color: #d93025; font-size: 12px; }
.chat-input { border-top: 1px solid #eee; padding: 10px 14px; }
.chat-textarea :deep(.el-textarea__inner) {
  padding: 9px;
  border-radius: 6px;
  box-shadow: 0 0 0 1px #d5d8dd inset;
  font-size: 14px; font-family: inherit; line-height: 1.5; color: #333;
}
.chat-textarea :deep(.el-textarea__inner:focus) {
  box-shadow: 0 0 0 1px #2f6fed inset;
}
.actions { margin-top: 8px; display: flex; gap: 8px; }
.actions .el-button + .el-button { margin-left: 0; }
.send-btn {
  height: 32px; padding: 7px 18px;
  border-radius: 6px; font-size: 13px;
  --el-button-bg-color: #2f6fed;
  --el-button-border-color: #2f6fed;
  --el-button-text-color: #fff;
  --el-button-hover-bg-color: #2a63d4;
  --el-button-hover-border-color: #2a63d4;
  --el-button-hover-text-color: #fff;
  --el-button-active-bg-color: #2756c9;
  --el-button-active-border-color: #2756c9;
  --el-button-active-text-color: #fff;
  --el-button-disabled-bg-color: #2f6fed;
  --el-button-disabled-border-color: #2f6fed;
  --el-button-disabled-text-color: #fff;
}
.send-btn.is-disabled { opacity: .6; }
.stop-btn {
  height: 32px; padding: 7px 18px;
  border-radius: 6px; font-size: 13px;
  --el-button-bg-color: #f7f8fa;
  --el-button-border-color: #d5d8dd;
  --el-button-text-color: #333;
  --el-button-hover-bg-color: #fff;
  --el-button-hover-border-color: #2f6fed;
  --el-button-hover-text-color: #2f6fed;
  --el-button-active-bg-color: #fff;
  --el-button-active-border-color: #2f6fed;
  --el-button-active-text-color: #2f6fed;
}
</style>
