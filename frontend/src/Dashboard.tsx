import { useState, useEffect } from 'react'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'
import { Bar, Line } from 'react-chartjs-2'

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  LineElement,
  PointElement,
  Title,
  Tooltip,
  Legend,
)

const STORAGE_KEY = 'api_key'

interface ScoreBucket {
  bucket: string
  count: number
}

interface TimelineEntry {
  date: string
  submissions: number
}

interface TaskPassRate {
  task: string
  avg_score: number | null
  attempts: number
}

interface Lab {
  id: number
  type: string
  title: string
  created_at: string
}

interface ScoresResponse {
  status: 'idle' | 'loading' | 'success' | 'error'
  data: ScoreBucket[]
  message?: string
}

interface TimelineResponse {
  status: 'idle' | 'loading' | 'success' | 'error'
  data: TimelineEntry[]
  message?: string
}

interface PassRatesResponse {
  status: 'idle' | 'loading' | 'success' | 'error'
  data: TaskPassRate[]
  message?: string
}

interface LabsResponse {
  status: 'idle' | 'loading' | 'success' | 'error'
  data: Lab[]
  message?: string
}

function Dashboard() {
  const [token] = useState(() => localStorage.getItem(STORAGE_KEY) ?? '')
  const [selectedLab, setSelectedLab] = useState<string>('')
  const [labs, setLabs] = useState<LabsResponse>({ status: 'idle', data: [] })
  const [scores, setScores] = useState<ScoresResponse>({ status: 'idle', data: [] })
  const [timeline, setTimeline] = useState<TimelineResponse>({ status: 'idle', data: [] })
  const [passRates, setPassRates] = useState<PassRatesResponse>({ status: 'idle', data: [] })

  // Fetch available labs on mount
  useEffect(() => {
    if (!token) return

    setLabs({ status: 'loading', data: [] })

    fetch('/items/?type=lab', {
      headers: { Authorization: `Bearer ${token}` },
    })
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data: Lab[]) => setLabs({ status: 'success', data }))
      .catch((err: Error) =>
        setLabs({ status: 'error', data: [], message: err.message }),
      )
  }, [token])

  // Fetch analytics data when lab selection changes
  useEffect(() => {
    if (!token || !selectedLab) return

    const fetchScores = async () => {
      setScores({ status: 'loading', data: [] })
      try {
        const res = await fetch(`/analytics/scores?lab=${selectedLab}`, {
          headers: { Authorization: `Bearer ${token}` },
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = await res.json()
        setScores({ status: 'success', data })
      } catch (err) {
        setScores({
          status: 'error',
          data: [],
          message: err instanceof Error ? err.message : 'Unknown error',
        })
      }
    }

    const fetchTimeline = async () => {
      setTimeline({ status: 'loading', data: [] })
      try {
        const res = await fetch(`/analytics/timeline?lab=${selectedLab}`, {
          headers: { Authorization: `Bearer ${token}` },
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = await res.json()
        setTimeline({ status: 'success', data })
      } catch (err) {
        setTimeline({
          status: 'error',
          data: [],
          message: err instanceof Error ? err.message : 'Unknown error',
        })
      }
    }

    const fetchPassRates = async () => {
      setPassRates({ status: 'loading', data: [] })
      try {
        const res = await fetch(`/analytics/pass-rates?lab=${selectedLab}`, {
          headers: { Authorization: `Bearer ${token}` },
        })
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        const data = await res.json()
        setPassRates({ status: 'success', data })
      } catch (err) {
        setPassRates({
          status: 'error',
          data: [],
          message: err instanceof Error ? err.message : 'Unknown error',
        })
      }
    }

    fetchScores()
    fetchTimeline()
    fetchPassRates()
  }, [token, selectedLab])

  // Bar chart data for score buckets
  const barChartData = {
    labels: scores.data.map((entry) => entry.bucket),
    datasets: [
      {
        label: 'Number of Students',
        data: scores.data.map((entry) => entry.count),
        backgroundColor: 'rgba(54, 162, 235, 0.6)',
        borderColor: 'rgba(54, 162, 235, 1)',
        borderWidth: 1,
      },
    ],
  }

  const barChartOptions = {
    responsive: true,
    plugins: {
      legend: {
        display: false,
      },
      title: {
        display: true,
        text: 'Score Distribution',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          stepSize: 1,
        },
      },
    },
  }

  // Line chart data for timeline
  const lineChartData = {
    labels: timeline.data.map((entry) => entry.date),
    datasets: [
      {
        label: 'Submissions',
        data: timeline.data.map((entry) => entry.submissions),
        backgroundColor: 'rgba(75, 192, 192, 0.2)',
        borderColor: 'rgba(75, 192, 192, 1)',
        borderWidth: 2,
        tension: 0.3,
      },
    ],
  }

  const lineChartOptions = {
    responsive: true,
    plugins: {
      legend: {
        display: false,
      },
      title: {
        display: true,
        text: 'Submissions Over Time',
      },
    },
    scales: {
      y: {
        beginAtZero: true,
        ticks: {
          stepSize: 1,
        },
      },
    },
  }

  if (!token) {
    return (
      <div className="dashboard">
        <p>Please connect with your API key to view the dashboard.</p>
      </div>
    )
  }

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <h1>Analytics Dashboard</h1>
        <div className="lab-selector">
          <label htmlFor="lab-select">Select Lab: </label>
          <select
            id="lab-select"
            value={selectedLab}
            onChange={(e) => setSelectedLab(e.target.value)}
          >
            <option value="">-- Select a lab --</option>
            {labs.data.map((lab) => (
              <option key={lab.id} value={lab.title}>
                {lab.title}
              </option>
            ))}
          </select>
        </div>
      </header>

      {!selectedLab && (
        <p className="no-selection">Please select a lab to view analytics.</p>
      )}

      {selectedLab && (
        <div className="dashboard-content">
          {/* Score Distribution Chart */}
          <section className="chart-section">
            {scores.status === 'loading' && <p>Loading scores...</p>}
            {scores.status === 'error' && (
              <p className="error">Error: {scores.message}</p>
            )}
            {scores.status === 'success' && (
              <Bar data={barChartData} options={barChartOptions} />
            )}
          </section>

          {/* Timeline Chart */}
          <section className="chart-section">
            {timeline.status === 'loading' && <p>Loading timeline...</p>}
            {timeline.status === 'error' && (
              <p className="error">Error: {timeline.message}</p>
            )}
            {timeline.status === 'success' && (
              <Line data={lineChartData} options={lineChartOptions} />
            )}
          </section>

          {/* Pass Rates Table */}
          <section className="table-section">
            <h2>Pass Rates per Task</h2>
            {passRates.status === 'loading' && <p>Loading pass rates...</p>}
            {passRates.status === 'error' && (
              <p className="error">Error: {passRates.message}</p>
            )}
            {passRates.status === 'success' && passRates.data.length === 0 && (
              <p>No pass rate data available.</p>
            )}
            {passRates.status === 'success' && passRates.data.length > 0 && (
              <table>
                <thead>
                  <tr>
                    <th>Task</th>
                    <th>Average Score</th>
                    <th>Attempts</th>
                  </tr>
                </thead>
                <tbody>
                  {passRates.data.map((row) => (
                    <tr key={row.task}>
                      <td>{row.task}</td>
                      <td>
                        {row.avg_score !== null ? row.avg_score.toFixed(1) : 'N/A'}
                      </td>
                      <td>{row.attempts}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </section>
        </div>
      )}
    </div>
  )
}

export default Dashboard
