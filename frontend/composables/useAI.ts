export interface GeneratedCard {
  front: string
  back: string
  hint?: string
  example?: string
  explanation?: string
}

export interface DeckGenerationResponse {
  title: string
  description: string
  target_audience: string
  cards: GeneratedCard[]
}

export const useAI = () => {
  const { fetchWithAuth } = useApi()

  const generateFromText = async (payload: {
    text: string
    mode?: string
    language?: string
    card_count?: number
    target_audience?: string
  }): Promise<DeckGenerationResponse> => {
    return await fetchWithAuth<DeckGenerationResponse>('/ai/generate-cards', {
      method: 'POST',
      body: payload
    })
  }

  const generateFromFile = async (file: File, options: {
    mode?: string
    language?: string
    card_count?: number
    target_audience?: string
  }): Promise<DeckGenerationResponse> => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('mode', options.mode || 'academic')
    formData.append('language', options.language || 'ru')
    formData.append('card_count', String(options.card_count || 10))
    formData.append('target_audience', options.target_audience || 'student')

    return await fetchWithAuth<DeckGenerationResponse>('/upload/document', {
      method: 'POST',
      body: formData
    })
  }

  return {
    generateFromText,
    generateFromFile
  }
}
