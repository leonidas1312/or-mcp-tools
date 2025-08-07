'use client'

import { useState } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { MessageSquare, Settings, Menu, X } from 'lucide-react'

export default function Navigation() {
  const [isOpen, setIsOpen] = useState(false)
  const pathname = usePathname()

  const navItems = [
    {
      href: '/chat',
      label: 'Chat',
      icon: MessageSquare,
      description: 'AI Chat with GPT-OSS'
    },
    {
      href: '/',
      label: 'Tools',
      icon: Settings,
      description: 'MCP Server Tools'
    }
  ]

  return (
    <nav className="bg-neuro-bg border-b border-neuro-bg-dark">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <div className="flex items-center space-x-3">
            <div className="neuro-card p-2">
              <Settings className="w-6 h-6 text-neuro-text" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-neuro-text">OR-Tools MCP</h1>
              <p className="text-xs text-neuro-text-muted">Optimization & AI Chat</p>
            </div>
          </div>

          {/* Desktop Navigation */}
          <div className="hidden md:flex items-center space-x-1">
            {navItems.map((item) => {
              const Icon = item.icon
              const isActive = pathname === item.href
              
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  className={`flex items-center space-x-2 px-4 py-2 rounded-neuro-sm transition-all duration-250 ${
                    isActive
                      ? 'neuro-pressed'
                      : 'neuro-raised hover:shadow-neuro-hover'
                  }`}
                >
                  <Icon className="w-4 h-4 text-neuro-text-muted" />
                  <span className="text-sm font-medium text-neuro-text">{item.label}</span>
                </Link>
              )
            })}
          </div>

          {/* Mobile menu button */}
          <div className="md:hidden">
            <button
              onClick={() => setIsOpen(!isOpen)}
              className="neuro-button p-2 rounded-neuro-sm"
            >
              {isOpen ? (
                <X className="w-5 h-5 text-neuro-text" />
              ) : (
                <Menu className="w-5 h-5 text-neuro-text" />
              )}
            </button>
          </div>
        </div>

        {/* Mobile Navigation */}
        {isOpen && (
          <div className="md:hidden py-4 space-y-2">
            {navItems.map((item) => {
              const Icon = item.icon
              const isActive = pathname === item.href
              
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={() => setIsOpen(false)}
                  className={`flex items-center space-x-3 p-3 rounded-neuro transition-all duration-250 ${
                    isActive
                      ? 'neuro-pressed'
                      : 'neuro-raised hover:shadow-neuro-hover'
                  }`}
                >
                  <Icon className="w-5 h-5 text-neuro-text-muted" />
                  <div>
                    <div className="text-sm font-medium text-neuro-text">{item.label}</div>
                    <div className="text-xs text-neuro-text-light">{item.description}</div>
                  </div>
                </Link>
              )
            })}
          </div>
        )}
      </div>
    </nav>
  )
}
