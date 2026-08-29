const SAFE_PATH = /^\/[a-z0-9/]*$/;

export function currentPath() {
  const raw = window.location.hash.slice(1) || "/";
  const path = raw.split("?")[0];
  return SAFE_PATH.test(path) ? path : "/";
}

export function createRouter(routes, onMissing) {
  async function resolve() {
    const path = currentPath();
    const matched = routes.find((route) => route.pattern.test(path));
    if (!matched) {
      await onMissing(path);
      return path;
    }
    const params = path.match(matched.pattern).slice(1);
    await matched.handler(...params);
    return path;
  }

  return {
    resolve,
    start(afterEach) {
      const run = async () => {
        const path = await resolve();
        if (afterEach) {
          afterEach(path);
        }
      };
      window.addEventListener("hashchange", run);
      return run();
    },
  };
}
