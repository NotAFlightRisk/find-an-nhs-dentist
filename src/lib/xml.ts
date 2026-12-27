const ENTITIES: Record<string, string> = { '&': '&amp;', '<': '&lt;', '>': '&gt;' };

export const xml = (text: string) => text.replace(/[&<>]/g, (character) => ENTITIES[character]);
