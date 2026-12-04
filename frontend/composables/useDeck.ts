export interface Deck {
  id: string
  user_id: string
  title: string
  description?: string
  source_type: string
  language: string
  difficulty: number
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
  extra_fields?: { example?: string; explanation?: string } | null
  position: number
}

export const useDeck = () => {
  const { fetchWithAuth } = useApi()

  const fetchMyDecks = async (): Promise<Deck[]> => {
    return await fetchWithAuth<Deck[]>('/decks')
  }

  const fetchPublicDecks = async (params: { language?: string; audience?: string; search?: string } = {}): Promise<Deck[]> => {
    const query = new URLSearchParams()
    if (params.language) query.append('language', params.language)
    if (params.audience) query.append('audience', params.audience)
    if (params.search) query.append('search', params.search)
    const qs = query.toString()
    return await fetchWithAuth<Deck[]>(qs ? `/decks/public?${qs}` : '/decks/public')
  }

  const getDeck = async (id: string): Promise<Deck> => {
    return await fetchWithAuth<Deck>(`/decks/${id}`)
  }

  const createDeck = async (deckData: {
    title: string
    description?: string
    source_type?: string
    language?: string
    difficulty?: number
    audience?: string
    is_public?: boolean
    cards?: Array<Pick<Card, "front" | "back" | "hint" | "extra_fields">>
  }): Promise<Deck> => {
    return await fetchWithAuth<Deck>('/decks', {
      method: 'POST',
      body: deckData
    })
  }

  const deleteDeck = async (id: string): Promise<void> => {
    await fetchWithAuth(`/decks/${id}`, { method: 'DELETE' })
  }

  const getDeckCards = async (deckId: string): Promise<Card[]> => {
    return await fetchWithAuth<Card[]>(`/cards/deck/${deckId}`)
  }

  const addCard = async (
    deckId: string,
    card: { front: string; back: string; hint?: string; extra_fields?: Record<string, any> }
  ): Promise<Card> => {
    return await fetchWithAuth<Card>(`/cards/deck/${deckId}`, {
      method: 'POST',
      body: card
    })
  }

  const addCardsBatch = async (
    deckId: string,
    cards: Array<{ front: string; back: string; hint?: string; extra_fields?: Record<string, any> }>
  ): Promise<Card[]> => {
    return await fetchWithAuth<Card[]>(`/cards/deck/${deckId}/batch`, {
      method: 'POST',
      body: cards
    })
  }

  const deleteCard = async (cardId: string): Promise<void> => {
    await fetchWithAuth(`/cards/${cardId}`, { method: 'DELETE' })
  }

  return {
    fetchMyDecks,
    fetchPublicDecks,
    getDeck,
    createDeck,
    deleteDeck,
    getDeckCards,
    addCard,
    addCardsBatch,
    deleteCard
  }
}
