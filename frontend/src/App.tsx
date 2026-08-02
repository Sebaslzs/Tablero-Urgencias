import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'

import { RutaProtegida } from './componentes/RutaProtegida'
import { Formulario } from './paginas/Formulario'
import { Login } from './paginas/Login'
import { TableroPublico } from './paginas/TableroPublico'

export function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<TableroPublico />} />
        <Route path="/tablero" element={<TableroPublico />} />
        <Route path="/admin/login" element={<Login />} />
        <Route
          path="/admin/registro"
          element={
            <RutaProtegida>
              <Formulario />
            </RutaProtegida>
          }
        />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </BrowserRouter>
  )
}
