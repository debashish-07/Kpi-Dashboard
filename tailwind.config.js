/** @type {import('tailwindcss').Config} */
export default {
    content: [
        "./index.html",
        "./src/**/*.{js,ts,jsx,tsx}",
    ],
    theme: {
        extend: {
            colors: {
                // Enterprise Primary Brand Color - Deep Slate Blue
                primary: {
                    50: '#f0f4f8',
                    100: '#e1e8f0',
                    200: '#c3d1e0',
                    300: '#a5bad0',
                    400: '#6b8ac2',
                    500: '#3b5fb5',
                    600: '#2d4a94',
                    700: '#1e3a8a',
                    800: '#162555',
                    900: '#0f172a',
                    950: '#0a0f1a',
                },
                // Status Colors - Muted and Professional
                status: {
                    success: '#16A34A',   // Soft green - KPI healthy
                    warning: '#F59E0B',   // Amber - Near threshold
                    critical: '#DC2626',  // Red - Breach
                    neutral: '#64748B',   // Gray - No change
                },
                // Background Colors - Bright but not harsh
                bg: {
                    primary: '#F8FAFC',   // App background (very light gray)
                    secondary: '#FFFFFF', // Cards / tables
                    tertiary: '#F1F5F9',  // Hover rows
                    dark: '#0F172A',      // Sidebar
                },
            },
            fontFamily: {
                sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'],
            },
            fontSize: {
                'title': '18px',        // Page title
                'section': '14px',      // Section title
                'table': '13px',        // Table text
            },
            spacing: {
                'card': '1.5rem',       // Standard card padding
                'section': '2rem',      // Section spacing
            },
            boxShadow: {
                'card': '0 1px 3px rgba(0, 0, 0, 0.08)',  // Subtle card shadow
                'hover': '0 4px 6px rgba(0, 0, 0, 0.1)',  // Subtle hover
            },
        },
    },
    plugins: [],
}
