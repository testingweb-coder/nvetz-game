// The web version without internet: between the page and the network, it keeps every file that passes on the phone and
// answers from there. The page (keepOffline in game.html) sends the files through that it wants kept.
const KEEP = "nvetz", HOME = registration.scope;

// one version of each file: the old one goes only once the new one is in
const save = async (url, res) => {
  const cache = await caches.open(KEEP);
  await cache.put(url, res);
  for (const old of await cache.keys(url, { ignoreSearch: true })) if (old.url !== url) await cache.delete(old);
};

// a player asks for a film in parts, and an iPhone plays it only if it gets just the part
const part = async (res, range) => {
  const all = await res.blob(), [, from, to] = /(\d+)-(\d*)/.exec(range), end = to ? Math.min(+to, all.size - 1) : all.size - 1;
  return new Response(all.slice(+from, end + 1), { status: 206, headers: { "content-type": all.type, "accept-ranges": "bytes", "content-range": `bytes ${from}-${end}/${all.size}`, "content-length": end + 1 - from } });
};

const answer = async event => {
  const { request } = event, range = request.headers.get("range"), page = request.mode === "navigate" || request.url === HOME, url = page ? HOME : request.url;
  const cache = await caches.open(KEEP), kept = await cache.match(url);
  if (kept && url.includes("?v=")) return range ? part(kept, range) : kept; // build_web.py: a new content has a new address
  // the page itself always fresh, or an update would never come
  const net = page ? fetch(url, { cache: "no-cache" }) : fetch(request);
  event.waitUntil(net.then(res => res.ok && save(url, res.clone())).catch(() => {}));
  try { // on a line that hardly answers: the kept page after 4 s
    return await (page && kept ? Promise.race([net, new Promise((_, no) => setTimeout(no, 4000))]) : net);
  } catch (err) {
    const old = kept || await cache.match(url, { ignoreSearch: true }); // an update that is not all here yet: the version before
    if (old) return old;
    throw err;
  }
};

self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", event => event.waitUntil(clients.claim()));
self.addEventListener("fetch", event => {
  if (event.request.method === "GET" && event.request.url.startsWith(HOME)) event.respondWith(answer(event));
});
