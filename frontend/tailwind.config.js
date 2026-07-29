export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        critical: '#f43f5e',
        warning: '#f59e0b',
        info: '#38bdf8',
        ok: '#22c55e',
        panel: '#12141c',
        surface: '#191c26',
        border: '#262a38',
      },
      fontFamily: {
        display: ['"Space Grotesk"', 'sans-serif'],
        body: ['"IBM Plex Sans"', 'sans-serif'],
        mono: ['"IBM Plex Mono"', 'monospace'],
      },
    },
  },
  plugins: [],
}
