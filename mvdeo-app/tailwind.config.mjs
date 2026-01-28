/** @type {import('tailwindcss').Config} */
export default {
	content: ['./src/**/*.{astro,html,js,jsx,md,mdx,svelte,ts,tsx,vue}'],
	theme: {
		extend: {
			fontFamily: {
				sans: ['Inter', 'sans-serif'],
				heading: ['Space Grotesk', 'sans-serif'],
			},
			colors: {
				// Nuestra paleta "Radar" personalizada
				radar: {
					bg: '#020617',     // Slate-950 (Fondo muy oscuro)
					card: '#0f172a',   // Slate-900 (Fondo de tarjetas)
					border: '#1e293b', // Slate-800 (Bordes sutiles)
					accent: '#818cf8', // Indigo-400 (Brillo principal)
					glow: '#c084fc',   // Purple-400 (Brillo secundario)
				}
			},
            animation: {
                'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
            }
		},
	},
	plugins: [],
}