/*
 * LÓGICA DEL CLIENTE (JavaScript)
 * Consume la API REST con fetch() y actualiza la página.
 * La URL base de la API viene del atributo data-api del <body>.
 */
const API = document.body.dataset.api;           // p. ej. "/inventario/api"
const $ = (id) => document.getElementById(id);   // atajo para buscar elementos

// ---------- Utilidades ----------
function mostrarMensaje(texto, esExito) {
  const m = $("mensaje");
  m.textContent = texto;
  m.className = esExito ? "exito" : "fallo";
  setTimeout(() => (m.className = "oculto"), 4000);
}

/** Llamada genérica a la API. Agrega la cabecera X-API-KEY si el usuario escribió una. */
async function llamar(ruta, metodo = "GET", cuerpo = null) {
  const cabeceras = { "Content-Type": "application/json" };
  const clave = $("api-key").value.trim();
  if (clave) cabeceras["X-API-KEY"] = clave;
  const resp = await fetch(API + ruta, {
    method: metodo,
    headers: cabeceras,
    body: cuerpo ? JSON.stringify(cuerpo) : null,
  });
  const datos = await resp.json();
  if (!resp.ok) throw new Error(`(${resp.status}) ${datos.error}`);
  return datos;
}

// ---------- Estadísticas ----------
async function cargarEstadisticas() {
  const s = await llamar("/estadisticas");
  $("stats").innerHTML = `
    <div class="tarjeta"><b>${s.total_productos} / ${s.limite_productos}</b>Productos</div>
    <div class="tarjeta"><b>${s.unidades_totales}</b>Unidades</div>
    <div class="tarjeta"><b>$${s.valor_inventario}</b>Valor total</div>
    <div class="tarjeta"><b class="${s.productos_bajo_stock ? "bajo" : ""}">${s.productos_bajo_stock}</b>Bajo stock</div>`;
}

// ---------- Listado ----------
async function cargarProductos() {
  const q = encodeURIComponent($("buscar").value);
  const r = await llamar("/productos?q=" + q);
  $("tabla").innerHTML = r.productos.map((p) => `
    <tr>
      <td>${p.id}</td><td>${p.nombre}</td><td>${p.categoria}</td>
      <td>$${p.precio.toFixed(2)}</td><td>${p.stock}</td>
      <td class="${p.bajo_stock ? "bajo" : "ok"}">${p.bajo_stock ? "BAJO STOCK" : "OK"}</td>
      <td>
        <button onclick="editar(${p.id})">Editar</button>
        <button class="peligro" onclick="eliminar(${p.id})">Eliminar</button>
      </td>
    </tr>`).join("");
}

// ---------- Formulario (crear / editar) ----------
function limpiarFormulario() {
  $("f-id").value = ""; $("f-nombre").value = ""; $("f-categoria").value = "General";
  $("f-precio").value = 0; $("f-stock").value = 0;
  $("titulo-form").textContent = "Nuevo producto";
}

async function editar(id) {
  const r = await llamar("/productos/" + id);
  const p = r.producto;
  $("f-id").value = p.id; $("f-nombre").value = p.nombre; $("f-categoria").value = p.categoria;
  $("f-precio").value = p.precio; $("f-stock").value = p.stock;
  $("titulo-form").textContent = "Editando producto #" + p.id;
}

async function eliminar(id) {
  if (!confirm("¿Eliminar el producto " + id + "?")) return;
  try {
    await llamar("/productos/" + id, "DELETE");
    mostrarMensaje("Producto eliminado", true);
    refrescar();
  } catch (e) { mostrarMensaje(e.message, false); }
}

$("btn-guardar").onclick = async () => {
  const datos = {
    nombre: $("f-nombre").value, categoria: $("f-categoria").value,
    precio: $("f-precio").value, stock: $("f-stock").value,
  };
  const id = $("f-id").value;
  try {
    // Si hay id -> PUT (modificar); si no -> POST (crear)
    await llamar(id ? "/productos/" + id : "/productos", id ? "PUT" : "POST", datos);
    mostrarMensaje(id ? "Producto actualizado" : "Producto creado", true);
    limpiarFormulario();
    refrescar();
  } catch (e) { mostrarMensaje(e.message, false); }
};
$("btn-cancelar").onclick = limpiarFormulario;
$("buscar").oninput = cargarProductos;

// ---------- Configuración del servidor ----------
async function cargarConfig() {
  const c = (await llamar("/config")).config;
  $("c-stock").value = c.STOCK_MINIMO; $("c-max").value = c.MAX_PRODUCTOS;
  $("c-key").checked = c.REQUIERE_API_KEY; $("c-mant").checked = c.MODO_MANTENIMIENTO;
}

$("btn-config").onclick = async () => {
  try {
    await llamar("/config", "PUT", {
      STOCK_MINIMO: parseInt($("c-stock").value),
      MAX_PRODUCTOS: parseInt($("c-max").value),
      REQUIERE_API_KEY: $("c-key").checked,
      MODO_MANTENIMIENTO: $("c-mant").checked,
    });
    mostrarMensaje("Configuración aplicada", true);
    refrescar();
  } catch (e) { mostrarMensaje(e.message, false); }
};

function refrescar() { cargarEstadisticas(); cargarProductos(); cargarConfig(); }
refrescar();
