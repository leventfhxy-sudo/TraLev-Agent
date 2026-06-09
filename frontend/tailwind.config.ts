import type { Config } from 'tailwindcss';

export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: '#202124',
        muted: '#667085',
        line: '#D0D5DD',
        canvas: '#F6F7F9',
        canvasWarm: '#F7F5F0',
        panel: '#FFFFFF',
        accent: '#0F766E',
        coral: '#D36B54',
        amber: '#B7791F',
        route: '#2563EB',
        night: '#17202A',
      },
      boxShadow: {
        panel: '0 8px 28px rgba(15, 23, 42, 0.08)',
        lift: '0 18px 45px rgba(15, 23, 42, 0.12)',
      },
      fontFamily: {
        sans: [
          'Inter',
          'ui-sans-serif',
          'system-ui',
          '-apple-system',
          'BlinkMacSystemFont',
          'Segoe UI',
          'sans-serif',
        ],
      },
    },
  },
  plugins: [],
} satisfies Config;
