import { useState } from 'react'
import { motion } from 'framer-motion'
import { Lock, ArrowRight } from 'lucide-react'
import { api } from '../api/client.js'

export default function LoginScreen({ onLoggedIn }) {
  const [password, setPassword] = useState('')
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setLoading(true)
    setError(null)
    try {
      const { token } = await api.login(password)
      sessionStorage.setItem('signal_token', token)
      onLoggedIn(token)
    } catch (err) {
      setError('Incorrect password')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-[#0b0c11] px-4">
      <motion.form
        onSubmit={submit}
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        className="w-full max-w-sm rounded-2xl border border-border bg-surface p-6"
      >
        <div className="mb-5 flex items-center gap-2">
          <span className="rounded-lg bg-indigo-500/10 p-2 text-indigo-400">
            <Lock size={16} />
          </span>
          <div>
            <h1 className="font-display text-base font-semibold text-white">Signal</h1>
            <p className="text-xs text-slate-500">AI Log Analyser</p>
          </div>
        </div>

        <input
          type="password"
          autoFocus
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder="Password"
          className="w-full rounded-lg border border-border bg-panel px-3 py-2.5 text-sm text-white placeholder:text-slate-600 outline-none focus:border-indigo-500"
        />

        {error && <p className="mt-2 text-xs text-critical">{error}</p>}

        <motion.button
          whileTap={{ scale: 0.98 }}
          disabled={loading || !password}
          className="mt-4 flex w-full items-center justify-center gap-1.5 rounded-lg bg-indigo-500 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-400 disabled:opacity-50"
        >
          {loading ? 'Checking…' : 'Enter'} <ArrowRight size={14} />
        </motion.button>
      </motion.form>
    </div>
  )
}
