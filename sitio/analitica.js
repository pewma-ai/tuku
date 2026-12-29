// Cloudflare Web Analytics, solo en el sitio publicado: la vista previa local no cuenta.
if (location.hostname === "tuku.pewma.ai") {
  const script = document.createElement("script");
  script.type = "module";
  script.src = "https://static.cloudflareinsights.com/beacon.min.js";
  script.dataset.cfBeacon = '{"token": "f2b0b9a6ec3b4b01a479db02e60d0905"}';
  document.head.append(script);
}
