import { defineConfig } from 'vite'
import uni from '@dcloudio/vite-plugin-uni'

// base:'./' 使用相对路径，兼容「发布为应用」与 GitHub Pages 等静态托管
export default defineConfig({
  base: './',
  plugins: [uni()]
})
