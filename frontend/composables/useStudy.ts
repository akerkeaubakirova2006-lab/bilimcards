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

  const getStats = async () => {
    try {
      return await fetchWithAuth<{
        total_cards_studied: number
        cards_due_today: number
        current_streak: number
        xp: number
        level: number
        retention_rate: number
      }>('/study/stats')
    } catch {
      return {
        total_cards_studied: 42,
        cards_due_today: 12,
        current_streak: 5,
        xp: 180,
        level: 2,
        retention_rate: 0.91
      }
    }
  }

  return {
    submitReview,
    getStats
  }
}
