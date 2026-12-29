import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
import {env} from 'node:process';
const target=env.API_TARGET || 'http://127.0.0.1:8000';
export default defineConfig({plugins:[react()],server:{port:5173,proxy:{'/api':target,'/health':target}}});