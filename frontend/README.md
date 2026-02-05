# Frontend

React + TypeScript frontend for Deal Intake & Explorer.

## Setup

1. Install dependencies:
```bash
npm install
```

2. Run development server:
```bash
npm run dev
```

The app will be available at http://localhost:3000

## Build for Production

```bash
npm run build
```

## Project Structure

- `src/App.tsx`: Main app component with routing
- `src/pages/`: Page components
  - `ImportPage.tsx`: Deal import interface
  - `ExplorerPage.tsx`: Deal browsing and filtering
  - `MarketSummaryPage.tsx`: Market analytics
- `src/api/`: API client functions
- `src/types.ts`: TypeScript type definitions

