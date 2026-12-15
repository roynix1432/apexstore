import serverless from 'serverless-http';
import app from '../../server/src/app';

const expressHandler = serverless(app, {
  binary: ['application/zip', 'application/gzip', 'application/octet-stream', 'application/pdf', 'image/*'],
  request(req: any, event: any) {
    if (typeof req.url === 'string' && req.url.startsWith('/.netlify/functions/api')) {
      const suffix = req.url.slice('/.netlify/functions/api'.length);
      req.url = suffix.startsWith('/api') ? suffix : `/api${suffix.startsWith('/') ? suffix : `/${suffix}`}`;
    }
    if (event?.body && !req.rawBody) {
      req.rawBody = event.isBase64Encoded
        ? Buffer.from(event.body, 'base64').toString('utf8')
        : String(event.body);
    }
  },
});

export const handler = async (event: any, context: any) => {
  if (context) {
    context.callbackWaitsForEmptyEventLoop = false;
  }

  if (typeof event?.path === 'string' && event.path.startsWith('/.netlify/functions/api')) {
    const suffix = event.path.slice('/.netlify/functions/api'.length);
    event.path = suffix.startsWith('/api') ? suffix : `/api${suffix.startsWith('/') ? suffix : `/${suffix}`}`;
  }

  return expressHandler(event, context);
};
