import { PrismaClient } from '@prisma/client';

const globalForPrisma = globalThis as unknown as {
  __apexPrisma?: PrismaClient;
};

export const prisma =
  globalForPrisma.__apexPrisma ||
  new PrismaClient({
    log: process.env.NODE_ENV === 'development' ? ['warn', 'error'] : ['error'],
  });

if (process.env.NODE_ENV !== 'production') {
  globalForPrisma.__apexPrisma = prisma;
}

export async function connectDB() {
  try {
    await prisma.$connect();
    console.log('✅ PostgreSQL database connected successfully via Prisma.');
  } catch (error) {
    console.error('❌ Failed to connect to database:', error);
    process.exit(1);
  }
}
