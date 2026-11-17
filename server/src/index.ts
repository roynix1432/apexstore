import app from './app';
import { env } from './config/env';
import { connectDB } from './config/db';

async function startServer() {
  await connectDB();

  app.listen(env.PORT, () => {
    console.log(`🚀 ApexStore Server running on port ${env.PORT} in ${env.NODE_ENV} mode`);
    console.log(`🔗 API Base URL: http://localhost:${env.PORT}/api`);
  });
}

startServer().catch((err) => {
  console.error('Fatal startup error:', err);
  process.exit(1);
});
