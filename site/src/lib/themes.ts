/** Red is the color of Platine: it is the light theme. White is there for who asks for it. */
export const THEMES = {
	red: { color: '#be161e' },
	white: { color: '#ffffff' },
	dark: { color: '#2a0709' }
} as const;

export type Theme = keyof typeof THEMES;
export const THEME_NAMES = Object.keys(THEMES) as Theme[];
export const isTheme = (name: string | undefined): name is Theme => name !== undefined && Object.hasOwn(THEMES, name);
