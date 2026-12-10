// Filtro del catálogo: texto (título / director / año) + opción "solo favoritas".
const normalizar = (texto) =>
  texto
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();

const entrada = document.querySelector("#buscador");
const soloFavoritas = document.querySelector("#solo-favoritas");
const tarjetas = Array.from(document.querySelectorAll(".catalogo > li"));
const sinResultados = document.querySelector(".sin-resultados");

const indexadas = tarjetas.map((tarjeta) => ({
  tarjeta,
  texto: normalizar(tarjeta.textContent),
}));

const esFavorita = (tarjeta) => {
  const boton = tarjeta.querySelector(".favorito");
  return boton ? boton.classList.contains("is-fav") : false;
};

const aplicarFiltros = () => {
  const consulta = normalizar((entrada?.value ?? "").trim());
  const soloFav = Boolean(soloFavoritas?.checked);
  let visibles = 0;

  for (const { tarjeta, texto } of indexadas) {
    const coincideTexto = texto.includes(consulta);
    const coincideFavorito = !soloFav || esFavorita(tarjeta);
    const visible = coincideTexto && coincideFavorito;
    tarjeta.style.display = visible ? "" : "none";
    if (visible) visibles += 1;
  }

  if (sinResultados) {
    sinResultados.hidden = visibles !== 0;
    sinResultados.textContent =
      soloFav && !consulta
        ? "Todavía no marcaste favoritas."
        : "No hay películas que coincidan con tu búsqueda.";
  }
};

if (entrada) entrada.addEventListener("input", aplicarFiltros);
if (soloFavoritas) soloFavoritas.addEventListener("change", aplicarFiltros);

// Permite que favoritos.js refresque el filtro al marcar o desmarcar.
window.aplicarFiltrosCatalogo = aplicarFiltros;

aplicarFiltros();
