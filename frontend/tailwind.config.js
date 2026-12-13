/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        navy: {
          900: '#101d35',
          800: '#182b4d',
        },
      },
    },
  },
  plugins: [],
};
