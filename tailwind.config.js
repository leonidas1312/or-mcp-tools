/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        neuro: {
          bg: '#e0e0e0',
          'bg-light': '#f0f0f0',
          'bg-dark': '#d0d0d0',
          text: '#333333',
          'text-light': '#666666',
          'text-muted': '#999999',
        }
      },
      boxShadow: {
        'neuro-raised': '-8px -8px 16px rgba(255, 255, 255, 0.8), 8px 8px 16px rgba(0, 0, 0, 0.1)',
        'neuro-pressed': 'inset 8px 8px 16px rgba(0, 0, 0, 0.1), inset -8px -8px 16px rgba(255, 255, 255, 0.8)',
        'neuro-hover': '-6px -6px 12px rgba(255, 255, 255, 0.9), 6px 6px 12px rgba(0, 0, 0, 0.15)',
        'neuro-active': 'inset 4px 4px 8px rgba(0, 0, 0, 0.15), inset -4px -4px 8px rgba(255, 255, 255, 0.9)',
        'neuro-subtle': '-4px -4px 8px rgba(255, 255, 255, 0.6), 4px 4px 8px rgba(0, 0, 0, 0.08)',
        'neuro-focus': 'inset 8px 8px 16px rgba(0, 0, 0, 0.1), inset -8px -8px 16px rgba(255, 255, 255, 0.8), 0 0 0 3px rgba(0, 0, 0, 0.05)',
      },
      borderRadius: {
        'neuro': '20px',
        'neuro-sm': '12px',
        'neuro-lg': '28px',
      },
      transitionDuration: {
        '250': '250ms',
      }
    },
  },
  plugins: [],
}
