import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'

import { App } from './App'
import './estilos/global.css'

const raiz = document.getElementById('raiz')
if (!raiz) throw new Error('No se encontró el nodo #raiz')

createRoot(raiz).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
