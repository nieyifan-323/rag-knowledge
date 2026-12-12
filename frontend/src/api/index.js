import axios from 'axios'

// 创建axios的实例
const http = axios.create({
    baseURL: '/api',
    timeout: 180000,
})

export const getHealth = () => http.get('/health')

export const ingestDoc = (data) => http.post('/ingest', data) 

// 流式接口调用方法
export async function chatStream(payload, handlers, controller) {
    // 发起请求
    const resp = await fetch('/api/chat/stream', {
        method: 'POST',
        body: JSON.stringify(payload),
        headers: {
            'Content-Type': 'application/json',
        },
        signal: controller.signal
    })

    if (!resp.ok) {
        throw new Error(`请求失败，状态码：${resp.status}`)
    }
    if (!resp.body) {
        throw new Error('响应体为空')
    }
    // 创建一个读取器
    const reader = resp.body.getReader()
    // 创建一个解码器
    const decoder = new TextDecoder()
    let buffer = ''
    while(true) {
        const { done, value } = await reader.read()
        if (done) break
        buffer += decoder.decode(value, { stream: true })
        const frames = buffer.split('\n\n')
        buffer = frames.pop()
        for (const frame of frames) {
            let event = ''
            const dataLines = []
            for (const line of frame.split('\n')) {
                if (line.startsWith('event:')) {
                    event = line.slice(6).trim()
                } else if (line.startsWith('data:')) {
                    dataLines.push(line.slice(5).trim())
                }
            }
            if (!dataLines.length) continue

            const raw = dataLines.join('\n')
            const data = JSON.parse(raw)
            console.log(data, 'data')
            if (event === 'sources') {
                handlers.onSources(data.sources || [])
            } else if (event === 'token') {
                handlers.onContent(data.content || '')
            } else if (event === 'error') {
                handlers.onError(data.message || '')
            } else if (event === 'done') {
                handlers.onDone(data)
            }
        }
    }
}