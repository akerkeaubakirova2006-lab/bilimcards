export interface Deck {
  id: string
  user_id: string
  title: string
  description?: string
  source_type: string
  language: string
  difficulty: string
  audience: string
  is_public: boolean
  card_count: number
  created_at: string
}

export interface Card {
  id: string
  deck_id: string
  front: string
  back: string
  hint?: string
  front_audio_url?: string
  back_audio_url?: string
  image_url?: string
  position: number
}

export const useDeck = () => {
  const { fetchWithAuth } = useApi()

  const fetchMyDecks = async (): Promise<Deck[]> => {
    try {
      return await fetchWithAuth<Deck[]>('/decks')
    } catch {
      return []
    }
  }

  const fetchPublicDecks = async (params: { language?: string; audience?: string; search?: string } = {}): Promise<Deck[]> => {
    const query = new URLSearchParams()
    if (params.language) query.append('language', params.language)
    if (params.audience) query.append('audience', params.audience)
    if (params.search) query.append('search', params.search)
    return await fetchWithAuth<Deck[]>(`/decks/public?${query.toString()}`)
  }

  const getDeck = async (id: string): Promise<Deck> => {
    return await fetchWithAuth<Deck>(`/decks/${id}`)
  }

  const createDeck = async (deckData: Partial<Deck>): Promise<Deck> => {
    return await fetchWithAuth<Deck>('/decks', {
      method: 'POST',
      body: deckData
    })
  }

  const getDeckCards = async (deckId: string): Promise<Card[]> => {
    return await fetchWithAuth<Card[]>(`/cards/deck/${deckId}`)
  }

  const addCardsBatch = async (deckId: string, cards: Array<{ front: string; back: string; hint?: string }>): Promise<Card[]> => {
    return await fetchWithAuth<Card[]>(`/cards/deck/${deckId}/batch`, {
      method: 'POST',
      body: cards
    })
  }

  return {
    fetchMyDecks,
    fetchPublicDecks,
    getDeck,
    createDeck,
    getDeckCards,
    addCardsBatch
  }
}
