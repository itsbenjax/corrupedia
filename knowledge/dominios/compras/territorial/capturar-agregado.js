async (instituciones) => {
  // Ejecutar en la vista pública Municipalidades con el filtro 2025 / Todos.
  const titulo = [...document.querySelectorAll("h2")]
    .find((el) => el.textContent.trim() === "Organismos compradores del sector");
  if (!titulo) throw new Error("Falta la sección de compradores");
  let seccion = titulo.parentElement;
  while (seccion && !seccion.querySelector("table")) seccion = seccion.parentElement;
  if (!seccion) throw new Error("Falta la tabla de compradores");
  const filtros = [...seccion.querySelectorAll('[role="combobox"]')]
    .map((el) => el.textContent.trim());
  if (filtros.join("/") !== "2025/Todos") throw new Error("Usar filtros 2025 / Todos");
  const descarga = [...seccion.querySelectorAll("span")]
    .find((el) => el.textContent.trim() === "Descargar datos");
  if (!descarga) throw new Error("Falta la descarga de agregados");

  // El botón construye un CSV en el navegador. Capturarlo en memoria y
  // restaurar los manejadores sin iniciar una descarga al disco.
  let blob;
  let nombre;
  let href;
  const crearUrl = URL.createObjectURL;
  const clic = HTMLAnchorElement.prototype.click;
  URL.createObjectURL = (archivo) => {
    blob = archivo;
    return "blob:proyeccion-corrupedia";
  };
  HTMLAnchorElement.prototype.click = function () {
    nombre = this.download;
    href = this.getAttribute("href");
  };
  try {
    descarga.click();
  } finally {
    URL.createObjectURL = crearUrl;
    HTMLAnchorElement.prototype.click = clic;
  }

  if (!blob && href?.startsWith("data:")) blob = await (await fetch(href)).blob();
  if (!blob || blob.size > 200000 || !blob.type.startsWith("text/csv")) {
    throw new Error("El archivo de agregados tiene un formato o tamaño distinto al esperado");
  }
  const bytes = await blob.arrayBuffer();
  const hash = await crypto.subtle.digest("SHA-256", bytes);
  const sha256 = [...new Uint8Array(hash)]
    .map((n) => n.toString(16).padStart(2, "0")).join("");
  const filas = [];
  let fila = [];
  let celda = "";
  let comillas = false;
  const csv = new TextDecoder().decode(bytes);
  for (let i = 0; i < csv.length; i++) {
    const c = csv[i];
    if (c === '"') {
      if (comillas && csv[i + 1] === '"') {
        celda += c;
        i++;
      } else {
        comillas = !comillas;
      }
    } else if (!comillas && c === ";") {
      fila.push(celda);
      celda = "";
    } else if (!comillas && (c === "\n" || c === "\r")) {
      if (c === "\r" && csv[i + 1] === "\n") i++;
      fila.push(celda);
      if (fila.some(Boolean)) filas.push(fila);
      fila = [];
      celda = "";
    } else {
      celda += c;
    }
  }
  if (fila.length || celda) filas.push([...fila, celda]);
  const columnas = filas.shift();
  const esperadas = [
    "Nombre proveedor", "N° de órdenes de compra", "Monto transado", "Monto transado ($USD)",
  ];
  if (comillas || JSON.stringify(columnas) !== JSON.stringify(esperadas)) {
    throw new Error("El esquema del CSV no coincide con el de agregados municipales");
  }
  const normalizar = (valor) => valor.toUpperCase().normalize("NFD")
    .replace(/\p{M}+/gu, "").replace(/[^A-Z0-9]+/g, " ").trim();
  const permitidos = new Set(instituciones.map(normalizar));
  const proyeccion = [];
  for (const [i, valores] of filas.entries()) {
    const [institucion, ...numeros] = valores.map((valor) => valor.trim());
    if (!permitidos.has(normalizar(institucion))) continue;
    if (valores.length !== 4 || numeros.some((valor) => !/^\d+$/.test(valor))) {
      throw new Error("Hay una fila institucional con datos inesperados");
    }
    proyeccion.push([i + 2, institucion, ...numeros]);
  }
  return {
    recibo: {
      url: location.href,
      archivo: nombre,
      consulta_utc: new Date().toISOString(),
      actualizacion_visible: seccion.innerText.match(/ÚLTIMA ACTUALIZACIÓN:\s*(\d{2}-\d{2}-\d{4})/i)?.[1],
      ejercicio: 2025,
      mecanismo: "Todos",
      bytes: bytes.byteLength,
      sha256_csv_original: sha256,
      columnas,
      filas_total: filas.length,
      filas_proyectadas: proyeccion.length,
    },
    proyeccion,
  };
}
