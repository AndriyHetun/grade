import type { Config } from 'tailwindcss'

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        mundir: { DEFAULT: '#4D4634', dark: '#1e1c12', light: '#5c5440' },
        gold:   { DEFAULT: '#F39200', hover: '#d97f00' },
        steel:  '#707276',
        sky:    '#293757',
        wave:   '#035C6B',
        textp:  '#F5F0E8',
        textm:  '#A89F8C',
        surface:'#2a2718',
        bordr:  '#3d3a2a',
      },
      fontFamily: {
        uaf: ['UAF Sans', 'Roboto Condensed', 'system-ui', 'sans-serif'],
      },
      borderRadius: { sm: '4px', md: '4px' },
    },
  },
  plugins: [],
} satisfies Config
