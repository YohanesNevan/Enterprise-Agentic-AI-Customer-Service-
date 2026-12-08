import React, { useState } from 'react'
import {
  devUniversalLogin,
  isDevelopmentAuthEnabled,
  isDevelopmentStaffAuthEnabled,
} from '../../api.js'
import { navigate } from '../../shared/navigation.js'

const DEMO_ACCOUNT_GROUPS = [
  {
    group: 'Portal Nasabah',
    kind: 'customer',
    accounts: [
      {
        id: 'customer_dev',
        label: 'Nasabah (customer_dev)',
        roleLabel: 'Customer',
        summary: 'Chat AI, pengajuan komplain & pelacakan status layanan.',
        username: 'customer_dev',
        password: 'M8GvyVkrEF5wJZUCg47ylIJHeulmVA6sK0sc',
      },
    ],
  },
  {
    group: 'Operasional & Penanganan Layanan',
    kind: 'staff',
    accounts: [
      {
        id: 'agent_dev',
        label: 'CS Agent (agent_dev)',
        roleLabel: 'CS Agent',
        summary: 'Antrean handoff, konteks percakapan & balasan agen manusia.',
        username: 'agent_dev',
        password: 'AgentPassword1234567890',
      },
      {
        id: 'supervisor_dev',
        label: 'Supervisor 1 (supervisor_dev)',
        roleLabel: 'Supervisor',
        summary: 'Monitoring SLA, eskalasi, audit & persetujuan aksi sensitif.',
        username: 'supervisor_dev',
        password: 'SupervisorPassword1234567890',
      },
      {
        id: 'supervisor2_dev',
        label: 'Supervisor 2 — Dual Custody (supervisor2_dev)',
        roleLabel: 'Supervisor (Dual Custody)',
        summary: 'Approver lapis kedua untuk verifikasi persetujuan RBAC-02.',
        username: 'supervisor2_dev',
        password: 'Supervisor2Password1234567890',
      },
      {
        id: 'officer_dev',
        label: 'Complaint Officer (officer_dev)',
        roleLabel: 'Complaint Officer',
        summary: 'Penanganan pengaduan resmi, bukti & adjudikasi kasus.',
        username: 'officer_dev',
        password: 'OfficerPassword1234567890',
      },
    ],
  },
  {
    group: 'Tata Kelola, Pengetahuan & Manajemen',
    kind: 'staff',
    accounts: [
      {
        id: 'km_dev',
        label: 'Knowledge Manager (km_dev)',
        roleLabel: 'Knowledge Manager',
        summary: 'Unggah dokumen, siklus versi artikel & uji retrieval KB.',
        username: 'km_dev',
        password: 'KnowledgePassword1234567890',
      },
      {
        id: 'qa_dev',
        label: 'QA Analyst (qa_dev)',
        roleLabel: 'QA Analyst',
        summary: 'Sampling kasus, evaluasi rubrik 8 dimensi & temuan mutu.',
        username: 'qa_dev',
        password: 'QaAnalystPassword1234567890',
      },
      {
        id: 'mgmt_dev',
        label: 'Management (mgmt_dev)',
        roleLabel: 'Management',
        summary: 'Dashboard KPI eksekutif, AI containment & ekspor CSV.',
        username: 'mgmt_dev',
        password: 'ManagementPassword1234567890',
      },
      {
        id: 'admin_dev',
        label: 'Administrator (admin_dev)',
        roleLabel: 'Administrator',
        summary: 'Konfigurasi sistem, manajemen peran & registry tool.',
        username: 'admin_dev',
        password: 'AdminPassword1234567890',
      },
    ],
  },
]

