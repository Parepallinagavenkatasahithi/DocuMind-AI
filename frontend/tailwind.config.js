/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        warm: {
          bg: '#F7F5F0',
          surface: '#FFFFFF',
          text: '#242321',
          muted: '#77736B',
          border: '#E4E0D8',
          subtle: '#EFECE6',
        },
        olive: {
          DEFAULT: '#6F7650',
          hover: '#5F6544',
          light: '#F2F3EC',
        },
        terracotta: {
          DEFAULT: '#A66A4C',
          hover: '#925B3F',
          light: '#F9F3EF',
        },
        status: {
          success: '#557A5A',
          warning: '#B1843B',
          danger: '#A8564B',
        }
      },
      fontFamily: {
        sans: ['Inter', 'Geist', 'system-ui', 'sans-serif'],
      }
    },
  },
  plugins: [],
}
