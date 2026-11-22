import { it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { Dashboard } from '../pages/Dashboard'

const FIXTURE_PAGE_1 = {
  total: 3,
  page: 1,
  page_size: 200,
  results: [
    { id: 1, season: 'DJF', year: 2010, period_start: '2010-01-01', sst_total: 26.5, oni: 1.4,  source: 'TEST' },
    { id: 2, season: 'JJA', year: 2015, period_start: '2015-07-01', sst_total: 28.0, oni: -0.7, source: 'TEST' },
    { id: 3, season: 'DJF', year: 2020, period_start: '2020-01-01', sst_total: 27.0, oni: 0.2,  source: 'TEST' },
  ],
}

const FIXTURE_FILTERED = {
  total: 1,
  page: 1,
  page_size: 200,
  results: [
    { id: 2, season: 'JJA', year: 2015, period_start: '2015-07-01', sst_total: 28.0, oni: -0.7, source: 'TEST' },
  ],
}

beforeEach(() => {
  vi.restoreAllMocks()
})

function mockFetch(payload: object) {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockResolvedValue({
      ok: true,
      json: async () => payload,
    })
  )
}

it('affiche les statistiques après chargement', async () => {
  mockFetch(FIXTURE_PAGE_1)
  render(<Dashboard />)

  await waitFor(() => {
    expect(screen.getByText('Dernière observation')).toBeInTheDocument()
    expect(screen.getByText('Phase actuelle')).toBeInTheDocument()
    expect(screen.getByText('Observations')).toBeInTheDocument()
  })
})

it('affiche un indicateur de chargement', async () => {
  vi.stubGlobal('fetch', vi.fn(() => new Promise(() => {})))
  render(<Dashboard />)
  expect(screen.getByText(/chargement/i)).toBeInTheDocument()
})

it("affiche un message d'erreur si l'API est inaccessible", async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn().mockRejectedValue(new Error('Network Error'))
  )
  render(<Dashboard />)
  await waitFor(() => {
    expect(screen.getByText(/impossible de charger/i)).toBeInTheDocument()
  })
})

it('envoie une nouvelle requête fetch quand la période change', async () => {
  const fetchMock = vi.fn().mockResolvedValue({
    ok: true,
    json: async () => FIXTURE_FILTERED,
  })
  vi.stubGlobal('fetch', fetchMock)

  render(<Dashboard />)
  await waitFor(() => screen.getByText('Observations'))

  const callsBefore = fetchMock.mock.calls.length

  const startInput = screen.getByLabelText('Du')
  fireEvent.change(startInput, { target: { value: '2014-01-01' } })

  await waitFor(() => {
    expect(fetchMock.mock.calls.length).toBeGreaterThan(callsBefore)
  })
})

it('affiche "Aucune observation" quand la période ne contient pas de données', async () => {
  mockFetch({ total: 0, page: 1, page_size: 200, results: [] })
  render(<Dashboard />)
  await waitFor(() => {
    expect(screen.getByText(/aucune observation/i)).toBeInTheDocument()
  })
})

it('[FONCTIONNEL 3] les valeurs affichées se mettent à jour quand la période change', async () => {
  const fetchMock = vi.fn()
    .mockResolvedValueOnce({ ok: true, json: async () => FIXTURE_PAGE_1 })
    .mockResolvedValue({ ok: true, json: async () => FIXTURE_FILTERED })

  vi.stubGlobal('fetch', fetchMock)
  render(<Dashboard />)

  await waitFor(() => {
    expect(screen.getByText('Neutre')).toBeInTheDocument()
  })

  const startInput = screen.getByLabelText('Du')
  fireEvent.change(startInput, { target: { value: '2014-01-01' } })

  await waitFor(() => {
    expect(screen.getByText('La Niña')).toBeInTheDocument()
    expect(screen.queryByText('Neutre')).not.toBeInTheDocument()
  })
})
