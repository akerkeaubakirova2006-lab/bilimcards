export interface GeneratedCard {
  front: string
  back: string
  hint?: string
  example?: string
  explanation?: string
}

export interface DeckGenerationResponse {
  deck_id?: string
  saved?: boolean
  title: string
  description: string
  target_audience: string
  cards: GeneratedCard[]
}

export const useAI = () => {
  const { fetchWithAuth } = useApi()

  const generateFromText = async (payload: {
    text: string
    title?: string
    mode?: string
    language?: string
    card_count?: number
    target_audience?: string
    save_to_db?: boolean
  }): Promise<DeckGenerationResponse> => {
    return await fetchWithAuth<DeckGenerationResponse>('/ai/generate-cards', {
      method: 'POST',
      body: {
        save_to_db: true,
        ...payload
      }
    })
  }

  const generateFromFile = async (file: File, options: {
    mode?: string
    language?: string
    card_count?: number
    target_audience?: string
    save_to_db?: boolean
  }): Promise<DeckGenerationResponse> => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('mode', options.mode || 'academic')
    formData.append('language', options.language || 'ru')
    formData.append('card_count', String(options.card_count || 10))
    formData.append('target_audience', options.target_audience || 'student')
    formData.append('save_to_db', String(options.save_to_db ?? true))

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
