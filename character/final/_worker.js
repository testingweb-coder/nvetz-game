// Cloudflare Pages only (GitHub Pages does this by itself): it sends a file whole even when asked for a part, and an iPhone
// plays a film only from a host that sends the part it asks for. _routes.json (build_web.py) brings only the film here
export default {
  async fetch(request, env) {
    const res = await env.ASSETS.fetch(request), range = /^bytes=(\d+)-(\d*)$/.exec(request.headers.get("range") ?? "");
    if (!range || res.status !== 200) return res;
    const all = await res.arrayBuffer(), size = all.byteLength, from = +range[1], end = Math.min(range[2] ? +range[2] : size, size - 1);
    if (from > end) return new Response(null, { status: 416, headers: { "content-range": `bytes */${size}` } });
    const headers = new Headers(res.headers);
    for (const [k, v] of Object.entries({ "accept-ranges": "bytes", "content-range": `bytes ${from}-${end}/${size}`, "content-length": end + 1 - from })) headers.set(k, v);
    return new Response(all.slice(from, end + 1), { status: 206, headers });
  },
};
