// Normalize lookup keys only. Display and saved IDs always retain the original spelling.
export function normalizeSearch(text: string) {
  return text.normalize('NFKC').toLowerCase()
    .replace(/[ァ-ヶ]/g, c => String.fromCharCode(c.charCodeAt(0) - 0x60))
    .replace(/[\s\p{P}ー]/gu, '')
    .replace(/[āáà]/g, 'a').replace(/[ōóò]/g, 'o').replace(/[ūúù]/g, 'u').replace(/[īíì]/g, 'i').replace(/[ēéè]/g, 'e');
}
