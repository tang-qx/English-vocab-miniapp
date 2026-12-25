import { readFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const vocabPath = resolve(root, 'src/data/vocab.json')
const REQUIRED = ['id', 'word', 'phonetic', 'meaning', 'example', 'exampleZh', 'level']
const LEVELS = new Set(['cet4', 'gaokao', 'core'])

let vocab
try {
  vocab = JSON.parse(readFileSync(vocabPath, 'utf8'))
} catch (err) {
  console.error('读取词库失败:', err.message)
  process.exit(1)
}

const errors = []
const ids = new Set()
const words = new Set()
const levelCounts = { cet4: 0, gaokao: 0, core: 0 }

if (!Array.isArray(vocab)) {
  errors.push('词库根节点必须是数组')
} else {
  if (vocab.length < 300) errors.push(`总数不足 300：当前 ${vocab.length}`)

  vocab.forEach((item, index) => {
    const tag = `第 ${index + 1} 条`
    if (!item || typeof item !== 'object' || Array.isArray(item)) {
      errors.push(`${tag}: 不是对象`)
      return
    }

    const keys = Object.keys(item)
    for (const field of REQUIRED) {
      if (!Object.prototype.hasOwnProperty.call(item, field)) {
        errors.push(`${tag}: 缺少字段 ${field}`)
      } else if (typeof item[field] !== 'string' || item[field].trim() === '') {
        errors.push(`${tag}: 字段 ${field} 为空或非字符串`)
      }
    }
    for (const key of keys) {
      if (!REQUIRED.includes(key)) errors.push(`${tag}: 存在多余字段 ${key}`)
    }

    if (typeof item.id === 'string') {
      if (!/^w\d{4}$/.test(item.id)) errors.push(`${tag}: id 格式非法 ${item.id}`)
      if (ids.has(item.id)) errors.push(`${tag}: id 重复 ${item.id}`)
      ids.add(item.id)
    }

    if (typeof item.word === 'string') {
      if (!/^[a-z]+$/.test(item.word)) errors.push(`${tag}: word 非小写字母 ${item.word}`)
      if (words.has(item.word)) errors.push(`${tag}: word 重复 ${item.word}`)
      words.add(item.word)
    }

    if (typeof item.phonetic === 'string') {
      if (!(item.phonetic.startsWith('/') && item.phonetic.endsWith('/') && item.phonetic.length > 2)) {
        errors.push(`${tag}: 音标格式非法 ${item.phonetic}`)
      }
    }

    if (typeof item.meaning === 'string' && !/(n|v|adj|adv|prep|conj|pron|num|art|int)\./.test(item.meaning)) {
      errors.push(`${tag}: 释义缺少词性 ${item.meaning}`)
    }

    if (typeof item.example === 'string' && !item.example.includes(' ')) {
      errors.push(`${tag}: 例句不是完整英文句子 ${item.example}`)
    }

    if (typeof item.exampleZh === 'string' && !/[\u4e00-\u9fa5]/.test(item.exampleZh)) {
      errors.push(`${tag}: 例句中文翻译缺少汉字 ${item.exampleZh}`)
    }

    if (typeof item.level === 'string') {
      if (!LEVELS.has(item.level)) errors.push(`${tag}: level 非法 ${item.level}`)
      else levelCounts[item.level] += 1
    }
  })
}

console.log('=== 词库校验结果 ===')
console.log('总数:', Array.isArray(vocab) ? vocab.length : 0)
console.log('各 level 数量:', levelCounts)
console.log('唯一 id:', ids.size, '| 唯一 word:', words.size)
if (errors.length) {
  console.log(`错误数: ${errors.length}`)
  errors.forEach((e) => console.log('  -', e))
  process.exit(1)
}
console.log('校验通过：无错误')
