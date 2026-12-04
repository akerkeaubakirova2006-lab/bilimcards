export interface StudyStats {
  total_cards_studied: number
  cards_due_today: number
  current_streak: number
  xp: number
  level: number
  retention_rate: number
}

export const useStudy = () => {
  const { fetchWithAuth } = useApi()

  const submitReview = async (cardId: string, rating: number) => {
    return await fetchWithAuth<{
      card_id: string
      rating: number
      interval_days: number
      stability: number
      next_review_date: string
      xp_earned: number
    }>('/study/review', {
      method: 'POST',
      body: {
        card_id: cardId,
        rating
      }
    })
  }

  const getDueCards = async () => {
    return await fetchWithAuth<any[]>('/study/due')
  }

  const getDeckDueCards = async (deckId: string) => {
    return await fetchWithAuth<any[]>(`/study/due-cards/${deckId}`)
  }

  const getStats = async (): Promise<StudyStats | null> => {
    try {
      return await fetchWithAuth<StudyStats>('/study/stats')
    } catch {
      return null
    }
  }

  const awardKidsXP = async (xp: number, city: string) => {
    try {
      return await fetchWithAuth<{ xp: number; level: number; gained: number }>('/study/kids-reward', {
        method: 'POST',
        body: { xp, city }
      })
    } catch {
      return null
    }
  }

  return {
    submitReview,
    getDueCards,
    getDeckDueCards,
    getStats,
    awardKidsXP
  }
}
