import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useRetrievalStore = defineStore('retrieval', () => {
    const topK = ref(4)
    const scoreThreshold = ref(0.3)

    return { topK, scoreThreshold }
})