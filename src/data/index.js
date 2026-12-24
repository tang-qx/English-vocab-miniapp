import vocab from './vocab.json'

export default vocab

export const vocabById = Object.fromEntries(vocab.map((word) => [word.id, word]))

export const vocabByLevel = vocab.reduce((acc, word) => {
  if (!acc[word.level]) acc[word.level] = []
  acc[word.level].push(word)
  return acc
}, {})
