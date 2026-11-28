# Frontend — Rifas Alejandro GM

Aplicación web para administrar rifas, boletos, ventas y finanzas del operador, además del portal público de consulta para clientes.

## Stack

- Next.js 15 con App Router
- React 18
- TypeScript
- Tailwind CSS
- Lucide React
- html-to-image para compartir boletos como PNG

## Estructura

```
frontend/
├── src/
│   ├── app/
│   │   ├── layout.tsx              # Layout raíz, fuentes y metadata
│   │   ├── page.tsx                # Landing con accesos
│   │   ├── login/page.tsx          # Login de administración
│   │   ├── admin/
│   │   │   ├── layout.tsx          # Protección de sesión y layout del panel
│   │   │   ├── login/page.tsx      # Login del panel
│   │   │   ├── page.tsx            # Tablero de boletos
│   │   │   ├── finances/page.tsx   # Finanzas y ROI
│   │   │   └── sales/page.tsx      # Ventas del día
│   │   └── consultar/page.tsx      # Portal público de consulta
│   ├── components/                 # Sidebar, modales, tablero, gráficos, etc.
│   ├── lib/
│   │   ├── api.ts                  # Cliente de la API y fallbacks locales
│   │   ├── types.ts                # Tipos TypeScript
│   │   └── ticketSchemes.ts        # Esquemas de boletos
│   └── styles/globals.css          # Tokens de color y utilidades
├── .env.example
├── next.config.js
├── tailwind.config.ts
├── tsconfig.json
└── package.json
```

## Requisitos

- Node.js 20+
- Backend FastAPI en ejecución

## Instalación y desarrollo

```powershell
cd frontend
npm install
npm run dev
```

La aplicación queda en `http://localhost:3000`.

## Variables de entorno

| Variable | Por defecto | Descripción |
|---|---|---|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | URL base del backend |

Crear `frontend/.env.local` a partir de `frontend/.env.example`:

```
NEXT_PUBLIC_API_URL=http://localhost:8000
```

La variable se usa en `src/lib/api.ts` y `src/app/admin/layout.tsx`. Al ser `NEXT_PUBLIC_*`, se expone en el bundle del navegador.

## Rutas

| Ruta | Acceso | Descripción |
|---|---|---|
| `/` | Público | Landing con acceso al panel y al portal de consulta |
| `/login` | Público | Login de administración |
| `/consultar` | Público | Consulta de boletos por número o celular |
| `/admin/login` | Público | Login del panel administrativo |
| `/admin` | Sesión | Tablero de boletos y apartado |
| `/admin/finances` | Sesión | Dashboard financiero, ROI y gráficos |
| `/admin/sales` | Sesión | Ventas del día |

La sesión se guarda en `localStorage` (`admin_access_token`) y `src/app/admin/layout.tsx` valida el token contra `/api/auth/me`.

## Funcionalidades principales

- Tablero de boletos con esquemas `standard_100`, `triples_333` y `pairs_500`.
- Búsqueda por número, cliente o teléfono; filtros por estado, antigüedad y juegos especiales.
- Apartado de boletos con abono inicial en USD, COP o BS.
- Registro de abonos y liberación de boletos.
- Comprobante PNG compartible con enlace directo `?ticket=<numero>`.
- Dashboard financiero multidivisa con punto de equilibrio y gráficos por período.
- Ventas diarias con desglose por moneda.
- Portal público de consulta sin autenticación.
- Configuración de tasas de cambio desde la barra lateral.

## Validación

Regla del proyecto: **no ejecutar `npm run build`**.

Validación estática obligatoria:

```powershell
Set-Location frontend
npx tsc --noEmit
npx eslint src
```

Debe terminar con 0 errores y 0 advertencias.

## Sistema de diseño

- Fondo base: `#F4F7FA`
- Superficies: `#FFFFFF` con bordes `#DCE4EE`
- Tinta principal: `#0B1526`
- Primario: `#0369A1`
- Acento: `#0EA5E9`
- Éxito/confianza: `#059669`
- Tipografías: Outfit, Plus Jakarta Sans y JetBrains Mono

Los tokens están definidos en `src/styles/globals.css`.

## Despliegue

El frontend se despliega en Vercel configurando el **root directory** como `frontend` desde el dashboard de Vercel. Definir `NEXT_PUBLIC_API_URL` con la URL pública del backend en las variables de entorno del proyecto.
