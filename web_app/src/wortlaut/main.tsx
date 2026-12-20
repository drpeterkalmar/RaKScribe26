// Einstieg Reiter „Wortlautliste“ (kaiscribe-wortlaut-training-n1) – eigener Web-Bau (wortlaut/vite.config.ts), Basis /wortlaut/.
import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import WortlautApp from './WortlautApp.tsx';
import './wortlaut.css';

createRoot(document.getElementById('root')!).render(<StrictMode><WortlautApp /></StrictMode>);
