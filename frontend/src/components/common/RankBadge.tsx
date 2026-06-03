function rankColor(rank: string): { bg: string; fg: string } {
  const junior = ['Рекрут', 'Солдат', 'Старший солдат',
                  'Молодший сержант', 'Сержант', 'Старший сержант', 'Головний сержант',
                  'Штаб-сержант', 'Майстер-сержант', 'Старший майстер-сержант', 'Головний майстер-сержант']
  const officer = ['Молодший лейтенант', 'Лейтенант', 'Старший лейтенант', 'Капітан']
  const senior = ['Майор', 'Підполковник', 'Полковник']
  const general = ['Бригадний генерал', 'Генерал-майор', 'Генерал-лейтенант', 'Генерал']
  if (junior.includes(rank))   return { bg: '#1a2a4a', fg: '#6B9FD4' }
  if (officer.includes(rank))  return { bg: '#1a3020', fg: '#4CAF50' }
  if (senior.includes(rank))   return { bg: '#3d2e00', fg: '#F39200' }
  if (general.includes(rank))  return { bg: '#3d1a1a', fg: '#E53935' }
  return { bg: '#2a2718', fg: '#A89F8C' }
}

export default function RankBadge({ rank }: { rank: string }) {
  const c = rankColor(rank)
  return (
    <span className="badge" style={{ backgroundColor: c.bg, color: c.fg }}>
      {rank}
    </span>
  )
}
