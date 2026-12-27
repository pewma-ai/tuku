// Cloudflare Web Analytics, solo en el sitio publicado: la vista previa local no cuenta.
if (location.hostname === "pewma-ai.github.io") {
  const script = document.createElement("script");
  script.type = "module";
  script.src = "https://static.cloudflareinsights.com/beacon.min.js";
  script.dataset.cfBeacon = '{"token": "4e0dc66f12bf4f47ad8664f4e4bd9d2e"}';
  document.head.append(script);
}
