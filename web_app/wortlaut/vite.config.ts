// Eigener Web-Bau für den Reiter „Wortlautliste“ (kaiscribe-wortlaut-training-n1): eigenständig, NICHT Teil des
// Übungs-/Ordi-Baus. Bau: npx vite build --config wortlaut/vite.config.ts --outDir <ziel> (tools/uebung/vm_uebung.py).
import { fileURLToPath } from 'node:url'
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  root: fileURLToPath(new URL('.', import.meta.url)),
  plugins: [react()],
  base: '/wortlaut/',
  build: { emptyOutDir: true, chunkSizeWarningLimit: 2000 },
})
