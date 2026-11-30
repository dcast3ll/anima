// Filtro del catálogo en el cliente.
// Busca por título, director o año, sin distinguir mayúsculas ni tildes.
const normalizar = (texto) =>
  texto
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase();

const entrada = document.querySelector("#buscador");
const tarjetas = Array.from(document.querySelectorAll(".catalogo > li"));
const sinResultados = document.querySelector(".sin-resultados");

const indexadas = tarjetas.map((tarjeta) => ({
  tarjeta,
  texto: normalizar(tarjeta.textContent),
}));

const filtrar = () => {
  const consulta = normalizar(entrada.value.trim());
  let visibles = 0;

  for (const { tarjeta, texto } of indexadas) {
    const coincide = texto.includes(consulta);
    tarjeta.style.display = coincide ? "" : "none";
    if (coincide) visibles += 1;
  }

  if (sinResultados) sinResultados.hidden = visibles !== 0;
};

if (entrada) {
  entrada.addEventListener("input", filtrar);
}
