/* Run one Postman folder and retain status and safe error bodies only. */
const newman = require('newman');

const [collection, environment, folder] = process.argv.slice(2);
if (!collection || !environment || !folder) {
  throw new Error('Usage: node run_newman.cjs COLLECTION ENVIRONMENT FOLDER');
}

newman.run({ collection, environment, folder, reporters: [], timeoutRequest: 12000 }, (error, summary) => {
  if (error) {
    console.error(error.message);
    process.exitCode = 1;
    return;
  }
  console.log(`Newman folder: ${folder}`);
  for (const execution of summary.run.executions) {
    const { item, request, response } = execution;
    const url = request.url.toString();
    console.log(`${item.name}: ${request.method} ${url} -> ${response ? response.code : 'no response'}`);
    if (response && response.code >= 400) {
      try {
        const body = response.json();
        console.log(JSON.stringify({ status: body.status, message: body.message, errors: body.errors }));
      } catch {
        console.log('Response is not JSON');
      }
    }
  }
  const { total, failed } = summary.run.stats.assertions;
  console.log(`${total} assertions, ${failed} failed`);
  process.exitCode = summary.run.failures.length ? 1 : 0;
});
