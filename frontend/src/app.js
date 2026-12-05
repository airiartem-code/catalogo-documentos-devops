// La interfaz llama a rutas relativas (/api/..., /health). Nginx las reenvía
// al servicio "api" dentro de la red de Docker Compose, por lo que el navegador
// nunca se conecta directamente con la API ni necesita conocer su puerto.
const $ = (id) => document.getElementById(id);
let categoriaActiva = null;

async function obtener(ruta) {
  const r = await fetch(ruta, { headers: { Accept: 'application/json' } });
  if (!r.ok) throw new Error(`${ruta} respondió ${r.status}`);
  return r.json();
}

async function cargarEstado() {
  const caja = $('estado');
  try {
    const s = await obtener('/health');
    caja.className = 'estado estado--ok';
    $('estado-texto').textContent = `API operativa · v${s.version}`;
    $('entorno').textContent = s.entorno;
  } catch (e) {
    caja.className = 'estado estado--error';
    $('estado-texto').textContent = 'API no disponible';
  }
}

async function cargarCategorias() {
  const { categorias } = await obtener('/api/categorias');
  $('total-cat').textContent = categorias.length;
  const cont = $('categorias');
  cont.innerHTML = '';
  const todas = [{ nombre: null, documentos: categorias.reduce((a, c) => a + c.documentos, 0) }, ...categorias];
  todas.forEach((c) => {
    const b = document.createElement('button');
    b.className = 'chip' + (c.nombre === categoriaActiva ? ' chip--activa' : '');
    b.textContent = `${c.nombre ?? 'Todas'} (${c.documentos})`;
    b.addEventListener('click', () => { categoriaActiva = c.nombre; cargarCategorias(); cargarDocumentos(); });
    cont.appendChild(b);
  });
}

async function cargarDocumentos() {
  const tbody = $('documentos');
  try {
    const ruta = categoriaActiva ? `/api/documentos?categoria=${encodeURIComponent(categoriaActiva)}` : '/api/documentos';
    const { total, documentos } = await obtener(ruta);
    if (!categoriaActiva) $('total-docs').textContent = total;
    tbody.innerHTML = '';
    documentos.forEach((d) => {
      const tr = document.createElement('tr');
      [d.codigo, d.titulo, d.categoria, d.area, d.version, d.actualizado, d.formato].forEach((v) => {
        const td = document.createElement('td');
        td.textContent = v;
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });
  } catch (e) {
    tbody.innerHTML = '<tr><td colspan="7" class="error">No fue posible obtener el catálogo desde la API.</td></tr>';
  }
}

cargarEstado();
cargarCategorias().catch(() => {});
cargarDocumentos();
setInterval(cargarEstado, 15000);
