export function stripAddedContext(text: string): string {
  return text.replace(/<added context>[\s\S]*?<\/added context>/gi, '').trim();
}
