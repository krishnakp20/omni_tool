import React, { createContext, useContext, useState, useEffect } from 'react'
import { authAPI } from '../services/api'

interface User {
  id: number
  email: string
  full_name: string
  role: string
  client_id: number
}

interface AuthContextType {
  user: User | null
  loading: boolean
  login: (email: string, password: string) => Promise<void>
  signup: (data: { email: string; password: string; full_name: string; client_id: number }) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextType | undefined>(undefined)

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('access_token')
    if (token) {
      authAPI.getMe()
        .then((res) => setUser(res.data))
        .catch(() => {
          localStorage.removeItem('access_token')
          setUser(null)
        })
        .finally(() => setLoading(false))
    } else {
      setLoading(false)
    }
  }, [])

  const login = async (email: string, password: string) => {
    const res = await authAPI.login(email, password)
    const token = res.data.access_token || res.data.token
    if (token) {
      localStorage.setItem('access_token', token)
      // Wait a bit to ensure token is stored
      await new Promise(resolve => setTimeout(resolve, 100))
      const userRes = await authAPI.getMe()
      setUser(userRes.data)
    } else {
      throw new Error('No token received from login')
    }
  }

  const signup = async (data: { email: string; password: string; full_name: string; client_id: number }) => {
    const res = await authAPI.signup(data)
    const token = res.data.access_token || res.data.token
    if (token) {
      localStorage.setItem('access_token', token)
      // Wait a bit to ensure token is stored
      await new Promise(resolve => setTimeout(resolve, 100))
      const userRes = await authAPI.getMe()
      setUser(userRes.data)
    } else {
      throw new Error('No token received from signup')
    }
  }

  const logout = () => {
    localStorage.removeItem('access_token')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider')
  }
  return context
}

