/** White and dark follow the system. Red, the theme of the application, is there for who picks it. */
export const THEMES = {
	white: { color: '#ffffff' },
	red: { color: '#be161e' },
	dark: { color: '#2a0709' }
} as const;

export type Theme = keyof typeof THEMES;
export const THEME_NAMES = Object.keys(THEMES) as Theme[];
export const isTheme = (name: string | undefined): name is Theme => name !== undefined && Object.hasOwn(THEMES, name);