export function UniversalLogin() {
  const [selectedPreset, setSelectedPreset] = useState('')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)

  const visibleGroups = DEMO_ACCOUNT_GROUPS.filter((g) =>
    g.kind === 'customer' ? isDevelopmentAuthEnabled : isDevelopmentStaffAuthEnabled
  )
  const allAccounts = visibleGroups.flatMap((g) => g.accounts)
  const activePreset = allAccounts.find((a) => a.id === selectedPreset) || null

  const handlePresetChange = (event) => {
    const nextId = event.target.value
    setSelectedPreset(nextId)
    setError(null)
    const found = allAccounts.find((a) => a.id === nextId)
    if (found) {
      setUsername(found.username)
      setPassword(found.password)
    } else {
      setUsername('')
      setPassword('')
    }
  }

  const submit = async (event) => {
    event.preventDefault()
    setError(null)
    setLoading(true)
    try {
      const principal = await devUniversalLogin(username, password)
      const role = principal?.role
      if (role === 'customer') {
        navigate('/customer/chat')
      } else {
        const destination = {
          cs_agent: '/agent/queue',
          supervisor: '/supervisor',
          complaint_officer: '/complaints',
          knowledge_manager: '/knowledge',
          qa_analyst: '/qa',
          management: '/management',
          admin: '/admin'
        }[role] || '/agent/queue'
        navigate(destination)
      }
    } catch (err) {
      setError(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <section className="customer-auth">
      <div className="login-brand-badge">
        <img src="/v-teki-logo.webp" alt="V-TEKI IT & Business Consulting" />
      </div>
      <p className="eyebrow"><span className="eyebrow-rule" />PORTAL LAYANAN</p>
      <h2>Masuk ke Akun Anda</h2>
      <p className="auth-intro">Silakan masuk menggunakan nama pengguna dan kata sandi yang telah terdaftar, atau pilih akun demo untuk pengisian otomatis.</p>
      {!isDevelopmentAuthEnabled && !isDevelopmentStaffAuthEnabled ? (
        <p className="alert info">Autentikasi belum diaktifkan di server pengembangan.</p>
      ) : (
        <form className="form" onSubmit={submit}>
          {visibleGroups.length > 0 && (
            <div className="auth-quick-fill">
              <div className="auth-quick-fill-header">
                <label htmlFor="demo-account-select" className="auth-quick-fill-label">
                  Isi Otomatis Akun Demo
                </label>
                <span className="auth-quick-fill-count">{allAccounts.length} akun</span>
              </div>
              <select
                id="demo-account-select"
                className="auth-quick-fill-select"
                value={selectedPreset}
                onChange={handlePresetChange}
                aria-describedby={activePreset ? 'demo-account-hint' : undefined}
              >
                <option value="">— Pilih peran untuk autofill (atau ketik manual) —</option>
                {visibleGroups.map((group) => (
                  <optgroup key={group.group} label={group.group}>
                    {group.accounts.map((acc) => (
                      <option key={acc.id} value={acc.id}>
                        {acc.label}
                      </option>
                    ))}
                  </optgroup>
                ))}
              </select>
              {activePreset && (
                <p id="demo-account-hint" className="auth-quick-fill-hint">
                  <strong>{activePreset.roleLabel}:</strong> {activePreset.summary}
                </p>
              )}
            </div>
          )}
          <label>
            Nama pengguna
            <input
              autoComplete="username"
              value={username}
              onChange={(e) => {
                setUsername(e.target.value)
                if (selectedPreset && e.target.value !== activePreset?.username) {
                  setSelectedPreset('')
                }
              }}
              required
            />
          </label>
          <label>
            Kata sandi
            <div className="password-input-wrap">
              <input
                type={showPassword ? 'text' : 'password'}
                autoComplete="current-password"
                value={password}
                onChange={(e) => {
                  setPassword(e.target.value)
                  if (selectedPreset && e.target.value !== activePreset?.password) {
                    setSelectedPreset('')
                  }
                }}
                required
              />
              <button
                type="button"
                className="password-toggle-btn"
                onClick={() => setShowPassword((prev) => !prev)}
                aria-label={showPassword ? 'Sembunyikan kata sandi' : 'Lihat kata sandi'}
                aria-pressed={showPassword}
                title={showPassword ? 'Sembunyikan kata sandi' : 'Lihat kata sandi'}
              >
                {showPassword ? (
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M17.94 17.94A10.94 10.94 0 0 1 12 20c-7 0-11-8-11-8a21.77 21.77 0 0 1 5.06-5.94" />
                    <path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a21.8 21.8 0 0 1-2.16 3.19" />
                    <path d="M14.12 14.12a3 3 0 1 1-4.24-4.24" />
                    <line x1="1" y1="1" x2="23" y2="23" />
                  </svg>
                ) : (
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z" />
                    <circle cx="12" cy="12" r="3" />
                  </svg>
                )}
              </button>
            </div>
          </label>
          {error && <p className="alert err" role="alert">{error.message || 'Nama pengguna atau kata sandi tidak valid.'}</p>}
          <button className="btn primary" disabled={loading}>{loading ? 'Memeriksa…' : 'Masuk'}</button>
        </form>
      )}
    </section>
  )
}

export const CustomerLogin = UniversalLogin
export const StaffLogin = UniversalLogin
export default UniversalLogin
